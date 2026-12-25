# Programs for the module

[All pages](README.md)

The ESP32-S3-Zero needs two programs, one after the other:

| Program | When | Folder |
| --- | --- | --- |
| **EEG program** | Before the carrier is built, and again after Test A | [firmware/neuronic_s3](../firmware/neuronic_s3/README.md) |
| **Pulse source** | Only for Test A | [firmware/bench_pulser](../firmware/bench_pulser/README.md) |

> [!CAUTION]
> **USB only when the module is completely out of the carrier.** Switch both supplies off first and wait until `TP5` and `TP6` are below 0.1 V. Never put a module with a USB cable into the carrier, and never one with the pulse source on it.

There are two ways. The steps of the other pages name both: **Way A** and **Way B**. The programs are the same.

| | Way A: flash kit | Way B: ESP-IDF |
| --- | --- | --- |
| What you do | Double-click files | Type commands |
| What you install | Nothing for the module, Python 3.13 for the PC | ESP-IDF 5.5.7 and Python 3.11 or newer |
| Can you get it now? | **Not yet.** The kit comes as a file of the first [release](https://github.com/kamenzh/neuronics-eeg/releases), after the tests of the first board | **Yes** |

**Until the kit is there, take way B.**

## Which file of the kit does which command

| Way A: double-click | Way B: type |
| --- | --- |
| `FLASH.bat` | [EEG program with ESP-IDF](#eeg-program-with-esp-idf) |
| `SETUP.bat` | [PC program](#pc-program) |
| `1 Doctor over USB.bat` | `python -m neuronic_recorder doctor --port COM5` |
| `2 Show Wi-Fi name and password.bat` | `python -m neuronic_recorder wifi show --port COM5` |
| `3 Doctor over Wi-Fi.bat` | `python -m neuronic_recorder doctor --tcp 192.168.4.1` |
| `4 Synthetic recording with live window.bat` | `python -m neuronic_recorder live --tcp 192.168.4.1 --synthetic` |
| `FLASH PULSE SOURCE.bat` | [Pulse source with ESP-IDF](#pulse-source-with-esp-idf) |
| `PULSE SOURCE WINDOW.bat` | [Pulse source with ESP-IDF](#pulse-source-with-esp-idf), line 4 |

`COM5` is an example. Your number is in the Device Manager under "Ports (COM & LPT)", at **USB Serial Device (COM..)**.

## Way A: flash kit

1. Download the ZIP of the kit from the [releases](https://github.com/kamenzh/neuronics-eeg/releases) of this project. If there is none, take way B.
2. Right-click it, "Extract All...", into a folder with a short path.
3. Do the steps of [Prepare](03-prepare.md#module-03) in the lines "Way A".

## Way B: ESP-IDF and commands

### Install ESP-IDF and PuTTY, once

For Windows take the "ESP-IDF v5.5.7 - Offline Installer" from [Espressif's download page](https://dl.espressif.com/dl/esp-idf/) (1.3 GB). It adds an ESP-IDF **PowerShell** entry to the start menu. Only that window knows `idf.py`.

ESP-IDF cannot build in a folder with a space in its path. Keep ESP-IDF and this repository out of such folders.

For Test A (Way B) also install [PuTTY](https://www.putty.org/) before you go to the measuring table: Windows has no built-in serial terminal for the pulse source.

### PC program

Python 3.11 or newer from python.org. In PowerShell, in the folder of this repository:

```powershell
cd software
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\Activate.ps1
```

If Windows does not allow the last line, write `.\.venv\Scripts\python.exe` instead of `python` in all commands. After you open a new window, repeat the first and the last line.

### EEG program with ESP-IDF

1. Open the ESP-IDF PowerShell. Check the version and go to the folder:

   ```powershell
   idf.py --version
   cd firmware\neuronic_s3
   ```

   It must say `ESP-IDF v5.5.7`. Write the path of your copy of the repository before `firmware`.
2. Build. The first time takes some minutes:

   ```powershell
   idf.py -B build/release build
   ```

3. Near the end it must say `check_ram: OK`.
4. Take the module out of the carrier. Hold the **BOOT** button, plug the USB cable in, let the button go. You only need the button the first time.
5. Find the port in the Device Manager. Write it into the program, with your number:

   ```powershell
   idf.py -B build/release -p COM5 flash
   ```

   It must end with `Hash of data verified` and `Done`.
6. Press **RESET** once, or unplug and plug in again. The number of the port can change now.
7. Test it with the [PC program](#pc-program), in the folder `software` (if you have not set up `.venv` yet, do [PC program](#pc-program) first, in `module-04`):

   ```powershell
   python -m neuronic_recorder send "HELLO" --port COM5
   python -m neuronic_recorder send "SELFTEST" --port COM5
   ```

   The second one must say `OK SELFTEST PASSED`. `eeg_board NOT TESTED` is normal. No board is connected.

The LED on the module stays dark. That is normal. If a line of the self test says FAIL, see the table in [firmware/neuronic_s3](../firmware/neuronic_s3/README.md).

### Pulse source with ESP-IDF

> [!WARNING]
> With this program the module may never go into the carrier. Put a paper flag on it.

1. The EEG supply is off. Open the ESP-IDF PowerShell and go to the folder:

   ```powershell
   cd firmware\bench_pulser
   ```

2. Build and flash, with your number of the port:

   ```powershell
   idf.py build
   idf.py -p COM5 flash
   ```

3. If flashing does not start: hold `BOOT`, press and release `RESET`, release `BOOT`, flash again, then press `RESET`.
4. Open the terminal. [PuTTY](https://www.putty.org/): connection type Serial, your port, speed 115200. Under Terminal set "Local echo" and "Local line editing" to "Force on". Then you see what you type, and Enter sends the line.
5. Type `STATUS`. The answer starts with `OK`.

The commands are the same in both ways: `PULSE 500`, `REPEAT 500 10`, `T0 412.5`, `HOLD`, `FINE UP`, `FINE DOWN`, `WIDE`, `SLOW`, `COARSE`, `CONTACT`, `SCOPE 1`, `STOP`, `STATUS`. The table is in [firmware/bench_pulser](../firmware/bench_pulser/README.md).

**Order of switching:** connect USB and open the terminal first, then switch the EEG supply on. Switch the EEG supply off before you close the terminal, unplug or flash.

After Test A write the [EEG program](#eeg-program-with-esp-idf) onto the module again.
