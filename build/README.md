# Build your own Neuronic

Print [six bench worksheets](../docs/LAB_CARDS.pdf) and keep [the evidence checklist](../docs/FIRST_BUILD.md) with the board. The paper and web instructions have no automatic locks. Repeat the setup checks for every visit or equipment change. A failed or missing prerequisite blocks the next dependent step.

> [!IMPORTANT]
> **No board of this design has been built and tested yet. The first one is being built in January 2027. If you build now, you are a tester.**

> [!CAUTION]
> **This is a bench instrument. Electrodes stay off people and animals: the boards have no isolation.** No electrodes on a person until the checks for that are done, never with a mains supply or USB connected. No page here contains these checks. All tests use a dummy source made of resistors.

![The finished stack from above: base on top, expansion below, eight jacks on the base and six on the expansion](pictures/stack.webp)

*A picture calculated from the board file, not a photo.*

These pages show how to order, solder, program and test an EEG amplifier with your own hands. You need no other papers.

## What it is

- One four-layer board, 94 x 100 mm, built twice: the **base** on top and the **expansion** below it.
- Each board has one `ADS1299-6` with six channels. Together they record 12 channels, 250 samples per second and channel.
- The base also works alone with six channels.
- An ESP32-S3-Zero on a small carrier board sends the data over Wi-Fi to a PC.
- You solder 219 parts on the base and 148 on the expansion, by hand.

## What was checked, and what was not

| Checked on a computer | Not checked |
| --- | --- |
| Design rules, connections and parts lists of the board | Any real board. No reading, noise value or current in these pages was measured on a built board |
| The program of the module, in an emulator with a model of the board | The program on a real module |
| The PC program, with a simulated board | The PC program with a real board |
| The limits of every reading, against the design | The times. They are estimated |

The results are in [VERIFICATION.md](../hardware-a0.8/VERIFICATION.md). Four points are open there until a real board passes them: the interrupted supply (F-01, Test A4), the long sockets between the boards (V-08), the USB guard (V-09) and the height of the stack (V-10). The steps of these pages check them. One thing is left out: V-08 also asks to join and separate the stack five times. Here it is joined once, because every time can bend one of the 36 pins.

## Is this something for you?

**Skills.** You have soldered before. You do not need to know small parts: [Practice](05-practice.md) comes before the real boards, with two chips of 64 legs. You can use a multimeter. For the tests you need somebody who knows an oscilloscope, or time to learn it.

**Time.** About 120 hours in total: 79 hours at a soldering table and 41 hours at a measuring table. Estimated, not measured.

**Computer and 3D print.** You need a **Windows PC** with Python 3.11 or newer (and until the flash kit exists, ESP-IDF v5.5.7 and [PuTTY](https://www.putty.org/)). You also need a **3D printer or 3D-print service** to print the mandatory USB guard ([usb_guard.stl](../hardware-a0.8/harness/usb_guard.stl)) before using the carrier.

**Tools for the soldering table.** Iron with a set temperature, hot air, flux, magnifier, multimeter. The full list is in [parts/tools.csv](parts/tools.csv) (also shown on [Order the parts](02-parts.md)).

**Instruments for the measuring table.** You can borrow them:

- Two supply outputs, 8 to 9 V, 0.5 A, each with an adjustable current limit.
- Oscilloscope with two channels, 100 MHz, infinite persistence, peak detect, two 10:1 probes.
- For a scope with the input "EXT TRIG": a third 10:1 probe, or a BNC cable with two clips at the end. Without this input Test A4 works too, but it takes twice as long.
- Holders for two probes, or a second person for the second probe.
- Generator for sine and square wave, only for Test G.
- Multimeter with capacitance and a 10 Mohm range.
- A small vise with plastic jaws, at most 40 mm wide.

> [!WARNING]
> No oscilloscope with these functions means no Test A4. Without Test A4 you may not solder the expensive chip `U1`.

## The pages, in their order

| No. | Page | Where | Time | What |
| --- | --- | --- | --- | --- |
| 1 | [Order the boards](01-boards.md) | | | Settings of the order form, answers for the factory |
| 2 | [Order the parts](02-parts.md) | | | Lists with part numbers |
| 3 | [Prepare: tools, safety, module and program](03-prepare.md) | soldering table | 4 h 20 min | Nothing is soldered here. |
| 4 | [Check the parts and choose the boards](04-check-parts.md) | soldering table | 3 h 20 min | A wrong bag found now is easy to change. |
| 5 | [Practice](05-practice.md) | soldering table | 4 h 40 min | Do not skip it. `U1` has 64 legs, and `Y1` has its pads under the body. |
| 6 | [Carrier and cables](06-carrier.md) | soldering table and measuring table | 10 h 19 min | The last step needs a supply with a current limit. You may do it on the day of Test A. |
| 7 | [Tools for the tests](07-test-tools.md) | soldering table | 3 h 10 min | Interrupter, leads and loads for Test A. |
| 8a | [Base: stages 0 and 1](08a-base-power-section.md) | soldering table | 5 h 42 min | Supply parts and probe hooks of the base, before Test A. |
| 8b | [Expansion: stages 0 and 1](08b-expansion-power-section.md) | soldering table | 5 h 5 min | Supply parts and probe hooks of the expansion, before Test A. |
| 9a | [Test A: table, supplies, pulse source and scope check](09a-test-a-setup.md) | soldering table and measuring table | 2 h 20 min | Set up the table and prove the supplies, pulse source, scope and interrupter before powering a board. |
| 9b | [Base: Test A](09b-test-a-base.md) | measuring table | 9 h 15 min | Supply rails, soft start, interrupted supply (gate F-01) and reverse-voltage checks for the base. |
| 9c | [Expansion: Test A, hooks off and reflash](09c-test-a-expansion.md) | soldering table and measuring table | 10 h 25 min | Test A of the expansion, then removing the probe hooks from both boards and putting the EEG program back on the module. |
| 10a | [Base: stage 2 (underside)](10a-base-stage-2.md) | soldering table | 3 h 57 min | Only after Test A of the base. All parts on the underside. |
| 10b | [Base: stage 3 (top)](10b-base-stage-3.md) | soldering table | 9 h 8 min | Only after stage 2 of the base. Oscillator, logic, filters and reference on the top side. |
| 11 | [Test B of the base](11-test-b.md) | soldering table and measuring table | 1 h 50 min | Clock and watchers, before `U1`. |
| 12 | [Base: U1 and stages 5 and 6](12-base-u1.md) | soldering table | 7 h 40 min | Do `U1` in the morning. |
| 13 | [Test C and Test G of the base](13-test-c.md) | soldering table and measuring table | 9 h 5 min | Base, carrier and program together for the first time. |
| 14 | [Expansion: stages 2 and 3](14-expansion-stages-2-3.md) | soldering table | 8 h 42 min | Only after Test A of the expansion. Its `U1` waits until the base has passed Test C. You may do this page before or after the pages of the base. |
| 15 | [Expansion: U1 and stages 5 and 6](15-expansion-u1.md) | soldering table | 7 h 55 min | Only after Test A of the expansion and Test C of the base. |
| 16 | [Test D of the expansion](16-test-d.md) | soldering table and measuring table | 1 h 25 min | The expansion alone. |
| 17 | [Stack: Tests E, F and G](17-stack.md) | soldering table and measuring table | 12 h | Twelve channels. |

**Always open while you work:** [When something is wrong](when-something-is-wrong.md), [Techniques with short films](techniques.md), [Programs for the module](program-the-module.md), [Words](words.md), [Record of all readings](record/README.md).

### Why this order

First the base gets its supply parts, then the expansion. Test A checks both. Then the base is finished and tested alone. The expansion gets its `U1` only when the base has passed Test C. So a fault is found on one board and not on two.

## Rules of these pages

1. Do the steps in their order. A red box at a step tells what must be finished before.
2. Every reading has limits. A reading outside of them means **stop**. The page tells what to look at.
3. Write every reading down, also the good ones: [record/readings.csv](record/readings.csv).
4. Copy a page into your own notes if you want to tick the boxes, or print it.

## Which file is for what

| I want to | File |
| --- | --- |
| Order the boards | [Boards](01-boards.md) and the [ZIP for the factory](../hardware-a0.8/fabrication/order/Neuronic-A0.8-RC3.1-brain-print-bare-board.zip) |
| Order the parts | [Parts](02-parts.md) and the tables in [parts](parts) |
| See the circuit | [Schematic and board for KiCad 10](../hardware-a0.8/kicad) |
| Print the cover for the USB port | [usb_guard.stl](../hardware-a0.8/harness/usb_guard.stl) |
| Read the reasons behind the build steps | [ASSEMBLY.md](../hardware-a0.8/ASSEMBLY.md) |
| Read the reasons behind the tests | [BENCH.md](../hardware-a0.8/BENCH.md) |
| Read about the carrier and the cables | [HARNESS.md](../hardware-a0.8/harness/HARNESS.md) |
| Program the module | [Programs for the module](program-the-module.md) |
| Use the PC program | [software](../software/README.md) |

The files in `hardware-a0.8` are the papers of the design. If a step here and a paper there do not agree, stop and open an issue.

## How to ask for help

Open a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues). Write into it:

- the name of the step, for example `base-A2-02`, and the board: base, expansion or stack
- the reading, its limits and what your meter shows
- the settings of the supply, and what you did just before
- a sharp photo of the place, from above
- for a program: the whole text of the window

Do not post the Wi-Fi password of your module. Never post a recording of a person.

It also helps to report what went **well**: which readings you got, and where a step was unclear.

## License

MIT, see [LICENSE](../LICENSE). Copyright kamenzh. Some symbols and outlines come from the KiCad libraries. Their terms are in [hardware-a0.8/licenses](../hardware-a0.8/licenses).

Next: [1. Order the boards](01-boards.md)
