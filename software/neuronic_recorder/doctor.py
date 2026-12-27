"""Finds the usual setup problems and says in plain words what to do."""

from __future__ import annotations

from binascii import crc_hqx
import re
import socket
import time

from . import proto4 as p, wifi
from .device import BoardFault, Busy, Device, DeviceError, Refused
from .faults import FAULTS, explain

LISTEN_S = 5.0
UNDOCK = ("switch the EEG supply off, then the host supply, wait until TP5 and TP6 are below 0.1 V, take the module out "
          "of the carrier, only then connect USB")

# name: (what is wrong, what to do)
PROBLEMS = {
    "PORT NOT FOUND": ("There is no such serial port.",
                       "Is the module still in the carrier? There USB is blocked on purpose: " + UNDOCK + ". If it is out: "
                       "use a USB cable that also carries data (many only charge), and one of the ports listed here."),
    "PORT IN USE": ("Another program has this serial port open.",
                    "Close the serial monitor, `idf.py monitor`, the Arduino IDE and every other window with this program. "
                    "Then unplug the module and plug it in again."),
    "WRONG PROTOCOL": ("The device sends packets, but not of protocol 4.",
                       "This program reads A0.8 devices. Is the right board connected? Flash the A0.8 firmware from "
                       "firmware/neuronic_s3. The commands `record` and `hello` still understand the older protocol 1."),
    "WRONG FIRMWARE": ("Something answers, but it is not the Neuronic firmware.",
                       "Flash the A0.8 firmware from firmware/neuronic_s3. If the text says \"waiting for download\", "
                       "press RESET on the module or unplug it and plug it in again without holding BOOT."),
    "WI-FI NOT JOINED": ("This computer is not in the network of the module.",
                         "Open the Wi-Fi list of Windows and join the network of the module. Windows may say \"no internet\", "
                         "that is right. If Windows refuses the password, see WRONG PASSWORD. If the network is not in the list: "
                         "is the host supply on, and is the module within a few metres? For the name: " + UNDOCK
                         + " and run `wifi show`."),
    "WRONG PASSWORD": ("The Wi-Fi password is not accepted.",
                       "For the network of the module: " + UNDOCK + " and run `wifi show`. It prints the right password. "
                       "In Windows choose \"Forget\" for this network, then join again. For your own network: run `wifi join` "
                       "again and mind capital letters."),
    "NETWORK NOT FOUND": ("The module does not find the network that it should join.",
                          "The module only knows 2.4 GHz networks. Is the router near, and is the name right, with capital "
                          "letters? To set it again: " + UNDOCK + " and run `wifi join`, or `wifi ap` for the module's own network."),
    "RADIO DOES NOT START": ("The Wi-Fi of the module does not work.",
                             "Switch the module off and on. If it stays like this: " + UNDOCK + ", run `send SELFTEST` and "
                             "look at `wifi` and `memory`. Recording is not possible without Wi-Fi, because USB is blocked when docked."),
    "FIREWALL": ("This computer is in the right network, but the connection is blocked or nobody answers.",
                 "First check the address. Then allow Python in the Windows firewall for private networks, and switch a VPN off. "
                 "In a school network ask if devices may talk to each other (\"client isolation\"), or use the module's own "
                 "network. For a docked restart, EEG supply off, then host off. Check TP5 and TP6 below 0.1 V. "
                 "Only after the setup checks, switch the host on first and EEG second."),
    "NOBODY LISTENS": ("The address answers, but not on this port.",
                       "Is it the address of the module? Is the A0.8 firmware on it? Wait 10 s after switching on. "
                       "The port is 5299."),
    "ADDRESS UNKNOWN": ("This name or address does not exist.",
                        "Type the address in numbers, for example --tcp 192.168.4.1"),
    "MODULE BUSY": ("Another computer or another window controls the module.",
                    "Only one can do that. Close this program everywhere else, then wait 15 s and try again."),
    "NO DATA": ("The connection is open, but nothing comes.",
                "Over USB: is the "
                "A0.8 firmware on the module? Then switch the module off and on. If it stays silent, flash it again."),
    "COMMAND REFUSED": ("The module works, but it did not take a command in its present state.",
                        "Close every other window with this program, wait 15 s and run the same line again. If it stays: "
                        "EEG supply off, host supply off. Check TP5 and TP6 below 0.1 V before any restart. "
                        "Review the setup, then host supply on, EEG supply on."),
    "BOARD NOT ANSWERING": ("The module works, but the EEG board does not.",
                            "Read the fault below and look at the places it names."),
}


def connection_problem(error: Exception, port: str | None = None, host: str | None = None) -> str:
    """The name in PROBLEMS for an error while connecting."""
    text = f"{type(error).__name__} {error}"
    if port:
        if re.search(r"PermissionError|Access is denied|\(13,|in use|busy", text):
            return "PORT IN USE"
        return "PORT NOT FOUND"
    if isinstance(error, socket.gaierror):
        return "ADDRESS UNKNOWN"
    if isinstance(error, ConnectionRefusedError):
        return "NOBODY LISTENS"
    if isinstance(error, PermissionError):
        return "FIREWALL"
    return "FIREWALL" if host and same_network(host) else "WI-FI NOT JOINED"


def same_network(host: str) -> bool:
    """True if this computer has an address beside `host` (the first three numbers are equal)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect((host, p.TCP_PORT))  # sends nothing, only asks Windows for the way
            return probe.getsockname()[0].rpartition(".")[0] == socket.gethostbyname(host).rpartition(".")[0]
    except OSError:
        return False


def versions(data: bytes) -> set[int]:
    """Protocol versions of all complete packets in `data`. The frame is the same in versions 1, 3 and 4."""
    found, at = set(), data.find(p.SYNC)
    while at >= 0:
        length = int.from_bytes(data[at + 4 : at + 6], "little")
        end = at + 6 + length
        if length <= p.PAYLOAD_MAX and end + 2 <= len(data) \
                and crc_hqx(data[at + 2 : end], 0xFFFF) == int.from_bytes(data[end : end + 2], "little"):
            found.add(data[at + 2])
        at = data.find(p.SYNC, at + 1)
    return found


def listen(transport, seconds: float = LISTEN_S) -> bytes:
    """Asks HELLO and collects bytes until a complete packet is there or the time is over."""
    data = b""
    transport.send(b"HELLO\n")
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline and not versions(data):
        try:
            data += transport.receive(0.2).data
        except TimeoutError:
            pass
        except ConnectionError:
            break
    return data


def heard_problem(data: bytes) -> str | None:
    """The name in PROBLEMS for what came after HELLO. None if it is protocol 4."""
    if not data:
        return "NO DATA"
    found = versions(data)
    if p.VERSION in found:
        return None
    return "WRONG PROTOCOL" if found else "WRONG FIRMWARE"


def tell(name: str, say=print, extra: str = "") -> None:
    problem, cure = PROBLEMS[name]
    say(f"PROBLEM: {name}. {problem}{' ' + extra if extra else ''}\n  What to do: {cure}")


def serial_ports() -> list[str]:
    from serial.tools import list_ports

    return [f"{port.device}  {port.description}" + ("  <- looks like the module" if port.vid == 0x303A else "")
            for port in list_ports.comports()]


def run(connect, port: str | None, host: str | None, wake: bool = False, say=print, ports=serial_ports) -> bool:
    """All checks one after another. True if nothing is wrong."""
    if wake and port:
        say("WAKE requires Wi-Fi. USB must be unplugged before docking the unpowered module.")
        return False
    try:
        transport = connect()
    except OSError as error:
        tell(connection_problem(error, port, host), say, f"({port or host})")
        if port:
            say("Serial ports of this computer:" + "".join(f"\n  {line}" for line in ports() or ["none"]))
        return False
    say("OK: the connection opens.")
    try:
        data = listen(transport)
    except OSError as error:
        say(f"The connection broke at once: {error}")
        data = b""
    finally:
        transport.close()
    problem = heard_problem(data)
    if problem:
        text = "".join(chr(b) for b in data[:200] if 32 <= b < 127)
        found = sorted(versions(data))
        tell(problem, say, f"It speaks version {found}." if found else f"It says: {text}" if text else "")
        return False
    try:
        device = Device(connect, say=say)
    except OSError as error:
        tell(connection_problem(error, port, host), say)
        return False
    try:
        return _device(device, wake, say, wireless=not port)
    except Busy:
        tell("MODULE BUSY", say)
        return False
    except Refused as error:
        tell("COMMAND REFUSED", say, str(error))
        return False
    except DeviceError as error:
        tell("NO DATA", say, str(error))
        return False
    finally:
        device.close()


def _device(device: Device, wake: bool, say, wireless: bool) -> bool:
    hello = device.check_protocol()
    say(f"OK: protocol 4, firmware {hello.get('firmware')}, git {hello.get('git')}, build {hello.get('build')}, "
        f"state {hello.get('state')}.")
    if hello.get("dirty"):
        say("Note: this firmware was built with changes that are not in Git. Bench reports will say so.")
    if hello.get("synthetic"):
        say("Note: this is the SYNTHETIC source. Nothing it sends is a measurement.")
    status = wifi.status(device)
    state, health = status.get("wifi", {}), status.get("health", {})
    if state.get("works") is False:
        tell("RADIO DOES NOT START", say)
        return False
    trouble = {"wrong password": "WRONG PASSWORD", "network not found": "NETWORK NOT FOUND"}.get(state.get("problem"))
    if trouble and wireless and state.get("state") == "own":  # this computer is connected through exactly this network
        say(f"Note: {wifi.words(state)} That does not disturb: you are connected to it now. "
            f"To repair it later: {UNDOCK} and run `wifi join` or `wifi ap`.")
    elif trouble and state.get("state") != "joined":
        tell(trouble, say, wifi.words(state))
        return False
    else:
        say(f"{'OK: ' if state else ''}{wifi.words(state)}")
    if health.get("switched_off_by"):
        say(f"Note: before its last restart the module switched the boards off because of: {health['switched_off_by'].strip()}. "
            f"Reason of the restart: {hello.get('reset_reason')}.")
    if health.get("flash_writes_refused"):
        say(f"Note: something tried to write to the flash {health['flash_writes_refused']} times while a board was on. Report this.")
    device.command("STATS")
    old = device.stats["last_fault"]
    if old and not wake:
        tell("BOARD NOT ANSWERING", say)
        say(explain(old))
        say("This fault is stored until the next start. If you have repaired it already, run doctor with --wake.")
        return False
    if not wake:
        say("OK: no fault is stored. The EEG board test comes after the guide checks. Unplug USB before "
            "docking with both supplies off. Use doctor with --wake over Wi-Fi.")
        return True
    if old:
        say(f"Note: fault {old} is stored from before. The new start now shows whether it is still there.")
    # A previous window may have disappeared while recording.
    if not _confirmed_off(device, say):
        return False
    say("Starting the EEG board:")
    mark = device.mark()
    try:
        device.wake(retry=True)
    except BoardFault as fault:
        tell("BOARD NOT ANSWERING", say)
        say(str(fault))
        return False
    finally:
        off = _confirmed_off(device, say)
    if not off:
        return False
    found = max((state["boards"] for _, state in device.since(mark, p.STATE)), default=0)
    say("OK: the EEG board answers and has passed its start. Found: "
        + ("base and expansion." if found == 3 else "the base alone. If an expansion is fitted, its ADC does not answer."))
    return True


def _confirmed_off(device, say) -> bool:
    try:
        device.sleep()
        return True
    except (DeviceError, OSError) as error:
        say(f"SLEEP was not confirmed ({error}). Switch the EEG supply off now, then the host supply. "
            "Wait for TP5 and TP6 below 0.1 V. Review the failure before reconnecting.")
        return False


def faults_text(code: int | None = None) -> str:
    return "\n".join(explain(number) for number in ([code] if code is not None else FAULTS))
