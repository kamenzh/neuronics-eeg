"""Wi-Fi setup of the module over USB. Passwords appear on the screen only: nothing here writes a file."""

from __future__ import annotations

import json
import time

from . import proto4 as p
from .device import Device, DeviceError


def quoted(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def join_command(name: str, password: str) -> str:
    """The line for WIFI JOIN. ValueError in plain words if the values break the rules of the protocol."""
    if not 1 <= len(name.encode("utf-8")) <= 32:
        raise ValueError("The network name must have 1 to 32 bytes. A Cyrillic letter counts as 2.")
    if not 8 <= len(password.encode("utf-8")) <= 63:
        raise ValueError("The password must have 8 to 63 characters.")
    if any(ord(c) < 32 or ord(c) == 127 for c in name + password):
        raise ValueError("Name and password must not contain control characters such as Tab.")
    return f"WIFI JOIN {quoted(name)} {quoted(password)}"


JOIN_S = 40.0  # the module gives up after 30 s


def status(device: Device) -> dict:
    """The keys `wifi` and `health` of PROTOCOL.md. A report of a traffic pattern has `from_ticks` and is no status."""
    mark = device.mark()
    device.command("WIFI STATUS")
    found = device.wait(p.APP, 1, mark,
                        lambda _, c: isinstance(c.get("wifi"), dict) and "from_ticks" not in c["wifi"])
    return found[1] if found else {}


def words(state: dict) -> str:
    """The key `wifi` as one sentence."""
    if state.get("works") is False:
        return "The radio of the module did not start."
    where, address = state.get("state"), f"{state.get('address')}, port {state.get('port')}"
    if where == "joined":
        return f"The module is in the network {state.get('name') or 'that was set over USB'}. Its address is {address}."
    if where == "own":
        text = f"The module has its own access point {state.get('own_name')}. Its address is {address}."
        if state.get("back_to_own"):
            text += f" It could not join the network that is set: {state.get('problem')}."
        return text
    if where == "joining":
        problem = state.get("problem", "none")
        return "The module is joining a network" + (f", last problem: {problem}." if problem != "none" else ".")
    return "The radio is off." if where == "off" else "The module says nothing about its Wi-Fi."


def run(device: Device, action: str, ask, ask_secret, say=print) -> None:
    if action == "show":
        say("Own access point of the module. Do not pass this on:")
        say("  " + device.command("WIFI SHOW").removeprefix("WIFI SHOW").strip())
    elif action == "ap":
        device.command("WIFI AP")
        say("The module opens its own access point from now on. `wifi show` tells its name and password.")
    elif action == "join":
        name = ask("Name of the network: ")
        command = join_command(name, ask_secret("Password (it stays invisible while you type): "))
        device.command(command)
        say(f"The module now tries to join {name!r}. This can take {JOIN_S:.0f} s.")
        deadline = time.monotonic() + JOIN_S
        while (state := status(device).get("wifi", {})).get("state") == "joining" and time.monotonic() < deadline:
            time.sleep(1)
        say(words(state))
        if state.get("state") == "joined":
            say(f"From now on use: --tcp {state.get('address')}")
    elif action == "status":
        state = status(device)
        say(words(state.get("wifi", {})))
        say(json.dumps(state, indent=2, ensure_ascii=False))
    else:
        raise DeviceError(f"unknown action {action}")
