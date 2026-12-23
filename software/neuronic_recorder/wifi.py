"""Wi-Fi setup of the module over USB. Passwords appear on the screen only: nothing here writes a file."""

from __future__ import annotations

import json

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


def status(device: Device) -> dict:
    mark = device.mark()
    device.command("WIFI STATUS")
    found = device.wait(p.APP, 1, mark)
    return found[1] if found else {}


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
        say(f"The module now tries to join {name!r}. Its state is:")
        say(json.dumps(status(device), indent=2, ensure_ascii=False))
    elif action == "status":
        say(json.dumps(status(device), indent=2, ensure_ascii=False))
    else:
        raise DeviceError(f"unknown action {action}")
