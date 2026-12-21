# Neuronic A0.8 RC2 (Phase 3A)

> **[Phase 3A local engineering branch](../docs/reviews/a0.8-rc2/README.md) · ORDER HOLD / NO-GO.** Phase 2D CAD remains frozen. Use the Phase 3A action register and controlled order specification for unresolved work.

**Current candidate is A0.8 RC2 (Phase 3A)** — **ORDER HOLD / NO-GO.** Post-integration PCB SHA-256: raw `1365bfedbf29f49879dfc4fe4e62c9782c2524782c26dff8b3740b6e6f6dd529` / LF `9bac4b159f53cce45a0d02ac6ee876372addf55324aee4b43d0aa5bda89eeb3f` *(pre-`R148` RC2 baseline raw SHA-256: `9f188a80ca3ed951d7890868f440ca7f3d7e81b0467782d72ca73ade1374d17c`)*. Do **not** build the superseded RC1 board (`1c4f9fe6…`), the first A0.8 board (`7114dcc5…`, U18 pin error), or A0.7 (`9248e4f`, same U18 pin error).

> **Hold status:** **`V-07`** (Sinelink `81000000040` / `850002-05` jack and `H88222-1.5` lead compatibility) is **`CLOSED — OWNER-CONFIRMED COMPATIBILITY`** (no independent physical measurements claimed). Retain incoming inspection, straightedge jack mounting, soldering, tab isolation, and assembled-board fit checks. **All other holds remain in force:** `V-08`, `V-09/USB-01`, `V-10`, `P-03/P-05/P-09`, production-file CAM approval, renewed release provenance, battery hold, no human/animal use, and no purchasing, fabrication, or power authorization.

## System summary

One four-layer PCB artwork (`94.00 × 100.00 mm` centerline, `1.60 mm` nominal, `JLC04161H-7628`, ENIG, green mask, tented vias, `In1.Cu` continuous ground plane) serves the **Slot 1 upper base** (6 ch), **Slot 2 lower expansion** (6 ch), and optional **SOLO** standalone base (6 ch bring-up) — **12 simultaneous channels** stacked.

- Two `ADS1299-6PAG` (6 ch/board), independent local `TPS7A24` `5 V` (`AVDD`) and `3.3 V` (`DVDD`) regulators per board
- Waveshare **`ESP32-S3-Zero`** host target via keyed 14-pin `J11` (`1` GND, `2` unwired key, `11` host `3V3`, `12` `IF_EN`, `13` `CS2_N`, `14` `DRDY2_N`) + `TP10` (`GPIO14` `RUN_OK`)
- Common `2.048 MHz` external oscillator `Y1` (`SiT8008BIF11-33E-2.048000G`) on base, buffered by `U22`
- Separate `CS` and `DRDY` per board, `250 SPS/ch` initial, `1 MHz` initial SPI mode 1
- One shared buffered electrode `REF` (`J9`/`U11`/switched `U17`), one provisioned base-only `BIAS` path (`J10`, disabled at boot, `R58` DNP)
- Post-`R148` counts: `220` components (`210` BOM refs + `10` test points), `151` nets, `331` fitted parts (`201` SLOT1 + `130` SLOT2; `202` SOLO), **`67`** distinct fitted purchasing codes

## Navigation

- [Architecture & electrical bounds](../docs/A0_8_ARCHITECTURE.md)
- [KiCad schematic](kicad/neuronic_a08.kicad_sch) · [Routed PCB](kicad/neuronic_a08.kicad_pcb)
- [Population, `R148 = 120 Ω`, spares & buying delta](bom/BUYING_DELTA.md)
- [Controller mapping, assembly sequence, firmware-doc contract & bench plan](BENCH.md) · [Machine-readable interface](interface-a08.json)
- [Verification and open holds](VERIFICATION.md)

## Hand-assembly instructions (mandatory sequence)

1. **Population variants (verify against matching FIT/DNP CSV and `Assembly-per-slot.pdf`):**
   - **`SLOT1` (base, top board — `201` fitted):** fit `R80`, `R83`, `R114`. Leave `R81`, `R82`, `R84`, `R106`, `R107`, `R113` empty.
   - **`SLOT2` (expansion, bottom board — `130` fitted):** fit `R81`, `R82`, `R84`, `R106`, `R107`. Leave `R80`, `R83`, `R113`, `R114` empty.
   - **`SOLO` (standalone 6-ch bring-up — `202` fitted):** fit `R80`, `R83`, `R113`, `R114`. Disconnect power before changing `R113`; remove `R113` and re-audit all straps before stacking with `SLOT2`.
   - **Permanently DNP on ALL variants:** `R58`, `R72`, `R98`.
   - **Critical RC1/RC2 ICs to inspect before power:** `U18` (`TLV803EA30DBZR`, pin 1 GND, pin 2 RESET, pin 3 VDD), `U13` (`TLV9022DDFR`), `U21` (`SN74LVC1G97`), `U15` (`SN74AUP1G125`), `U19` (`REF3312AIDBZT`), base `U22` (`SN74LVC1G17`), base `U7` (`TXU0204PWR`), `U4/U5` (`TXU0304PWR`), `U10` (`TPS3808G01DBVR`), `ADS1299-6PAG`.
2. **`R148 = 120 Ω` & series damping bag separation:**
   - Fit **`R148 = 120 Ω` (`Yageo RC0603FR-07120RL`, 0603, 1%, 0.1 W, max h `0.55 mm`)** on **all variants** (`SLOT1`, `SLOT2`, `SOLO`).
   - Keep **`R146/R147/R149 = 82 Ω` (`RC0603FR-0782RL`, 0603)**, **`R144/R145 = 82 Ω` (`RC0805FR-0782RL`, 0805)**, `R150 = 73.2 Ω` (`RC0603FR-0773R2L`, 0603), `R151 = 47 Ω` (`RC0603FR-0747RL`, 0603), and `R41 = 100 Ω` (`RC0805FR-13100RL`, 0805).
   - **Keep the `0603 120R`, `0603 82R`, and `0805 82R` bags strictly separate** during kitting and placement. Measure `R148` before soldering or after population.
   - **Solder order:** solder `F.Cu` `0603` damping resistors (`R146–R151`) **before** `B.Cu` `U14`/`R145` and tall THT `J11`.
3. **`J11` keying and orientation:**
   - Keyed 14-pin (`612014235121`, base only). Pin `1` GND, pin `2` unwired key (remove mating post and block cavity), pin `11` host `3V3`, pin `12` `IF_EN`, pin `13` `CS2_N`, pin `14` `DRDY2_N`. `TP10` connects `GPIO14` `RUN_OK`.
   - Label both PCBs and the cable **A0.8**; never mix with A0.7 (`J18.15` changed from `CS3` to `DRDY2`).
   - **Two-way USB physical exclusion (`V-09/USB-01`):** all controller power, ground, and signals (including `TP10`) must disconnect before USB can mate, and an inserted USB plug must block docking.
4. **`ESQ` (`J18`/`J19`) soldering sequence (`V-08` HOLD):**
   - Complete the **`V-08` process coupon first** using spare `ESQ-106-13-G-D` / `ESQ-112-13-G-D` strips and a spare PCB gauge/coupon at real plating/thickness.
   - Solder **`J18`/`J19` LAST** using an alignment jig. Keep solder fillets flat (`≤ 0.3–0.5 mm`) with zero solder wicking into the mating zone.
   - **NEVER clip `ESQ` mating tails.** Mate and separate strictly **power-off**. Always stack **base (`SLOT1`) on top** of expansion (`SLOT2`).
5. **Jack (`81000000040`) alignment and mechanical acceptance (`V-07` closed — owner-confirmed compatibility):**
   - Perform incoming inspection on received `81000000040` / `850002-05` jacks and `H88222-1.5` leads.
   - Slot play permits ~`6°` of twist (`±1.9 mm` at the face): clamp a **straightedge / steel ruler flat across all 8 jack front faces** before tacking one floating tab per jack, re-check alignment, then finish soldering.
   - Verify **tab isolation** (no continuity from signal contact to retention tabs), seating, and assembled-board fit/adjacent plug clearance.
   - **Standoff wrench access (`V-10`):** tighten standoffs **before** soldering end jacks (`J10`/`J9`) or use a verified thin insulated open-end wrench — a centered `Ø8.5 mm` nut driver collides at `H1–J10` / `H4–J9`.
6. **`Y1` and `F1` assembly tooling:**
   - `Y1` (`SiT8008BIF11-33E-2.048000G`, `2520`, base only): confirm **pin 1 OE orientation (lower-left)** and qualify hot-air/reflow profile on a process coupon before committing the base board. Verify `±20 ppm` code `1` and packing suffix `G` at incoming inspection.
   - `F1` (`MF-MSMF020/33X-2`, `1812` PTC, base only): qualify soldering/reflow profile using a spare `F1` fuse coupon before populating the base board.
7. **Required coupons and spares (separate from CAD BOM):**
   - `+1` spare `ESQ-112-13-G-D`, `+1` spare `ESQ-106-13-G-D` + spare PCB gauge/coupon (`V-08`).
   - Spare `F1` (`MF-MSMF020/33X-2`) for process qualification.
   - Optional `100 Ω 0603` (`RC0603FR-07100RL`) bench fallback strip for `R148` A/B comparison (note: `0805` `100 Ω` is **not** footprint-compatible).
   - Trial Würth `971120354` (`8 mm` stud) standoff candidate vs `971120324` (`6 mm` stud) baseline (`V-10`).
8. **Safety and release holds:**
   - **No electrodes on people or animals.** Shared-ground buffers provide **no galvanic isolation**.
   - **Do NOT flash legacy A0.5/P4 firmware onto A0.8.** Firmware is postponed until after PCB/components are ordered (docs-only contract in `2B4/FIRMWARE_ADDENDUM.md` and `2C/PROTOTYPE_ROADMAP.md` §5).
   - **ORDER HOLD / NO-GO:** no purchasing, fabrication, assembly, powering, or battery connection authorized by these documents.

## Regeneration workflow

The schematic is generated from `design-a08.json` and `parts-a08.json`. From the repository root run `python hardware-a0.8/tools/generate_a08.py --overwrite` for schematic and library changes. The generator rejects all board-generation commands. **Never regenerate over the saved routed PCB.** Use the guarded layout workflow for deliberate routing changes. `hardware-a0.8/tools/bom_variants_a08.py --check` compares BOM and placement exports with current source files. Run destructive validators in a disposable copy for read-only reviews.
