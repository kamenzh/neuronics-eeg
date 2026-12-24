# Start here

For someone who has never opened this project. You need a PC with Windows. Nothing on this page needs a real board. [What works and what is open](STATUS.md)

## 1. Look at the board

1. Install [KiCad 10](https://www.kicad.org/download/windows/).
2. Get the files. The current board is on the branch `docs/build-yours`:

   ```powershell
   git clone -b docs/build-yours https://github.com/kamenzh/neuronics-eeg neuronics-build
   ```

3. In KiCad: **File, Open Existing Project**, then `neuronics-build\hardware-a0.8\kicad\neuronic_a08.kicad_pro`.
4. Open the schematic. It has eight sheets. Double-click a sheet to go into it.
5. Open the board. `Alt+3` shows it in 3D.

Do not save anything the first time. KiCad changes files when it saves them.

| Word | Meaning |
| --- | --- |
| Symbol | The drawing of a part in the schematic |
| Footprint | Its real pads on the board |
| Net | One electrical connection, with a name |
| ERC, DRC | KiCad's checks of the schematic and of the board. Without errors does not mean that the circuit works |
| Gerber, drill files | What the board factory gets |
| BOM | The list of the parts |

## 2. Try the programs

The PC program has a simulator, so you can record, watch and practise the bench tests without a board: [software](../software/README.md). The firmware can go onto a bare ESP32-S3-Zero, with nothing connected but USB: [firmware](../firmware/neuronic_s3/README.md).

## 3. Build one

The [build guide](https://github.com/kamenzh/neuronics-eeg/tree/docs/build-yours/build) goes from the order of the boards to the last test. No board has been built with it yet.

## 4. Change something

- **Schematic of A0.8:** it is made by a program. Change `design-a08.json` and `parts-a08.json`, then run the generator. [How](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/README.md#changing-the-design)
- **Board of A0.8:** change it in KiCad. The saved board is the only source of the copper. Never let a program write over it.
- **Firmware and PC program:** the tests run on your PC and again on GitHub for every pull request.
- One change at a time, with the reason and the page of the data sheet. Run the checks again. Read each warning instead of hiding it.

## Check it in KiCad

In the schematic: **Inspect, Electrical Rules Checker**. On the board: **Inspect, Design Rules Checker**, with "Test for parity between PCB and schematic". Press `B` first, it fills the copper areas. What the checks of this project found is in [VERIFICATION.md](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/VERIFICATION.md).

For the old A0.5 board use KiCad 9 and the [hardware workflow](../hardware/README.md). [This page as it was for A0.5](https://github.com/kamenzh/neuronics-eeg/blob/6bd3bac/docs/START_HERE.md)
