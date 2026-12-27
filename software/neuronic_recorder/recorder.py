"""Saves protocol 4 recordings. First the raw bytes, then the decoded files.

    2026-12-24_15-03-12/            one connection of the program ("capture")
        raw.bin                     every received byte, written before anything is decoded
        host.jsonl                  what the computer did: connected, lost, commands sent
        events.jsonl                every packet except DATA, one line each
        summary.json                counts for the whole capture
        boot1234ABCD_session7_epoch0/       one folder per recording, never joined
            samples.csv             raw codes. samples_SYNTHETIC.csv, samples_INVALID.csv if that is what they are
            gaps.csv                what is missing
            issues.csv              samples with suspect status or near an ADC rail
            stats.csv               counters of the device
            recording.json          configuration, HELLO, END, verdict

Everything except raw.bin and host.jsonl is made by `Decoder` from the bytes alone, so `replay`
makes the same files again, byte for byte.
"""

from __future__ import annotations

from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import time

import numpy as np

from . import proto4 as p
from .faults import FAULTS

SAVE_EVERY_S = 0.5  # a crash or a pulled plug costs at most this, and the time of one write
_CONFIG_NOTE = "registers 0x00 to 0x17 as read back from the chip"


class SaveError(Exception):
    """The files cannot be written any more."""


def _text(path: Path, mode: str = "x"):
    return path.open(mode, encoding="utf-8", newline="\n")


def _line(value: dict) -> str:
    return json.dumps(value) + "\n"


def _json_file(path: Path, value: dict) -> None:
    with _text(path, "w") as handle:
        handle.write(json.dumps(value, indent=2) + "\n")


def _without_secret(kind: int, fields: dict) -> dict:
    """WIFI SHOW answers with the password. It must not reach a file."""
    text = fields.get("text", "")
    if kind == p.REPLY and text.split()[:2] == ["OK", "WIFI"]:
        return {"text": "OK WIFI (the rest is not stored)"}
    return fields


class _Table:
    """Hash the exact CSV bytes as they are written, without rereading a long capture on the receive thread."""

    def __init__(self, path: Path) -> None:
        self._file = path.open("xb")
        self.flush, self.close = self._file.flush, self._file.close
        self.digest = hashlib.sha256()

    def write(self, text: str) -> None:
        raw = text.encode("utf-8")
        self._file.write(raw)
        self.digest.update(raw)


class Recording:
    """The files of one combination of boot_id, session and epoch."""

    def __init__(self, folder: Path, packet: p.Packet) -> None:
        self.key, self.synthetic = packet.key, packet.synthetic
        self.debug_build = bool(packet.flags & p.DEBUG_BUILD)
        name = "boot{:08X}_session{}_epoch{}".format(*packet.key)
        self.path = folder / (name + ("_SYNTHETIC" if self.synthetic else ""))
        self.path.mkdir()
        self._samples = _Table(self.path / self._samples_name(False))
        self._gaps = _Table(self.path / "gaps.csv")
        self._gaps.write("kind,first,last,count\n")
        self._stats = _Table(self.path / "stats.csv")
        self._stats_header = False
        self._issues = _Table(self.path / "issues.csv")
        self._issues.write("index,board,status,prefix_error,slot_error,power_good_low,near_rail_mask\n")
        self.handles = (self._samples, self._gaps, self._stats, self._issues)
        self.setting: tuple[int, int, int, int] | None = None
        self.begin: dict | None = None
        self.end: dict | None = None
        self.configs: list[dict] = []
        self.stored = self.missing = self.packets_lost = self.rejected = self.status_errors = 0
        self.repeated = {"base": 0, "expansion": 0}
        self.near_rail = 0
        self.sequence_errors = 0
        self._last_ticks = None
        self.time_errors = 0
        self.status_counts = {"prefix": 0, "slot": 0, "power_good_low": 0}
        self.last_index = -1
        self._last_codes = None
        self.closed = False

    def _samples_name(self, invalid: bool) -> str:
        return "samples" + "_SYNTHETIC" * self.synthetic + "_INVALID" * invalid + ".csv"

    def gap(self, kind: str, first: int, last: int, count: int) -> None:
        self._gaps.write(f"{kind},{first},{last},{count}\n")
        if kind == "samples":
            self.missing += count
        else:
            self.packets_lost += count

    def add(self, data: p.Data) -> tuple[int, int] | None:
        """Stores the samples. Returns the first gap (first and last index), if there is one."""
        setting = data[:4]
        if self.setting is None:
            self.setting = setting
            chips = ["base"] if data.boards == 1 else ["base", "expansion"]
            channels = range(1, data.codes.shape[1] + 1)
            self._samples.write(",".join(["index"] + [f"ticks_{c}" for c in chips] + [f"status_{c}" for c in chips]
                                         + [f"code_ch{c}" for c in channels]) + "\n")
            self._row = ",".join(["%d"] * (1 + len(chips)) + ["%06X"] * len(chips) + ["%d"] * len(channels)) + "\n"
        elif setting != self.setting:
            raise ValueError("boards, mode, gain or BIAS changed inside a recording")
        index = data.index.tolist()
        if any(b <= a for a, b in zip([self.last_index] + index, index)):
            raise ValueError("sample numbers go back or repeat")
        times = [data.t1] if data.t2 is None else [data.t1, data.t2]
        for board, ticks in enumerate(times):
            self.time_errors += int(np.count_nonzero(ticks[1:] <= ticks[:-1]))
            if self._last_ticks is not None and ticks[0] <= self._last_ticks[board]:
                self.time_errors += 1
        self._last_ticks = [ticks[-1] for ticks in times]
        before = None if self._last_codes is None else (self.last_index, self._last_codes)
        for name, count in zip(self.repeated, p.repeated_frames(data, before).tolist()):
            self.repeated[name] += count
        self._last_codes = data.codes[-1]
        first_gap = None
        previous = self.last_index
        for i in index:
            if i != previous + 1:
                self.gap("samples", previous + 1, i - 1, i - previous - 1)
                first_gap = first_gap or (previous + 1, i - 1)
            previous = i
        self.last_index = previous
        columns = [index, data.t1.tolist()] + ([data.t2.tolist()] if data.boards == 3 else [])
        columns += data.status.T.tolist() + data.codes.T.tolist()
        self._samples.write("".join([self._row % row for row in zip(*columns)]))
        self.stored += len(index)
        faults = p.status_faults(data.status, synthetic=self.synthetic)
        self.status_errors += int(faults.any(axis=1).sum())
        clipped = (np.abs(data.codes) >= 2**23 - 16).reshape(len(index), -1, 6)
        self.near_rail += int(clipped.any(axis=(1, 2)).sum())
        for row, board in np.argwhere((faults != 0) | clipped.any(axis=2)):
            flag = int(faults[row, board])
            mask = sum(1 << int(ch) for ch in np.flatnonzero(clipped[row, board]))
            details = [int(bool(flag & bit)) for bit in (p.BAD_PREFIX, p.BAD_SLOT, p.LOW_POWER)]
            for key, value in zip(self.status_counts, details):
                self.status_counts[key] += value
            slot = "base" if board == 0 else "expansion"
            self._issues.write(f"{index[row]},{slot},{data.status[row, board]:06X},"
                               f"{details[0]},{details[1]},{details[2]},{mask}\n")
        return first_gap

    def add_stats(self, fields: dict) -> None:
        if not self._stats_header:
            self._stats.write(",".join(fields) + "\n")
            self._stats_header = True
        self._stats.write(",".join(map(str, fields.values())) + "\n")

    def finish(self, hello: dict | None) -> None:
        if self.closed:
            return
        self.closed = True
        if self.end and self.end["last_good"] != p.NONE32 and self.end["last_good"] > self.last_index:
            self.gap("samples", self.last_index + 1, self.end["last_good"], self.end["last_good"] - self.last_index)
        for handle in self.handles:
            handle.close()
        invalid = bool(self.end and self.end["flags"] & 1)
        if invalid:
            name = self._samples_name(True)
            (self.path / self._samples_name(False)).rename(self.path / name)
        _json_file(self.path / "recording.json", self.describe(hello))

    def quality(self) -> dict:
        """Transport, embedded faults and suitability for an uninterrupted bench analysis are distinct."""
        mismatch = bool(self.begin and self.setting and (
            self.begin["sps"] != p.SPS or
            tuple(self.begin[k] for k in ("boards", "mode", "gain", "bias")) != self.setting))
        bad_counts = bool(self.end and (not p.end_consistent(self.end)
                          or self.stored > self.end["samples_good"] - self.end["samples_lost"]
                          or self.last_index >= self.end["samples_good"]))
        delivery = {"no_begin": not self.begin, "no_end": not self.end, "no_samples": self.stored == 0,
                    "bad_sequence": bool(self.sequence_errors), "inconsistent_counts": bad_counts,
                    "sample_gaps": bool(self.missing), "lost_packets": bool(self.packets_lost),
                    "rejected_packets": bool(self.rejected), "device_loss": bool(self.end and self.end.get("samples_lost"))}
        issues = {**delivery, "setting_mismatch": mismatch, "timestamps_not_increasing": bool(self.time_errors),
                  "invalidated": bool(self.end and self.end["flags"] & 1),
                  "fault_end": bool(self.end and self.end["cause"]), "bad_status": bool(self.status_errors),
                  "near_rail": bool(self.near_rail), "repeated_frames": any(self.repeated.values())}
        reasons = [name for name, bad in issues.items() if bad]
        return {"transport_complete": not any(delivery.values()),
                "signal_usable": not reasons and not self.synthetic,
                "quality_issues": reasons, "synthetic": self.synthetic,
                "time_errors": self.time_errors, "sequence_errors": self.sequence_errors,
                "samples_near_rail": self.near_rail, "status_error_words": dict(self.status_counts)}

    def verdict(self) -> str:
        if self.end and self.end["flags"] & 1:
            text = "INVALID: the start of the fault is not known. Throw away the whole recording"
        elif self.status_errors or self.near_rail:
            text = "INVALID SIGNAL: see issues.csv"
        elif not self.end:
            text = "INCOMPLETE: there is no END packet"
        elif not self.begin or not self.stored:
            text = "INCOMPLETE: missing BEGIN or samples"
        elif self.missing or self.packets_lost or self.rejected or self.end["samples_lost"]:
            text = "WITH GAPS: see gaps.csv, END and events.jsonl"
        elif issues := self.quality()["quality_issues"]:
            text = "REVIEW REQUIRED: " + ", ".join(issues)
        else:
            text = "COMPLETE"
        repeated = sum(self.repeated.values())
        if self.status_errors:
            text += f". {self.status_errors} samples have a wrong status word, do not use this recording"
        if self.near_rail:
            text += f". {self.near_rail} samples near an ADC rail"
        if repeated:
            text += f". {repeated} repeated frames, see recording.json"
        if self.end and self.end["cause"]:
            text += f". Ended by fault {self.end['cause']} {FAULTS.get(self.end['cause'], ('unknown',))[0]}"
        return ("SYNTHETIC, not a measurement. " if self.synthetic else "") + text

    def describe(self, hello: dict | None) -> dict:
        boards, mode, gain, bias = self.setting or (
            [self.begin[k] for k in ("boards", "mode", "gain", "bias")] if self.begin else [None] * 4)
        return {
            "notice": p.BENCH_ONLY,
            "verdict": self.verdict(),
            "tables_sha256": dict(zip(
                (self._samples_name(bool(self.end and self.end["flags"] & 1)), "gaps.csv", "stats.csv", "issues.csv"),
                (table.digest.hexdigest() for table in self.handles))),
            **self.quality(),
            "all_invalid": bool(self.end and self.end["flags"] & 1),
            "complete": self.end is not None,  # legacy field, END received only
            "boot_id": f"{self.key[0]:08X}", "session": self.key[1], "epoch": self.key[2],
            "debug_build": self.debug_build,
            "boards": boards,
            "mode": None if mode is None else p.MODES[mode],
            "gain": gain,
            "bias": "off" if bias == p.BIAS_OFF else bias,
            "samples_per_second": p.SPS, "ticks_per_us": p.TICKS_PER_US,
            "uv_per_code": None if gain is None else p.uv_per_code(gain),
            "samples_stored": self.stored,
            "samples_missing": self.missing,
            "packets_lost": self.packets_lost,
            "packets_rejected": self.rejected,
            "samples_with_status_errors": self.status_errors,
            "repeated_frames": self.repeated,
            "begin": self.begin, "end": self.end,
            "config_note": _CONFIG_NOTE, "configs": self.configs,
            "hello": hello,
        }


class Decoder:
    """Turns received bytes into files. Knows nothing but the bytes."""

    def __init__(self, folder: Path, on_packet=None, say=None) -> None:
        self.folder = folder
        self._on_packet = on_packet or (lambda packet, content: None)
        self._say = say or (lambda text: None)
        self._gaps_told_at, self._gaps_untold = 0.0, 0
        self._reader = p.Reader()
        self._events = _text(folder / "events.jsonl")
        self.recordings: dict[tuple[int, int, int], Recording] = {}
        self._open: list[Recording] = []
        self._boot: int | None = None
        self._last_seq = 0
        self._hello: dict[int, dict] = {}
        self._configs: tuple[tuple[int, int, int] | None, list[dict]] = (None, [])  # may come before BEGIN
        self.count = dict.fromkeys(("packets", "packets_lost", "rejected", "unknown_type", "restarts_seen"), 0)

    def feed(self, data: bytes) -> None:
        for packet in self._reader.feed(data):
            self._process(packet)

    def flush(self) -> None:
        self._events.flush()
        for recording in self._open:
            for handle in recording.handles:
                handle.flush()

    def abandon(self) -> None:
        """After a write error: let go of the files, whatever state they are in."""
        for handle in [self._events] + [h for r in self._open for h in r.handles]:
            try:
                handle.close()
            except OSError:
                pass

    def close(self) -> None:
        for packet in self._reader.finish():
            self._process(packet)
        if self._reader.tail:
            self._event_line({"type": "BAD_BYTES", "count": self._reader.tail, "where": "at the end"})
        for recording in list(self._open):
            self._finish(recording)
        self._events.close()
        _json_file(self.folder / "summary.json", {
            "notice": p.BENCH_ONLY, **self.count,
            "bytes_without_packet": self._reader.skipped, "crc_errors": self._reader.crc_errors,
            "recordings": [{"folder": r.path.name, "verdict": r.verdict(), **r.quality(), "samples_stored": r.stored,
                            "samples_missing": r.missing, "repeated_frames": r.repeated} for r in self.recordings.values()],
        })

    def _tell_gap(self, text: str) -> None:
        """On the screen at most one line per second. The files have every gap."""
        if time.monotonic() - self._gaps_told_at < 1:
            self._gaps_untold += 1
            return
        more = f" And {self._gaps_untold} more gaps before." if self._gaps_untold else ""
        self._gaps_told_at, self._gaps_untold = time.monotonic(), 0
        self._say(f"GAP: {text}.{more}")

    def _event_line(self, value: dict) -> None:
        self._events.write(_line(value))

    def _event(self, packet: p.Packet, kind: str, fields: dict) -> None:
        self._event_line({"type": kind, "offset": packet.offset, "seq": packet.seq,
                          "boot_id": f"{packet.boot_id:08X}", "session": packet.session, "epoch": packet.epoch,
                          "synthetic": packet.synthetic, "data": fields})

    def _finish(self, recording: Recording) -> None:
        self._open.remove(recording)
        recording.finish(self._hello.get(recording.key[0]))
        self._say(f"Recording {recording.path.name}: {recording.stored} samples. {recording.verdict()}.")

    def _recording(self, packet: p.Packet) -> Recording:
        recording = self.recordings.get(packet.key)
        if recording is None:
            if packet.session == 0:
                raise ValueError("a recording needs a session number")
            # A new recording: the one before is over, even if its END never came.
            for old in list(self._open):
                self._finish(old)
            recording = self.recordings[packet.key] = Recording(self.folder, packet)
            self._open.append(recording)
            if self._configs[0] == packet.key:
                recording.configs = self._configs[1]
        if recording.closed:
            raise ValueError("this recording has already ended")
        if recording.synthetic != packet.synthetic:
            raise ValueError("SYNTHETIC changed inside a recording")
        return recording

    def _process(self, packet: p.Packet) -> None:
        self.count["packets"] += 1
        if packet.skipped:
            self._event(packet, "BAD_BYTES", {"count": packet.skipped, "where": "before this packet"})
        # "Another computer has the module" always has number 0 and is not part of the row.
        lost = 0 if packet.kind == p.REPLY and packet.body == b"ERR ? BUSY" else self._sequence(packet)
        name = p.NAMES.get(packet.kind)
        if name is None:
            self.count["unknown_type"] += 1
            self._event(packet, "UNKNOWN_TYPE", {"kind": packet.kind})
            return
        recording = self.recordings.get(packet.key)
        try:
            content = p.decode(packet)
            if packet.kind in (p.DATA, p.BEGIN, p.END):
                recording = self._recording(packet)
            if packet.kind == p.BEGIN and (recording.begin or recording.stored):
                raise ValueError("duplicate or late BEGIN")
            self._lost_in(recording, packet, lost)
            lost = 0
            if packet.kind == p.DATA:
                gap = recording.add(content)
                if gap:
                    self._tell_gap(f"samples {gap[0]} to {gap[1]} are missing")
        except (ValueError, RecursionError) as error:  # JSON and UTF-8 errors are ValueErrors
            self.count["rejected"] += 1
            self._lost_in(recording, packet, lost)
            if recording and not recording.closed:
                recording.rejected += 1
            self._event(packet, "REJECTED", {"kind": name, "reason": str(error)})
            return
        if packet.kind == p.DATA:
            self._on_packet(packet, content)
            return
        if not p.is_filler(packet):
            self._event(packet, name, _without_secret(packet.kind, content))
        if packet.kind == p.HELLO:
            self._hello[packet.boot_id] = content
        elif recording and not recording.closed:
            if packet.kind == p.STATS:
                recording.add_stats(content)
            elif packet.kind == p.BEGIN:
                recording.begin = content
            elif packet.kind == p.END:
                recording.end = content
                self._finish(recording)
            elif packet.kind == p.CONFIG:
                recording.configs.append(content)
        elif packet.kind == p.CONFIG and recording is None:
            if self._configs[0] != packet.key:
                self._configs = packet.key, []
            self._configs[1].append(content)
        self._on_packet(packet, content)

    @staticmethod
    def _lost_in(recording: Recording | None, packet: p.Packet, lost: int) -> None:
        if lost and recording and not recording.closed:
            recording.gap("packets", (packet.seq - lost) & p.NONE32, (packet.seq - 1) & p.NONE32, lost)

    def _sequence(self, packet: p.Packet) -> int:
        """Number of packets lost directly before this one."""
        if packet.boot_id != self._boot:
            if self._boot is not None:
                self.count["restarts_seen"] += 1
                self._event(packet, "RESTART", {"before": f"{self._boot:08X}"})
                self._say("The controller has restarted.")
            self._boot, self._last_seq = packet.boot_id, packet.seq
            return 0
        lost = (packet.seq - self._last_seq - 1) & p.NONE32
        if lost >= 1 << 31:
            if (r := self.recordings.get(packet.key)) is not None and not r.closed:
                r.sequence_errors += 1
            self._event(packet, "SEQ_BACK", {"before": self._last_seq})
            return 0
        self._last_seq = packet.seq
        if lost:
            self.count["packets_lost"] += lost
            self._event(packet, "PACKETS_LOST", {"count": lost})
            self._tell_gap(f"{lost} packets from the device are missing")
        return lost


class Capture:
    """Live saving: raw bytes to disk first, then the decoder."""

    def __init__(self, parent: Path, on_packet=None, say=print) -> None:
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        for number in range(1, 1000):
            self.folder = Path(parent) / (stamp if number == 1 else f"{stamp}_{number}")
            try:
                self.folder.mkdir(parents=True)
                break
            except FileExistsError:
                continue
        self.received = 0
        self._raw = (self.folder / "raw.bin").open("xb", buffering=0)
        self._host = _text(self.folder / "host.jsonl")
        self._decoder = Decoder(self.folder, on_packet, say)
        self.recordings = self._decoder.recordings
        self._saved_at = time.monotonic()
        self._broken = False
        self.note("start")

    def note(self, event: str, **fields) -> None:
        if self._broken:
            return
        self._host.write(_line({"time": datetime.now().astimezone().isoformat(timespec="milliseconds"),
                                "raw_bytes": self.received, "event": event, **fields}))

    def feed(self, data: bytes) -> None:
        if self._broken:
            raise SaveError("the files of this capture are closed")
        try:
            rest = memoryview(data)
            while rest:
                written = self._raw.write(rest)
                self.received += written
                rest = rest[written:]
            self._decoder.feed(data)
        except OSError as error:
            raise self._stop(error) from error
        self.save()

    def save(self, now: bool = False) -> None:
        """Brings everything to the disk, at most twice per second."""
        if self._broken or not now and time.monotonic() - self._saved_at < SAVE_EVERY_S:
            return
        try:
            os.fsync(self._raw.fileno())
            self._decoder.flush()
            self._host.flush()
        except OSError as error:
            raise self._stop(error) from error
        self._saved_at = time.monotonic()

    def _stop(self, error: OSError) -> SaveError:
        self._broken = True
        self._raw.close()
        self._decoder.abandon()
        return SaveError(
            f"Cannot write to the disk any more ({error.strerror or error}). The recording stops here. "
            f"{self.received} bytes are in raw.bin, at most the last second is lost. Make room, then run: "
            f"python -m neuronic_recorder replay \"{self.folder}\"")

    def close(self) -> None:
        if self._broken:
            return
        try:
            self._decoder.close()
            self.note("end")
            self._host.close()
            os.fsync(self._raw.fileno())
        except OSError as error:
            raise self._stop(error) from error
        self._broken = True
        self._raw.close()


def replay(source: Path, out: Path | None = None, say=print) -> tuple[Path, list[str]]:
    """Makes the decoded files again. Returns the new folder and the files that differ from the old ones."""
    source = Path(source)
    raw = source / "raw.bin" if source.is_dir() else source
    if not raw.is_file():
        raise FileNotFoundError(f"There is no raw.bin in {source}")
    out = Path(out) if out else raw.parent / "replayed"
    if out.exists():
        raise FileExistsError(f"{out} is already there. Choose another folder with --out. Nothing is overwritten.")
    out.mkdir(parents=True)
    decoder = Decoder(out, say=say)
    with raw.open("rb") as handle:
        while block := handle.read(1 << 16):
            decoder.feed(block)
    decoder.close()
    different = []
    for new in sorted(path for path in out.rglob("*") if path.is_file()):
        old = raw.parent / new.relative_to(out)
        if not old.is_file() or old.read_bytes() != new.read_bytes():
            different.append(str(new.relative_to(out)))
    return out, different
