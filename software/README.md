# PC program for the Neuronic A0.8 board

It records, shows and tests the A0.8 board with the ESP32-S3-Zero over Wi-Fi or USB.

**No electrodes on people or animals: the boards have no isolation. Dummy sources only.**

**The board has never been built, and this program has never talked to real hardware.** Everything here was tested with a simulated device. No number in the tests is a measurement.

The older device with the ESP32-P4 (protocol 1) still works, see [README_P4.md](README_P4.md).

## Install (Windows, once)

You need Python 3.11 or newer from python.org. In PowerShell, in the folder of the repository:

```powershell
cd software
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\Activate.ps1
```

If Windows does not allow the last line, write `.\.venv\Scripts\python.exe` instead of `python` in all commands below. After you open a new window, repeat the first and the last line.

## First session, without any board

1. Start the pretended device and leave this window open:

   ```powershell
   python -m neuronic_recorder simulator
   ```

2. Open a second window, go to `software` again and look at the data:

   ```powershell
   python -m neuronic_recorder live --tcp 127.0.0.1
   ```

   A window with 12 lines opens after about 12 seconds. It says BENCH ONLY and SYNTHETIC. Close it to stop.

3. Record ten seconds without a window:

   ```powershell
   python -m neuronic_recorder record --tcp 127.0.0.1 --duration 10
   ```

   The last lines tell the folder and the verdict.

4. Try a bench step. The first steps are for the base alone, so stop the pretended device with Ctrl+C and start it with one board:

   ```powershell
   python -m neuronic_recorder simulator --boards 1
   ```

   Then, in the second window:

   ```powershell
   python -m neuronic_recorder bench C3 --board "practice" --tcp 127.0.0.1
   ```

   Type any readings. Nothing can become PASS here: a good line says SIMULATED, and so does the report. Some lines say FAIL although you did nothing wrong, because the numbers are invented: the noise in G1. G9 ends as INVALID, because the pretended board has no 50 Hz.

   Steps where the recording must stop (C5.2, C6, E8, F1, F2, F3) wait for you to cause a fault. For them start the pretended device with `--fault stop`: it stops 8 s after the recording begins. F4, F5 and F6 need real supplies and wires and cannot be practised.

## First session with the bare module on USB

The module must be out of the carrier. Its firmware is described in `firmware/neuronic_s3`.

1. Find the port and check the connection. If something is wrong, `doctor` says what to do:

   ```powershell
   python -m neuronic_recorder doctor
   python -m neuronic_recorder doctor --port COM4
   ```

2. Read the name and password of its Wi-Fi. They appear on the screen only:

   ```powershell
   python -m neuronic_recorder wifi show --port COM4
   ```

   To use your own network instead: `wifi join`. It asks for name and password, and the password stays invisible.

3. Join that Wi-Fi in Windows. "No internet" is normal. Then test the whole way with invented data from the module:

   ```powershell
   python -m neuronic_recorder doctor --tcp 192.168.4.1
   python -m neuronic_recorder record --tcp 192.168.4.1 --synthetic --duration 60
   ```

## First session with the board

Only after the steps before firmware in [BENCH.md](tests/contract/BENCH.md) have passed. Unplug USB, put the module into the carrier. Host supply on first, EEG supply second.

```powershell
python -m neuronic_recorder doctor --tcp 192.168.4.1 --wake
python -m neuronic_recorder bench C3 --board "base 1"
python -m neuronic_recorder bench
```

The last line lists all steps in their order. If `doctor` shows a fault, repair it and run the same line again: it starts the board anew.

Before long measurements put the laptop on its charger and leave the lid open. The program keeps Windows awake, but it cannot stop the lid or an empty battery.

Afterwards: EEG supply off, host supply off, wait until TP5 and TP6 are below 0.1 V.

## Commands

| Command | What it does |
| --- | --- |
| `record` | Saves a recording. `--mode`, `--gain`, `--boards`, `--duration`, `--synthetic` |
| `live` | The same with a window, until you close it |
| `replay FOLDER` | Makes the decoded files again from the raw bytes and compares them |
| `bench STEP` | Guided tests C3 to G10 with a report |
| `doctor` | Finds setup problems. `--fault 3` explains one fault code, `--faults` all of them |
| `wifi` | `show`, `join`, `ap`, `status`, over USB only |
| `send "STATS"` | One command of the protocol |
| `simulator` | The pretended device. `--list-faults` shows what can be made to go wrong |

`python -m neuronic_recorder record --help` explains the options of one command.

## Files of a recording

They are in `data/recordings`, which Git ignores. One start of the program makes one folder:

| File | Content |
| --- | --- |
| `raw.bin` | Every received byte, written before anything is decoded |
| `host.jsonl` | What the computer did, with its clock: commands, lost connections. The last line is `end`. If it is missing, the program was interrupted |
| `events.jsonl` | Every packet except samples and Wi-Fi filler, with its place in `raw.bin`, also rejected ones |
| `summary.json` | Counts and one verdict per recording |
| `boot..._session..._epoch...` | One folder per recording |

In the folder of a recording:

| File | Content |
| --- | --- |
| `samples.csv` | Index, times in ticks (80 per us), status words, raw codes. Microvolt = code x `uv_per_code` |
| `gaps.csv` | Missing samples and missing packets |
| `stats.csv` | Counters of the device, once per second |
| `recording.json` | Verdict, settings, registers, END, firmware, repeated frames |

Synthetic samples are in `samples_SYNTHETIC.csv`. If the device says that the start of a fault is unknown, the file is called `samples_INVALID.csv`. **Do not use it.** After a fault the device may start again by itself. That is a new recording in its own folder, and the program never joins two.

A crash, a pulled plug or a full disk costs at most the last second. The bytes before that are in `raw.bin`. Then run `replay`.

**Repeated frames.** The ADS1299 sends no checksum. A frame that it sends twice looks right to the firmware. So the program counts samples whose six codes are all the same as in the sample before. Shorted inputs, synthetic data and boards with all channels at the end of their range are not counted. One wrong bit inside a channel value cannot be found by anyone.

## Bench tests

Each step says what to connect, where to put the probe, what the program does, and which safety lines belong to it. Then it asks for your readings. `4,50` and `4.50` both work.

| Verdict | Meaning |
| --- | --- |
| PASS | Everything was measured and is inside the limits |
| FAIL | One value is outside. Find the cause, then the whole step starts again. The old result stays in the report |
| NOT DONE | A reading or a part is missing |
| INVALID | The measurement cannot be judged, for example samples are missing or the firmware changed in the middle |
| SIMULATED | The data did not come from a board |

A scope shows two points at a time. So C5.2, C6, E8 and F1 to F3 make one fault for each pair of points. Each pair is saved on its own.

Type `stop` at any question. The same command goes on later where you stopped. The report is in `data/bench/board_<name>`, as `report.md` and `report.json`. Steps G1 to G10 are done twice: `--setup base` and `--setup stack`.

All limits are in `neuronic_recorder/limits.py`, each with its line in BENCH.md. A test compares every one with a copy of the plan in `tests/contract`. If BENCH.md changes, replace the copy, and the tests show which lines to correct.

### How noise is calculated

1. The first 2 s of a recording are cut off, then exactly 60 s are used. A gap makes the step INVALID.
2. The signal is cut into pieces of 4 s that overlap by half. From each piece a straight line is taken away. That removes offset and slow drift.
3. Each piece gets a Hann window and a Fourier transform. The powers are averaged (Welch's method).
4. The power from 0.5 to 40 Hz is added up, the two edge values count half. The square root is the noise in uV rms.

There is no filter that has to settle. Known signals prove it in `tests/test_noise.py`: white noise, sines inside, outside and exactly at the edges (3 dB down), an offset, drift and a strong 50 Hz hum.

**G3 with the radio off.** The board cannot send then, and its memory holds only a few seconds. So the program switches the radio off for 10 s again and again. It uses only samples that lie fully inside the quiet time, until 60 s are together. It averages the noise power of the blocks and never joins them.

Then Windows looks for another network and may stay there. Before E7 and G3, switch off "Connect automatically" for the other networks nearby. If the program asks, join the Wi-Fi of the board again by hand. It waits up to 5 minutes, and no sample of the quiet time is lost, because the board keeps them. With `wifi join` (the board in your own network) the computer does not lose its network at all.

**Room on the disk.** In E7 and G3 the board keeps the radio busy with filler. It goes into `raw.bin` like every other byte: up to 1.3 GB for the ten minutes of E7 and 0.2 GB for G3. Have 5 GB free. When the report is good, `raw.bin` of these two steps may be deleted.

**G9.** The power within 1 Hz of 50 Hz on channel 1 with 0 pairs, divided by the same with 6 pairs, in dB.

## Decisions

| Decision | Reason |
| --- | --- |
| CSV for samples, not NPZ | It can grow during a recording, so a crash keeps what is there. Excel opens it. `raw.bin` is the compact copy |
| Raw bytes once per connection, not per recording | Which recording a byte belongs to is known only after decoding, and raw comes first |
| tkinter for the live view | It comes with Python, and lines are all it draws. The window is its own process with a short queue that is never waited for |
| No new packages | The CRC, TCP and JSON are in the standard library |
| Bench steps only over Wi-Fi | While the module is docked, USB is blocked |
| One switch-off or one stop for each pair of probes | BENCH line 314 says "one probe on `TP8`, the other on the signal", and a scope with two probes cannot see more |
| Missing samples make a step INVALID. Only C3, C6, E6 and F1 to F3 go on and note the number, E7 has its own limit | A step may only judge what it has seen |
| E7 with Wi-Fi sending is INVALID, not FAIL, if the connection breaks | The board ends its traffic pattern then, so the ten minutes are not complete. It says nothing about the board |
| A fault while a person reads a value is a FAIL, also if the board starts again by itself | A supply that fails for a moment must not stay unseen. After the new start BIAS would be off, too |
| Each of the 20 starts in C5.1 and E8 includes switching the EEG supply off and on | It is the stricter reading of "20 starts" |
| "About 0.5 uV" in G1 means 0.25 to 1.0 uV | BENCH gives no tolerance. The report says that this one is ours |
| E4 allows 0.1 V around 8.0 and 9.0 V, never outside 8.0 to 9.0 V | BENCH gives no tolerance |
| C4.3 and E7: the period may be 1 us off, and no single period may differ from the usual one by half of 0.49 us | Both crystals have a tolerance, but one false clock must be found |
| First DRDY: 16.0 ms, 0.05 ms allowed | BENCH prints one digit after the point |
| CONFIG3 is compared without bit 0 | This bit can only be read |
| Steps where BENCH sets no limit (G2, G3, G4, offsets) | PASS only means that the value was measured and noted. The report says "none, only noted" |
| A repeated frame is a FAIL | It is a stale sample (BENCH line 406) |
| `record` lets the device start again after a fault, `bench` does not count that as good | The files stay separate either way |

## Tests

```powershell
python run_tests.py
```

It runs all tests in several processes at the same time, in about a minute. `python -m pytest` runs the same tests one after another and takes longer.

Not tested, because there is no hardware: a real USB port with the module, real Wi-Fi with its losses, the real radio pauses of G3, and every reading of a real board. Remarks about the protocol are in [PROTOCOL_REMARKS.md](PROTOCOL_REMARKS.md).
