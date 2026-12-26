# Firmware for the Neuronic A0.8 board on the ESP32-S3-Zero

It starts one or two EEG boards safely, records 6 or 12 channels at 250 samples per second, and sends every sample to the computer over Wi-Fi or USB.

> **Bench use only. Never connect electrodes to people or animals: the boards have no isolation. Use dummy sources.**
>
> **This firmware has never run on real hardware.** It was tested on a PC and in an emulator, with a software model of the board. Start with the [A0.8 bench plan](../../hardware-a0.8/BENCH.md) and save the [hardware-only evidence](docs/HARDWARE_ONLY.md). The [PC test copy](../../software/tests/contract/BENCH.md) must match the plan after line-ending normalization.

## 1. Two rules before you touch anything

1. **USB only when the module is completely out of the carrier.** Switch both supplies off first and wait until TP5 and TP6 are below 0.1 V. Never put a module with a USB cable into the carrier.
2. **The first WAKE only after the steps of BENCH.md that come before C3 have passed.**

## 2. Put the firmware on the module

You need a USB-C cable that carries data and ESP-IDF **5.5.7**. For Windows take the "ESP-IDF v5.5.7 - Offline Installer" from [Espressif's download page](https://dl.espressif.com/dl/esp-idf/) (1.3 GB). ESP-IDF cannot build in a folder with a space in its path, so keep both ESP-IDF and this repository out of such folders.

1. The installer adds an ESP-IDF **PowerShell** entry to the start menu. Open it: an ordinary PowerShell window does not know `idf.py`. Check the version and go to this folder:

   ```powershell
   idf.py --version
   cd <repository>\firmware\neuronic_s3
   ```

   It must say `ESP-IDF v5.5.7`.

2. Build. The first time takes some minutes:

   ```powershell
   idf.py -B build/release build
   ```

   Near the end it must say `check_ram: OK`.

3. Take the module out of the carrier. Hold the **BOOT** button, plug the USB cable in, let the button go. You only need the button the first time.

4. Find the port. In the Device Manager under "Ports (COM & LPT)" there is a new **USB Serial Device (COM..)**. Below it is COM5, take your number:

   ```powershell
   idf.py -B build/release -p COM5 flash
   ```

   It must end with `Hash of data verified` and `Done`.

5. Press **RESET** once, or unplug and plug in again. The number of the port can change now.

The LED on the module stays dark. That is normal: the firmware does not use it. A terminal program shows unreadable characters. That is also normal, because the data is not text. Use the PC program in `software`.

## 3. First contact, without any board

Do this with the bare module on USB. It is safe, nothing is connected. Work in the folder `software`, see its README.

| Step | Type | It must say |
| --- | --- | --- |
| 1 | `python -m neuronic_recorder doctor --port COM5` | The program finds the module and shows its firmware |
| 2 | `python -m neuronic_recorder send "HELLO" --port COM5` | `"protocol":4`, `"hardware_tested":false`, `"queue_seconds":10` |
| 3 | `python -m neuronic_recorder send "SELFTEST" --port COM5` | `OK SELFTEST PASSED` |
| 4 | `python -m neuronic_recorder record --synthetic --duration 10 --port COM5` | A recording marked SYNTHETIC without gaps. These are invented numbers made in the module, not a measurement |

What SELFTEST looks at:

| Line | Meaning | If it says FAIL |
| --- | --- | --- |
| `pins_safe` | all outputs stand in their safe state | Something is connected to the module, or a pin is damaged. Take it out of everything and try again |
| `run_ok_low` | `RUN_OK` is low without a board | Same |
| `clocks`, `capture` | the clock and the time stamps, with edges made inside the chip | Press RESET. If it stays, use another module |
| `fast_switch_off` | the interrupt that switches the board off. `NOT TESTED` is possible, then only the bench can show it | Same |
| `spi_inside_chip` | the SPI hardware, without its pins | Same |
| `queues`, `memory` | memory of the module | Press RESET. If it stays, report the numbers |
| `settings_memory` | the place of the Wi-Fi settings | Flash again after `idf.py -B build/release -p COM5 erase-flash`. This makes a new password |
| `flash_gate` | nothing tried to write while a board was on | Report it, this is an error in the firmware |
| `wifi` | the radio started | Press RESET. If it stays, use another module |
| `chip_temperature` | sensor in the chip | Report it |
| `eeg_board` | always `NOT TESTED`: this test never touches a board | |

## 4. Set up Wi-Fi, over USB

In the carrier USB is blocked, so Wi-Fi is the only way then. Do this before you dock.

**Own network of the module. This is how it starts.**

1. `python -m neuronic_recorder wifi show --port COM5` shows the name (`Neuronic-` and four characters) and the password. The module made the password itself at its first start. Write it on a label **under** the module, not into a chat or a file that you share.
2. Join this network in Windows. "No internet" is right.
3. `python -m neuronic_recorder doctor --tcp 192.168.4.1`

**Or your own router.** Only 2.4 GHz, with WPA2 or WPA3.

1. `python -m neuronic_recorder wifi join --port COM5`
2. `python -m neuronic_recorder wifi status --port COM5` shows the address after some seconds. Use it after `--tcp`.

Wrong password, or the router is not there? After 30 seconds the module opens its own network again. If a working network disappears, the same happens after 60 seconds. So you can always reach it at 192.168.4.1. It tries your router again after a restart. `wifi ap` goes back to the own network for good.

## 5. Dock, and the first WAKE

1. Both supplies off, TP5 and TP6 below 0.1 V.
2. Unplug USB. Put the module into the carrier, ribbon and `RUN_OK` wire in.
3. Host supply on. The module starts, and its Wi-Fi appears after some seconds.
4. EEG supply on.
5. Connect over Wi-Fi and let the program guide you through step C3:

   ```powershell
   python -m neuronic_recorder doctor --tcp 192.168.4.1
   python -m neuronic_recorder bench C3 --board "base 1"
   ```

`WAKE` needs about 11.5 seconds. Most of it is the capacitor VCAP1, and nobody may shorten that. Then the state is READY.

To switch off: let the program end, Ctrl+C ends a recording. It sends `STOP` and `SLEEP` by itself. If you are not sure: `python -m neuronic_recorder send "SLEEP" --tcp 192.168.4.1`. Then EEG supply off, host supply off, and wait until TP5 and TP6 are below 0.1 V.

## 6. When something goes wrong

**Where the table says "bare module on USB": first both supplies off, wait until TP5 and TP6 are below 0.1 V, and take the module out of the carrier. Only then plug USB in.**

After every fault the board is off (`IF_EN` low). Some faults may pass, then the module tries again by itself, at most three times. Each try is a new recording. **The three tries count from your last `START` or `WAKE` and never come back by themselves.** So a long recording can end for good at its fourth fault. Look at it from time to time. `doctor --fault <number>` explains every number. All of them are in [PROTOCOL.md](PROTOCOL.md) section 5.

| What you see | Cause | Do this |
| --- | --- | --- |
| No COM port | The cable only charges, or the module is in a strange state | Other cable. Hold BOOT while you plug in, then flash again |
| Port is there, no answer | Another program has the port | Close it. Press RESET |
| `ERR ? BUSY` | Another computer or window has the module | Close the other one. A dead connection is dropped by itself after 3 to 10 seconds |
| Wi-Fi name not there | Radio off for Test G3, or it joined your router | Wait for the end of the test. If it stays away: `wifi status` with the bare module on USB |
| Windows: wrong password | Letters mixed up | `wifi show` with the bare module on USB. The password never has 0, o, 1, i or l |
| `RUN_OK_TIMEOUT` (3) | EEG supply off, `RUN_OK` wire missing, or with one board the wire in `J18` missing | Check these three. Is TP9 (`MOD`) high? |
| `RUN_OK_FELL` (1) | A supply or the clock of the board failed, or the wire came off | Measure 5 V and 3.3 V at TP5 and TP6. Then `WAKE` |
| `RUN_OK_STUCK` (4) | `RUN_OK` is high although the board is off | Supplies off. Look for a short at the wire |
| `NO_ANSWER` (10), `WRONG_ID` (11), `ID_UNSTABLE` (12) | Ribbon, solder joints, or not an ADS1299-6 | Check the ribbon and `U1`. One board alone: try `WAKE 1` |
| `WRONG_SLOT` (13), `BOARD_COUNT` (14) | Boards stacked wrongly, or not the number you asked for | Supplies off, check the stack |
| `SUPPLY_RANGE` (22), `BOARD_POWER` (5, 6) | Supply of one board out of range | Measure TP5 and TP6 |
| `READBACK` (20), `SPI_ERROR` (30) | Wrong bits on the ribbon | Is it the 152 mm ribbon? It must never be longer than 175 mm. Then BENCH C4 |
| `PERIOD` (44), `EDGE_...` (40 to 42), `SKEW` (43) | A clock pulse was lost or added, or a wire is loose | BENCH C4.3 and E7 |
| Recording stopped for good, `START` answers `ERR START STATE` | The board is `LOCKED` after the fourth fault | Read the fault number, remove the cause, `WAKE` |
| `ERR ... STATE` | The command is not possible now | See the table in PROTOCOL.md section 6 |
| `This module cannot work: ...` | The hardware of the chip did not start | Use another module |
| `reset_reason` says `crash` or `watchdog` | An error in the firmware. The board was switched off | Send the answer of `WIFI STATUS` and what you did last |

## 7. For whoever changes the firmware

| Command | What |
| --- | --- |
| `mingw32-make` in `test_host` | tests on the PC, needs the UCRT64 gcc of MSYS2 first in `PATH` |
| `idf.py -B build/release build` | release |
| `idf.py -B build/debug -DNEU_VARIANT=debug build` | more checks. Every packet then carries DEBUG_BUILD |
| `idf.py -B build/qemu -DNEU_VARIANT=qemu build` | for the emulator only. **Never flash it** |
| `python tools/qemu_session.py --build build/qemu` | runs three sessions in the emulator, about a minute |

Changed a file `sdkconfig.*`? Delete `sdkconfig` in the build folder first, otherwise the old values stay.

What it must do: [docs/SPEC.md](docs/SPEC.md). How it works: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Why it is so: [docs/DECISIONS.md](docs/DECISIONS.md). What nobody knows yet: [docs/OPEN_POINTS.md](docs/OPEN_POINTS.md) and [docs/HARDWARE_ONLY.md](docs/HARDWARE_ONLY.md).
