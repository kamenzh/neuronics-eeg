# Remarks about PROTOCOL.md, version 4

Found while the PC program was written. Nothing was changed in `firmware/`. Everything here was tried with a simulated board, never on real hardware.

## Settled by the lead on 2026-12-24

The program follows these. The words come into PROTOCOL.md on the firmware branch.

1. APP has the key `wifi` with `mode`, `from_ticks` and `to_ticks`. HELLO has `queue_seconds`.
2. SPITEST kind 2: offset 68 is the falling edge, offset 76 is half a clock later and is the normal point of this chip.
3. The PC counts repeated frames, because the ADS1299 sends no checksum.

4. APP has the state of the Wi-Fi in fixed keys, and `health`. `doctor` and `wifi status` read them. No text is searched any more.
5. The module's own access point always has the address 192.168.4.1.
6. A second computer gets `ERR ? BUSY`. The program tries again for 12 s, because the module needs up to 10 s to notice that a computer is gone.
7. Names and passwords are UTF-8. `WIFI SHOW` quotes them like `WIFI JOIN`.
8. Every new connection gets the last report of a traffic pattern again. `bench` compares `from_ticks` and does not take an old one for new.

## Open

**CONFIG before BEGIN.** Both orders are allowed by "BEGIN and the CONFIG packets come before its first DATA". The program accepts both. A CONFIG that belongs to no new recording has the number of the session before.
