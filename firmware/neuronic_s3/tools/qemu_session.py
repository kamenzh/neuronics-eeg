"""Runs the emulator build and judges what it sends. NO HARDWARE: the board is the model of
test_host/sim, and the emulator has no radio.

    idf.py -B build/qemu -DNEU_VARIANT=qemu build
    python tools/qemu_session.py --build build/qemu [--qemu <qemu-system-xtensa>]

Three emulators run side by side, each starts the firmware from the beginning:
  usb    SELFTEST, WAKE, START, RUN_OK fails, new start, STOP, one board, SIM
  tcp    client, second client, traffic patterns, radio off and back after a minute
  crash  every way to crash: was the emergency switch-off called before the restart?

With --log <file> it judges the output of a run without input: 20 s after the start the firmware
plays the usb session by itself. Exit code 0 = everything as expected."""
import argparse
import glob
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time

DATA, STATS, CONFIG, REPLY, HELLO, SUPPLY, STATE, BEGIN, END, SPITEST, LOG, APP = range(1, 13)


def crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = (crc << 1 ^ 0x1021 if crc & 0x8000 else crc << 1) & 0xFFFF
    return crc


class Reader:
    """Bytes in, packets out: (type, payload)."""

    def __init__(self):
        self.rest = b""

    def feed(self, data):
        self.rest += data
        out = []
        while True:
            at = self.rest.find(b"\xa5\x5a\x04")
            if at < 0:
                self.rest = self.rest[-2:]
                return out
            self.rest = self.rest[at:]
            if len(self.rest) < 6:
                return out
            length = struct.unpack_from("<H", self.rest, 4)[0]
            if not 16 <= length <= 1024:
                self.rest = self.rest[1:]
            elif len(self.rest) < length + 8:
                return out
            elif crc16(self.rest[2:6 + length]) != struct.unpack_from("<H", self.rest, 6 + length)[0]:
                self.rest = self.rest[1:]
            else:
                out.append((self.rest[3], self.rest[6:6 + length]))
                self.rest = self.rest[length + 8:]


def frames(payload):
    boards, _, count = payload[16:19]
    size = 62 if boards == 3 else 33
    return [struct.unpack_from("<IQ", payload, 28 + i * size) for i in range(count)]


class Problem(Exception):
    pass


def need(condition, text):
    if not condition:
        raise Problem(text)


LINES = []


class Line:
    """One connection. Reads in the background, so that nothing ever stands still."""

    def __init__(self, port, name="line", seconds=20):
        self.name = name
        self.session = threading.current_thread().name
        end = time.time() + seconds
        while True:
            try:
                self.socket = socket.create_connection(("127.0.0.1", port), 2)
                break
            except OSError:
                need(time.time() < end, f"no connection to port {port}")
                time.sleep(0.1)
        self.socket.settimeout(None)
        self.packets, self.at, self.open, self.raw = [], 0, True, b""
        LINES.append(self)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        reader = Reader()
        try:
            while data := self.socket.recv(65536):
                self.raw += data
                self.packets += reader.feed(data)
        except OSError:
            pass
        self.open = False
        self.socket.close()

    def send(self, text):
        self.socket.sendall(text.encode() + b"\n")

    def empty_lines(self):
        for _ in range(4):
            time.sleep(1.5)
            try:
                self.send("")
            except OSError:
                return  # the emulator is gone, session() finds out why

    def wait(self, what, good, seconds=20):
        end = time.time() + seconds
        while time.time() < end:
            while self.at < len(self.packets):
                packet = self.packets[self.at]
                self.at += 1
                if good(*packet):
                    return packet[1]
            time.sleep(0.01)
        raise Problem(f"{self.name}: waited {seconds} s for: {what}. {'Open' if self.open else 'Closed'}, "
                      f"{len(self.packets)} packets, {len(self.raw)} bytes. Last texts: {self.last_texts()}")

    def last_texts(self):
        return [(t, p[16:90]) for t, p in self.packets if t in (REPLY, APP, LOG) and not p[16:].startswith(b'{"filler')][-6:]

    def ask(self, text, answer=None, seconds=20):
        """Sends a command and returns its reply. What came with it can still be waited for."""
        self.at = start = len(self.packets)
        self.send(text)
        reply = self.wait(f"reply to {text}", lambda t, p: t == REPLY and p[16:].split()[1:2] in (
            [text.split()[0].encode()], [b"?"]), seconds)[16:].decode()
        need(reply.startswith(answer or "OK"), f"{text}: {reply}")
        self.at = start
        return reply

    def app(self, key, good=lambda v: True, seconds=20):
        found = {}

        def look(kind, payload):
            if kind == APP and not payload[16:].startswith(b'{"filler'):
                found.update(json.loads(payload[16:]))
                return key in found and good(found[key])
            return False

        self.wait(f"APP {key}", look, seconds)
        return found[key]

    def state(self, number, seconds=20):
        return self.wait(f"state {number}", lambda t, p: t == STATE and p[24] == number, seconds)


def judge_packets(packets, first_seq=None):
    """What must be true for every stream: no packet missing, every recording complete."""
    seq, begins, ends, samples, now = first_seq, [], [], {}, None
    for kind, p in packets:
        number = struct.unpack_from("<I", p)[0]
        if number == 0 and p[16:].startswith(b"ERR ? BUSY"):
            continue
        need(seq is None or number == seq + 1, f"packet {number} came after {seq}")
        seq = number
        epoch = struct.unpack_from("<H", p, 10)[0]
        if kind == BEGIN:
            now = len(begins)
            begins.append((epoch, p[24]))
            samples[now] = []
        elif kind == DATA:
            samples[now] += frames(p)
        elif kind == END:
            cause, flags, _, start, end, read, good, thrown, lost = struct.unpack_from("<HBBQQIIII", p, 16)
            got = samples[now]
            need(read == good + thrown, "END: the sums do not fit")
            need(len(got) == good - lost, f"END says {good - lost} samples, {len(got)} came")
            need([s[0] for s in got] == list(range(len(got))) or lost, "a sample is missing")
            need(all(a[1] < b[1] for a, b in zip(got, got[1:])), "time stamps go back")
            need(not got or got[-1][1] + 20000 * 80 <= end or cause == 0, "sample too close to the fault")
            ends.append((cause, flags & 1, good))
    return begins, ends


def judge_usb(packets, needed_good=200):
    begins, ends = judge_packets(packets)
    need([b for b in begins] == [(0, 3), (1, 3), (0, 1), (0, 3)], f"recordings: {begins}")
    need([e[:2] for e in ends] == [(1, 0), (0, 0), (0, 0), (0, 0)], f"ends: {ends}")
    need(all(e[2] >= needed_good for e in ends), f"too few samples: {ends}")
    synthetic = [bool(p[8] & 1) for t, p in packets if t == DATA]
    need(synthetic == sorted(synthetic) and synthetic[-1] and not synthetic[0], "SYNTHETIC is not marked right")
    return f"samples per recording {[e[2] for e in ends]}, no packet and no sample missing"


def usb(serial, _):
    line = Line(serial)
    time.sleep(2)
    line.send("HELLO")
    hello = json.loads(line.wait("HELLO", lambda t, p: t == HELLO)[16:])
    need(hello["hardware_tested"] is False and hello["protocol"] == 4, f"HELLO: {hello}")
    line.wait("reply", lambda t, p: t == REPLY)
    line.send("SELFTEST")
    test = line.app("selftest")
    line.wait("reply", lambda t, p: t == REPLY and p[16:] == b"OK SELFTEST PASSED")
    line.ask("WAKE")
    line.state(2)
    line.ask("START")
    time.sleep(1)
    line.send("QEMU RUN_OK")
    line.wait("END by RUN_OK", lambda t, p: t == END and p[16] == 1)
    line.wait("BEGIN by itself", lambda t, p: t == BEGIN and p[10] == 1)
    time.sleep(1)
    line.ask("STOP")
    line.wait("END", lambda t, p: t == END and p[16] == 0)
    line.ask("SLEEP")
    line.state(0)
    line.send("QEMU ONE BOARD")
    line.ask("WAKE")
    line.state(2)
    line.ask("START")
    time.sleep(1)
    line.ask("STOP")
    line.wait("END", lambda t, p: t == END)
    line.ask("SLEEP")
    line.state(0)
    line.ask("SIM START")
    time.sleep(1)
    line.ask("SIM STOP")
    line.wait("END", lambda t, p: t == END)
    line.ask("WIFI SHOW")
    line.send("WIFI STATUS")
    health = line.app("health")
    time.sleep(0.3)
    text = judge_usb(line.packets)
    return f"{text}\n  HELLO: {hello['git']}, queue {hello['queue_seconds']} s\n  SELFTEST {test}\n  {health}"


def tcp(_, port):
    def connect(name):
        # The emulator takes the connection even when the firmware cannot. So ask until somebody
        # answers, as the PC program does.
        for _ in range(12):
            line = Line(port, name)
            line.send("HELLO")
            try:
                line.wait("HELLO", lambda t, p: t == HELLO, 3)
                line.at = 0
                return line
            except (Problem, OSError):
                line.socket.close()
        raise Problem(f"{name}: nobody answers over TCP")

    line = connect("line")
    second = Line(port, "second")
    second.wait("BUSY", lambda t, p: t == REPLY and p[16:] == b"ERR ? BUSY")
    line.ask("WIFI SHOW", "ERR WIFI")
    line.send("WIFI STATUS")
    need("name" not in line.app("wifi"), "the name of the network went over TCP")
    line.ask("SIM START")
    for mode in "IDLE", "BURST", "CONTINUOUS":
        line.ask(f"WIFI MODE {mode} 10")
        v = line.app("wifi", lambda v: "to_ticks" in v and v["mode"] == mode.lower())
        need(abs(v["to_ticks"] - v["from_ticks"] - 800e6) < 80e6, f"{mode}: {v}")
        filled = any(p[16:26] == b'{"filler":' for t, p in line.packets)
        need(filled == (mode != "IDLE"), f"{mode}: filler packets {filled}")
    line.ask("WIFI MODE OFF 10")
    end = time.time() + 10
    while line.open and time.time() < end:
        time.sleep(0.05)
    need(not line.open, "the connection did not close before the radio went off")
    # About a minute of the model. One attempt only: the emulator would take samples for a connection
    # that this script has already given up.
    time.sleep(25)
    again = Line(port, "again")
    again.send("HELLO")
    v = again.app("wifi", lambda v: v["mode"] == "off" and "to_ticks" in v)
    need(abs(v["to_ticks"] - v["from_ticks"] - 800e6) < 80e6, f"OFF: {v}")
    again.ask("SIM STOP")
    again.wait("END", lambda t, p: t == END)
    before, after = [[f for t, p in x.packets if t == DATA for f in frames(p)] for x in (line, again)]
    need(after[0][0] == before[-1][0] + 1, f"sample {after[0][0]} came after {before[-1][0]}")
    joined = [f[0] for f in after]
    gap = next((i for i in range(1, len(joined)) if joined[i] != joined[i - 1] + 1), len(joined))
    quiet = [f for f in after[:gap] if v["from_ticks"] <= f[1] <= v["to_ticks"]]
    need(len(quiet) >= 2400, f"only {len(quiet)} samples from the time without radio")
    judge_packets(line.packets)
    again.socket.close()
    third = connect("third")
    third.app("wifi", lambda v: v["mode"] == "off" and "to_ticks" in v)
    return f"radio off for 10 s: {len(quiet)} samples of that time came after a minute, without a gap. BUSY, patterns good"


def crash(serial, _):
    line = Line(serial)
    out = []

    def started(after, number):
        """Waits for start number n. Bytes that come while the ROM still runs make ESP-IDF crash in
        this emulator (its watchdog interrupt comes before its data exists), so wait 3 s more."""
        end = time.time() + 25
        while line.raw.count(b"ESP-ROM:") < number:
            need(time.time() < end, f"no new start after {after}, good before: {out}, last: {line.raw[-150:]}, {line.last_texts()}")
            time.sleep(0.05)
        time.sleep(3)
        need(line.raw.count(b"ESP-ROM:") == number, f"more than one start after {after}")
        line.send("WIFI STATUS")
        return json.loads(line.wait("HELLO after " + after, lambda t, p: t == HELLO)[16:])["reset_reason"]

    started("power on", 1)
    for number, (command, expected) in enumerate((("REBOOT", "restart"), ("QEMU ABORT", "exception"), ("QEMU ADDRESS", "exception"),
                                                   ("QEMU STACK", "exception"), ("QEMU WATCHDOG", "watchdog"),
                                                   ("REBOOT", "restart"), ("QEMU BREAK", "panic")), 2):
        line.app("health")
        line.send(command)
        reason = started(command, number)
        at = line.at
        ways = line.app("health")["switched_off_by"].split()
        line.at = at
        need(expected in ways, f"{command}: switched off by {ways}, good before: {out}")
        out.append(f"{command}: {' + '.join(ways)} ({reason})")
    return "\n  ".join(out)


PORTS, PORTS_LOCK = set(), threading.Lock()


def free_port():
    """A port that no other session got. They start at the same moment, and the system may name the same one twice."""
    with PORTS_LOCK:
        while True:
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]
            if port not in PORTS:
                PORTS.add(port)
                return port


def flash_image(build, size):
    image = bytearray(b"\xff" * size)
    with open(os.path.join(build, "flash_args")) as f:
        for row in f:
            if row.startswith("0x"):
                offset, name = row.split()
                with open(os.path.join(build, name), "rb") as part:
                    data = part.read()
                image[int(offset, 16):int(offset, 16) + len(data)] = data
    return image


def find_qemu():
    found = shutil.which("qemu-system-xtensa")
    for root in filter(None, (os.environ.get("IDF_TOOLS_PATH"), os.path.expanduser("~/.espressif"))):
        found = found or next(iter(glob.glob(os.path.join(root, "tools", "qemu-xtensa", "*", "qemu", "bin", "qemu-system-xtensa*"))), None)
    return found


def run_once(name, job, a, results):
    serial, port = free_port(), free_port()
    image = os.path.join(a.build, f"flash_{name}.bin")
    with open(image, "wb") as f:
        f.write(flash_image(a.build, 4 << 20))
    process = subprocess.Popen(
        [a.qemu, "-machine", "esp32s3", "-nographic", "-monitor", "none",
         "-drive", f"file={image},if=mtd,format=raw", "-serial", f"tcp:127.0.0.1:{serial},server=on,wait=on",
         # This emulator sometimes crashes at a restart with its network card on.
         "-nic", "none" if name == "crash" else f"user,model=open_eth,hostfwd=tcp:127.0.0.1:{port}-:5299"],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    keep = Line(serial) if name == "tcp" else None  # somebody must take the serial output
    if keep:  # an empty line controls nothing, but it stops the session that plays by itself
        threading.Thread(target=keep.empty_lines, daemon=True).start()
    try:
        results[name] = True, job(serial, port)
    except Problem as problem:
        results[name] = False, str(problem)
    except Exception as error:
        results[name] = False, repr(error)
    finally:
        code = process.poll()
        process.kill()
        errors = process.stderr.read().decode(errors="replace").strip()
        if errors and not results[name][0]:
            results[name] = False, results[name][1] + f"\n  emulator (ended by itself: {code}): " + errors[-600:]
        if not results[name][0]:
            for line in [x for x in LINES if x.session == name]:
                for m in re.findall(rb"(?:Guru|abort\(\)|assert)[ -~]+|Backtrace: [ -~]+", line.raw):
                    results[name] = False, results[name][1] + f"\n  {name}: " + m.decode()
        if keep:
            keep.socket.close()
    return code, errors


REPEATS = []


def session(name, job, a, results):
    """The emulator program itself sometimes crashes when the chip restarts (Windows code 0xC0000005,
    elsewhere a signal), or another program was quicker and took its port. That says nothing about the
    firmware, so then the session is repeated."""
    for _ in range(3):
        code, errors = run_once(name, job, a, results)
        no_port = code == 1 and ("available port" in errors or "host forwarding rule" in errors)
        if results[name][0] or not (code == 0xC0000005 or (code or 0) < 0 or no_port):
            break
        REPEATS.append(name)
        print(f"{name}: the emulator program {'got no port' if no_port else 'crashed'}, once more", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--build")
    p.add_argument("--qemu", default=find_qemu())
    p.add_argument("--only", choices=("usb", "tcp", "crash"))
    p.add_argument("--log")
    a = p.parse_args()
    if a.log:
        with open(a.log, "rb") as f:
            print("log: OK,", judge_usb(Reader().feed(f.read())))
        return 0
    if not a.build or not a.qemu:
        p.error("--build is missing" if not a.build else "qemu-system-xtensa was not found. Give it with --qemu")
    results, threads = {}, []
    for name, job in (("usb", usb), ("tcp", tcp), ("crash", crash)):
        if a.only in (None, name):
            results[name] = False, "did not run to its end"
            threads.append(threading.Thread(target=session, name=name, args=(name, job, a, results)))
            threads[-1].start()
    for thread in threads:
        thread.join()
    for name, (good, text) in results.items():
        print(f"{name}: {'OK' if good else 'FAILED'}\n  {text}")
    good = all(r[0] for r in results.values())
    if not good:
        print("A computer that is busy with a build can also cause this: the times here are real times.")
    again = f", {len(REPEATS)} repeated because the emulator program itself failed: {', '.join(REPEATS)}" if REPEATS else ""
    print(("QEMU SESSION PASSED" if good else "QEMU SESSION FAILED") + again)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
