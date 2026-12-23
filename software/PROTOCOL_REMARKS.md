# Remarks about PROTOCOL.md, version 4

Found while the PC program was written. Nothing was changed in `firmware/`.

## Settled by the lead on 2026-12-24

The program follows these. The words come into PROTOCOL.md on the firmware branch.

1. APP has the key `wifi` with `mode`, `from_ticks` and `to_ticks`. HELLO has `queue_seconds`.
2. SPITEST kind 2: offset 68 is the falling edge, offset 76 is half a clock later and is the normal point of this chip.
3. The PC counts repeated frames, because the ADS1299 sends no checksum.

## Open

1. **State of the Wi-Fi in APP.** The page does not say how `WIFI STATUS` reports "joined", "wrong password", "network not found", or the address of the module. `doctor` looks for the words "wrong password", "auth fail" or "handshake" in it. A fixed key would be better, for example `"join": "ok" | "wrong_password" | "not_found"` and `"ip"`.
2. **Answer of `WIFI SHOW`.** It is not said if name and password are quoted as in `WIFI JOIN`. The program shows the text as it comes.
3. **Address of the module.** The page names the port 5299 but no address. The program suggests 192.168.4.1, the usual one of an ESP32 access point.
4. **Second computer.** SPEC C2 says that one client controls. The page does not say what a second one gets. `doctor` can only say "no data".
5. **Letters outside ASCII.** A command is "printable text". It is not said if UTF-8 is allowed in a network name. The program sends UTF-8.
6. **CONFIG before BEGIN.** Both orders are allowed by "BEGIN and the CONFIG packets come before its first DATA". The program accepts both. A CONFIG that belongs to no new recording has the number of the session before.
7. **After the radio was off.** If the connection breaks during `WIFI MODE OFF`, the APP packet with `to_ticks` must be sent after the computer is connected again. Without it G3 and E7 are INVALID.
