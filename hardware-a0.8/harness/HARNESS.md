# Controller harness for A0.8 RC3.1

**No board of this design has been built and tested yet. Nothing here is built or measured. Electrodes stay off people and animals.**

This is how the ESP32-S3-Zero connects to the EEG base board. The module sits in two socket strips on a small carrier board. One ready-made 14-way ribbon goes from the carrier to `J11`. One single wire goes from the pin at `TP10` to `JH2` and carries `RUN_OK`. USB works only while the module is out of the carrier: a printed plastic guard around the sockets keeps a module with a USB plug out.

![Wiring](wiring_diagram.png)

| File | Use |
| --- | --- |
| [wiring_table.csv](wiring_table.csv) | Every connection from the board pin to the module pad |
| [carrier_parts.csv](carrier_parts.csv) | Every carrier part with its holes |
| [carrier_solder_list.csv](carrier_solder_list.csv) | The 38 links to solder, in order, with a box to tick |
| [continuity_test.csv](continuity_test.csv) | The 131 checks without power, with room for your readings |
| [usb_guard.stl](usb_guard.stl) | The USB guard for a 3D printer, sizes in millimetres |
| [Extras list](../bom/extras-a08.csv) | Carrier, cables and leads. They are not in the board BOM |

`tools/check_consistency_a08.py` compares the four tables with the schematic, the board interface file and each other. `tools/check_carrier_a08.py` checks the hole map and tries a module with a USB plug in the guard at every angle up to 32 degrees.

## 1. Check your own module first

Do this before you buy or solder carrier parts. The size and pin data come from Waveshare's drawings, not from your module.

| Check | Expected | If it differs |
| --- | --- | --- |
| Name and chip marking | ESP32-S3-Zero, chip ESP32-S3FH4R2 or N8R8. Not C3-Zero or C6-Zero | Stop. The pin map does not fit |
| Pads on the 5V side, from the USB end | 5V, GND, 3V3, 1, 2, 3, 4, 5, 6 | Stop |
| Pads on the TX side, from the USB end | TX, RX, 13, 12, 11, 10, 9, 8, 7 | Stop |
| Pins | Two rows of 9, 15.24 mm apart, 5.8 to 8.6 mm long below the plastic | Solder two 1x9 strips (Samtec TSW-109-07-G-S) |
| USB shell to GND | Below 1 ohm | Stop |
| 5V and 3V3 to GND | Not shorted | Stop |

Count the pads from the USB end. The printed labels sit half a step off, so do not trust their position alone.

GPIO14, 15 and 16 are bare pads beside the antenna, not header pins. RC2 used 14 and 15. RC3 uses GPIO1 and GPIO2 instead.

## 2. Build the carrier

![Hole map](carrier_hole_map.png)

Holes are written as column/row, counted on the part side with the module on the right.

1. **Dry fit first.** Mark column 1 and row 1 on both sides of the BusBoard PAD1. Push `JH1` and both socket strips into their holes without solder. Every pin must go in by hand and the plastic must lie flat. The holes are 0.94 mm and the pins about 0.9 mm across the corners, so there is almost no play. If a pin jams, do not force it and do not drill: the copper ring would come off. Take the spare board, or stop and ask for another board type. Take the parts out again.
2. Drill holes 24/7 and 4/3 to 3.2 mm.
3. Fit the low parts: `RH1` to `RH12`, `DH1`, `DH2`, `CH2`, `CH3`. Then `FH1`, `CH4` and `CH1`. Measure every resistor first. The bands point to 14/3 (`DH1`) and 21/5 (`DH2`). The plus leads go to 16/3 (`CH4`) and 21/7 (`CH1`). `CH2` lies under the module and may be 7 mm high at most.
4. Fit the regulator `UH1` upright: IN at 19/3, GND at 20/3, OUT at 21/3. The print faces `DH2`, the metal tab faces the board edge. The tab can get hot. Keep wires clear and let it cool before handling.
5. Fit `JH1` with the notch to the left and pin 1 at 10/11. Fit `JH2` at 11/7. Leave pin 2 of `JH1` without a wire.
6. Cut the GPIO3 pin off the module. It is the sixth pin on the 5V side, counted from the USB end. Count twice.
7. Push both socket strips onto the module pins, put them into the carrier and solder one pin at each end. Pull the module out and solder the rest.
8. Shorten the cut pin to about 6 mm, push it into socket hole L6 and fix it with a small drop of glue. It must be flush with the top of the socket. It stops a module that is turned round.
9. Solder the eleven bare links first, then the insulated wires one by one from the solder list. Run each wire between the pads, never over another joint. On the part side nothing may stick out of the holes under the guard walls.
10. Solder the host lead: red at 6/3, black at 6/4. Hold it with a cable tie through 4/3.
11. Fit the four 10 mm feet. Fit the USB guard with one screw M3 x 10 and a nut at 24/7. The second screw goes through the guard into the foot at 30/18. The closed front wall points to row 1. It has a small pocket on the inside for the USB port of the module.

**The USB guard.** Print [usb_guard.stl](usb_guard.stl) flat side down, without supports, in PLA or PETG, with 0.2 mm layers and at least 4 wall lines. It is 36 mm high and about 6 cm³. A school or library printer is enough. After printing, the loose module must drop in and out by its own weight with about 0.6 mm of play on each side. File the inside if it sticks. Do not make a guard by hand: a gap of 2 mm more can let a USB plug in. **Do not use the carrier without the guard.** The brass post of RC3 is not enough: a tilted module could pass it.

`CH3` and both ground wires matter more than they look. The ribbon has only one ground wire, so part of the signal current returns through the 3.3 V wire beside it, and `CH3` closes that path at the header. Keep the ground wires as short as listed.

## 3. Cables

| Cable | Part | Rule |
| --- | --- | --- |
| Ribbon | Assmann H3CCH-1406G, 152 mm | Never longer than 175 mm. Red stripe at pin 1 on both ends |
| RUN_OK wire | One female to female jumper, 200 mm | Label it `RUN_OK` at both ends. Tie it loosely to the ribbon, 25 mm from each end |
| EEG lead | XHP-2 plug, two pre-crimped wires, 4 mm plugs | Red sleeve on plus at both ends. Label `EEG 8.5 V` at both ends |
| Host lead | Two wires, soldered to the carrier, 4 mm plugs | Red sleeve on plus at both ends. Label `HOST 8.5 V` at the supply end |

**Close one hole of the ribbon.** `J11` has no pin 2. When part A of the checks has passed, push a piece of wooden toothpick into hole 2 of one plug and cut it flush. Label this plug `EEG`. From now on it fits only `J11`, and only the right way round. The other plug goes to `JH1`.

Plug the ribbon in first, then the RUN_OK wire. With the ribbon in place `JH2` is the only free pin on the carrier. On the EEG board, `SW1` is the wrong place for this wire: it carries the 8 to 9 V supply and could destroy GPIO1. Keep the shunt on `SW1`.

## 4. Two supplies

| | EEG supply | Host supply |
| --- | --- | --- |
| Goes to | `J12` on the base | Host lead of the carrier |
| Voltage | 8.0 to 9.0 V, normally 8.5 V | 8.5 V, the regulator on the carrier makes 5 V |
| Current limit | 100 mA for one board, 200 mA for the stack | 500 mA |

- Both outputs must float. Do not join the two minus terminals and do not connect either one to earth. The ribbon is the only ground link between the carrier and the EEG board. If you join the minus terminals, about a quarter of the Wi-Fi current returns through the EEG ground plane.
- Check this in the supply manual and with a meter. More than 1 Mohm between the two minus terminals, and from each to mains earth, is needed but does not prove isolation. The manual must say that the outputs are isolated.
- The controller never shares the EEG supply.

**If leads were swapped, stop.** Disable EEG first and HOST second. Even at equal voltage the current limits differ. The EEG board could receive up to the HOST limit. Verify the labels, polarity, settings and condition of both circuits with the outputs off before reconnecting. Never test a reversal deliberately.

**8.5 V belongs only at the HOST lead of the carrier.** The [solder list](carrier_solder_list.csv) routes that input through `FH1` and `DH1` to `UH1`. Its output feeds socket L1. The [ST L7805C data sheet, table 10](https://www.st.com/resource/en/datasheet/l78.pdf#page=13) specifies the regulated output under stated input and load conditions. A 5 V setting at the carrier input gives insufficient headroom. The [Waveshare module documentation](https://docs.waveshare.com/ESP32-S3-Zero) specifies the module pad separately. Never apply 8.5 V directly to the module. A component's absolute maximum rating or thermal shutdown does not establish that the assembly will survive an incorrect setting. Stop after any supply error and investigate with power removed.

Do the following check after building the carrier, and after every repair on it. **First parts A and B of section 5 must have passed.** Ribbon and RUN_OK wire are unplugged.

1. With both outputs off and the carrier disconnected, remove the module. Select the HOST output. Follow the supply manual to set and verify the 500 mA current limit and 8.5 V setpoint. Stop if the method or reading is unclear. Never improvise a short across the terminals.
2. With the output off, attach a 330 ohm, 0.5 W resistor across the supply output. Enable only that output. Verify 8.5 V and the polarity with a meter. The resistor draws about 26 mA and cannot verify the limit. Disable the output and check below 0.1 V before removing the resistor.
3. Put that resistor in L1 and L2. Connect the HOST lead with the output off. Enable HOST. Measure L1 against L2. It must read 4.75 to 5.25 V. If it does not, switch off immediately and keep the module out.
4. Switch off and wait until L1 reads below 0.1 V. Take the resistor out and unplug the HOST lead. Then go on with part C of section 5.

## 5. Checks without power

Unplug both supplies and all USB cables. Go through [continuity_test.csv](continuity_test.csv) and write every reading down. It takes about 40 minutes.

| Part | State | What it proves |
| --- | --- | --- |
| A | Cables alone | Pin n reaches pin n, neighbours are open |
| B | Carrier alone | Every signal reads 460 to 480 ohm, diodes and regulator are the right way round, `CH1`, `CH3` and `CH4` are really there |
| C | Carrier, cables and EEG base | Every signal arrives at the right chip pin |
| D | Module docked | The same from the module pads |
| E | Unplugged USB cable | The USB guard of section 6 |

In parts C and D all points of the EEG board are on its top side, except pad 2 of `R142`. That is the lower pad on the underside. A reading of about 570 ohm at `R47`, `R48` or `R142` means that you are on pad 1.

Do not skip the `HOST_3V3` line in part C. If this wire is open, two pull-up resistors still feed about 2.9 V at idle and hide the fault.

Any failed check blocks power. Repair it and repeat that whole part.

## 6. USB rule (V-09 / USB-01, still open)

Program the module only while it is completely out of the carrier.

![USB guard](usb_guard.png)

1. Switch the EEG supply off, then the host supply. Wait until `5V0` and `3V3` on the EEG board read below 0.1 V.
2. Pull the module straight up with thumb and finger in the two notches. This opens the 5 V, ground, 3.3 V and all 12 signals at once, including `RUN_OK`.
3. Take the module to the computer. Unplug USB before you bring it back.

**Why the guard works.** It is a shaft around the module, 36 mm high.

- Module docked: 0.6 mm are free in front of the port. A USB-C plug needs more than 6 mm.
- Plug in the port: the plug rests on the front wall. The walls allow so little tilt that all 18 pins stay at least 2 mm above the sockets, also the one at L4 that carries `RUN_OK`. This is calculated for pins of 5.6 to 9 mm, a plug as thin as its metal shell, every position and every tilt up to 32 degrees. A pin that leans more than that goes less than 0.5 mm into a socket hole, and the contact lies deeper.
- Module leaned on the guard from outside: at most one corner pin can touch one contact through a finger notch. One pin alone closes no circuit, but do not try it with power on.
- Module turned round: the guard and the key at L6 keep it from going home, but tilted pins can enter up to 3 mm. So **dock only with both supplies off.**

The sizes of the module, the pins and the plug come from drawings. Part E of the checks must prove all this on your parts. A strip of thin paper over both sockets shows if a pin came down. Do not use magnetic USB tips: they stay in the port. Do not connect a serial adapter to RX or TX while the module is docked. If the guard is broken or missing, do not dock the module.

## 7. Switching on and off

Only after all checks passed and the tests in [BENCH.md](../BENCH.md) allow it.

On: module docked, ribbon and RUN_OK wire in, EEG lead in `J12`. Host supply on first, EEG supply second. The EEG board needs about 0.15 s.

Off: stop conversions, set `IF_EN` low. EEG supply off, then host supply off. Wait until `5V0` and `3V3` read below 0.1 V before you touch the ribbon, the sockets or the stack.

`TP10` stays low until firmware raises `IF_EN`, also on a healthy board. Without firmware use `TP8` (print `PG`) and `TP9` (print `MOD`).

## 8. What happens when one side is off (calculated)

| State | Result |
| --- | --- |
| Host off, EEG on | Buffers off. Reset, start, clock and data are held low, both chip selects high |
| Host on, EEG off | `RUN_OK` reads low: board not ready |
| Host starts or resets | `R49` holds `IF_EN` at 61 mV or less. Buffers stay off |
| Ribbon unplugged | Buffers stay off |
| RUN_OK wire missing | The host reads "not ready". Nothing is damaged |
| Two outputs against each other | The 470 ohm resistors keep the current at 7 mA or less |

## 9. Rules for later firmware

These rules belong to the hardware. The [firmware](../../firmware/neuronic_s3/README.md) has never run on real hardware.

- Set CS1 and CS2 high and all other outputs low before `IF_EN` goes high. `IF_EN` goes last.
- Use the weakest pin drive. Do not switch all eight outputs in the same instruction.
- Switch on the internal pull-downs at GPIO1, 2, 6 and 8 and the glitch filter at GPIO1, 2 and 8. Never switch on a pull-up at GPIO12.
- When `RUN_OK` falls, stop, set `IF_EN` low and close the recording. Never continue the same recording.
- Do not use GPIO0, 3, 45 and 46 (start-up straps), 14 to 16 (no pins), 19 and 20 (USB), 21 (LED), 43 and 44 (serial).

## 10. Why 470 ohm in every line

The values come from a coupled-line model of the ribbon. They are not measurements, and the model treats the ground return as resistive.

| Worst case at a chip input | Bare wires | With 470 ohm and `R47`, `R48` = 100 ohm | Limit |
| --- | ---: | ---: | ---: |
| Clock, data and CS1 switch, seen at a board buffer | 1.69 V | 0.24 V | 1.48 V |
| MISO and both DRDY switch, seen at a board buffer | 1.85 V | 1.17 V | 1.48 V |
| Host outputs switch, seen at a host input | 2.18 V with three outputs | 0.71 V with all eight | 0.825 V |

The reserve is 14 % at 152 mm, 7 % at 175 mm and 1 % at 200 mm. That is why the ribbon has a length limit.
