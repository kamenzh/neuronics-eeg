# A0.6 board review, 2026-12-07: mistakes found and what was done

**Why this review happened.** Kamen opened the A0.6 board (`4290737`) in KiCad and wrote
that it "looks like it has a lot of mistakes and like it is not going to work". This
record lists every problem found in the saved board and its documents, and what was done
about each. It also covers an independent electrical review of the same commit.

**Short answer.**
- The **wiring was right**. Full schematic-parity DRC was clean at `4290737`, and
  an independent reviewer traced all 128 ADS1299-6 pins, the buffers, the power and J11
  against the datasheets ([E2 review](reviews/a0.6-m7-4290737/review-E2-electrical.md),
  "Checked and found correct").
- The **layout looked wrong because parts of it were wrong in quality**. Six electrode
  inputs detoured through vias, three parts were placed mirrored, two vias sat inside
  solder pads, there were stray track pieces, and almost no part had a visible label.
  None of these broke a connection, but they added noise pickup on the most sensitive
  nets, made assembly harder, and made the board hard to read. All of them are fixed
  except three layout choices that are deliberate or cannot be improved (K-09 to K-11).
- The **bring-up procedure had a real error**. A healthy board would have failed its
  start-up supply check, because the check ran before the ADC reference was switched on
  (E2-01). That and ten smaller findings are fixed in the documents, and one is fixed in
  hardware (R32).

Evidence tags: **[repo]** measured from the saved CAD by a committed or listed tool,
**[calc]** calculation, **[pending]** needs a bench result.

## Board findings (K)

Found by inspecting the saved copper: plots, a scan for mirrored two-pin parts, via-in-pad and
same-net overlap scans, and comparisons with the A0.5 layout. Every copper change went
through `handroute_a06.py`'s guarded write, which edits a copy, refills zones, runs
full-parity DRC and writes only if nothing gets worse. The board was 0/0/0/0 after each
step. Copper commit: `9e5e2a6`.

| ID | What was wrong | Why it matters | What was done | Status |
| --- | --- | --- | --- | --- |
| K-01 | Six electrode input links (CONTACT_3, 8, 9, 11, 12 and REF) went from the jack down a via to B.Cu and back up, instead of straight across. CONTACT_9 made a 15 mm loop | These are the highest-impedance nets on the board, before the 100 kΩ series resistors. Extra length and vias add pickup and leakage paths, and the other seven channels did not have them, so the channels no longer matched | `jack_inputs_direct`: each of the 14 jack-to-resistor links is now one straight 3.06 mm F.Cu track, with no vias | **Fixed** [repo] |
| K-02 | R21 and R22 (bias output resistors) were placed mirrored, so the bias chain looped around both bodies | Confusing to assemble and inspect; longer BIAS copper | `bias_resistors_flip`: both rotated 180° in place; the chain now runs straight | **Fixed** [repo] |
| K-03 | F1 (battery fuse) was placed mirrored; the battery feed crossed under the fuse to its far pad | Same as K-02, on the battery input | `fuse_flip`: F1 rotated 180°; J12 reaches F1 pad 1 directly | **Fixed** [repo] |
| K-04 | A via sat inside R41 pad 2 (SPI_SCLK). This was the first accepted exception in reviews R-01 and R2-02 | Solder wicks down the via barrel, which risks a starved joint on a hand-soldered part | `k_r41_via_out`: the via moved 1.6 mm up, out of the pad; after re-review R3-03, `r41_via_up` moved it 0.08 mm further to (114.956, 86.305) | **Fixed.** Bench step 0.5 (fill the via first) is no longer needed |
| K-05 | R141 was placed mirrored, so BUF_ADS_CS2_N wrapped around it, and the ADS_CS2_N via sat inside pad 2. This was the second accepted exception | Same as K-04, plus a 6.9 mm buffer net and six vias on CS2 | `r141_flip`: R141 rotated 180°; BUF_ADS_CS2_N is now 3.4 mm; ADS_CS2_N re-routed with 4 vias, none in a pad | **Fixed** [repo] |
| K-06 | 23 track pieces lay wholly inside another track of the same net, or had zero length. One B.Cu overshoot stub sat on the BUF_SPI_SCLK route (review R2-03) | No electrical effect, but such pieces show as clutter in KiCad, hide real edits, and can leave dangling stubs when edited later | `k_buf_sclk_stub`, then `tidy-overlaps`. The scan finds 15 collinear overlaps at `4290737` and none now | **Fixed** [repo] |
| K-07 | The six test points carried only "TP1"–"TP6", and the SW1 power jumper only "SW1" | On the bench you must know which pin is GND, the clock or a rail before probing | `silk-labels`: GND, ADS_CLK, DRDY1, DRDY2, AVDD 5V, DVDD 3V3 beside the test points and "PWR JUMPER" beside SW1, 1.0 mm text | **Fixed** [repo] |
| K-08 | 154 of 193 footprints had their reference only on F.Fab, which is not printed. On the bare board no resistor, capacitor or clamp was labelled | Hand assembly and debugging relied entirely on the drawing | `silk-refs --redo` (after re-review R3-01): a reference on F.Silkscreen for each part where one fits clear of pads, vias, other courtyards and other silkscreen **and** is clearly closer to its own part (distance to own pads at most 0.6 × the distance to any other part): **108** placed | **Fixed where it fits.** 46 references stay only on the assembly drawing, because no unambiguous clear space exists beside the part: C2–C5, C8, C11–C13, C24, C26, C28–C31, C33–C36, C38, C39, C41, C44, C126, C128–C134, C136, C138, C139, C141, R30–R32, R34, R36, R41, R42, R44, R45, R54, R130, R136 |
| K-09 | R41–R46 (the 33 Ω series resistors between U4/U5 and the ADCs) look "backwards": several traces leave a resistor on the side away from where they go | Only appearance and a few mm of length on slow logic nets | Not changed. The resistor column is about 1 mm from U4/U5's 0.65 mm-pitch pins, so a straight three-trace fan-in on one layer is geometrically impossible. The routes are electrically correct | **Accepted** |
| K-10 | The ADC GPIO pull-downs R37–R40 and R137–R140 sit 20–25 mm from the ADCs | These are static pulled-down inputs, so length does not matter | Not changed | **Accepted (cosmetic)** |
| K-11 | The GND planes start at x = 69 mm, so the jack area has no plane under it | Looks like a missing plane. It is deliberate: the A0.5 rule keeps ground pours behind the raw electrode terminals (`hardware/routing/README.md`) | Not changed | **Intentional** |

A0.5 copper, the J11 contract and In1.Cu (no tracks) are unchanged
(`check_a05_preserved.py`, routing check 2) [repo].

## Electrical review findings (E2)

GPT-6.2 Sol (Codex) reviewed `4290737` read-only. The review is preserved verbatim in
[reviews/a0.6-m7-4290737](reviews/a0.6-m7-4290737/review-E2-electrical.md); its numbered
findings 1–11 are E2-01 to E2-11 here. It found no wiring error. Every finding was
accepted; none was rejected.

| ID | Severity | Finding (short) | Disposition | Where |
| --- | --- | --- | --- | --- |
| E2-01 | blocker | The start-up supply check (MVDD) ran before CONFIG3 switched the reference buffer on. CONFIG3 resets to `0x60`, reference off [DS §9.6.1.4], so a healthy board could fail | **Fixed.** Start-up order is now: CONFIG3 `0xE8` on both devices, 1 s reference wait, then temporary gain-1 MVDD conversions that are started, read with RDATA and stopped, then normal configuration. Bench §4.5 follows the same order | architecture §F steps 7–9, bench §4.5 |
| E2-02 | major | A sagging AVDD during a recording is not detected. Digital checks stay valid, and a 4.75 V limit has no margin for the monitor's error | **Mitigated; hardware fix for A0.7.** TI's 2 % is a *typical* figure [DS p.10], so the firmware applies a per-device correction measured in bench §4.5. With it, the refusal limit is 4.85 V; without it, refuse below 4.75 V and warn below 4.85 V. MVDD is re-read at the end of every recording and at every recovery, and a failing reading invalidates the recording. New bench §11.3 slow-sag test. A0.7: a supervisor on AVDD/DVDD into a spare ADC GPIO, so each frame carries a power-good bit | architecture §D5, bench §11.3 |
| E2-03 | major (suspected) | At shutdown, a regulator output or VREFP could exceed its supply by more than 0.3 V | **Open, measured on the bench.** §11.2 now captures VBAT, AVDD, VREFP and VREFP_U6 when SW1 opens, when the supply collapses and on a fast restart, with pass limits. A crossing goes to review, and A0.7 would add a discharge path sized from the capture | architecture §D5, bench §11.2 |
| E2-04 | major | The bias test used a fixture that leaves BIAS open, so the closed loop was never exercised | **Fixed.** New passive loop fixture in bench §10: all 14 jacks through 10 kΩ to a floating node with 50 Hz coupling. Sweeps cable capacitance (100, 470 pF), contact imbalance (50 kΩ) and R58 fitted/removed, with both ADCs streaming | bench §10 |
| E2-05 | major | Bench §5.7 put a fixture on the jacks while USB was still allowed (§3–§5) | **Fixed.** Moved to §6.6, after USB removal, with the 2.5 V common node, isolated or battery instruments and earthing records stated in the step | bench §6.6 |
| E2-06 | major | The clock test allowed 0.5 V beyond the rails; TI's absolute maximum is 0.3 V | **Fixed.** §3.5 fails beyond −0.3 V / DVDD + 0.3 V, asks for one threshold crossing per edge, and specifies probe and bandwidth. Excursions between the operating range and the absolute maximum go to review (R70, TP2 stub) | bench §3.5 |
| E2-07 | major (suspected) | A negative voltage on J17 pin 1 forward-biases D15 and pulls DVDD below ground. With the board on, about 13 mA flows and R73 dissipates 0.17 W, above its 0.125 W rating [calc] | **Bench rule now; hardware fix for A0.7.** J17 takes only the passive sensor, or a generator limited to 0–3.3 V through ≥ 10 kΩ. New bench §8.6 drives pin 1 in both polarities and pin 2 negative through 47 kΩ, board off and on (§8.5 already covers pin 2 positive). A0.7: two-wire sensor input with an on-board pull-up, or a rated clamp | architecture §E, bench §8.6 |
| E2-08 | minor | Y1's OE has an internal pull-up (87 kΩ typical, no minimum stated). Against R32 10 kΩ, PWDN rested at about 0.34 V, above the bench's 0.3 V limit | **Fixed in hardware.** R32 is now 3.3 kΩ (Yageo `RC0805FR-073K3L`), giving about 0.12 V [calc]. The high level, with 1 mA into R32, is about 3.1 V against VIH 2.64 V [calc, DS TXU0304 §7.5]. Changed in the schematic, board field, catalog, design JSON, BOM, interface contract, netlist check and fabrication package. Bench §2.5 and §3.1 measure both levels. The 0.12 V uses SiTime's *typical* pull-up; see R3-02 for what is not guaranteed | `9e5e2a6`, architecture §B2–§B3 |
| E2-09 | minor | The marker criteria could misclassify a working sensor: > 2.5 V at `MARK_IN` needs > 53 µA, and U8's ±5 µA leakage shifts the input by up to 0.24 V | **Fixed.** §8.1 now qualifies the sensor by its margin at U8 pin 2 (≥ 2.4 V white, ≤ 0.7 V black) and U8 pin 4, across lighting conditions. §8.3 separates a one-sample split at an edge from disagreement while the marker is stable | bench §8.1, §8.3 |
| E2-10 | minor | Bench §5.3 could not establish the native frame length | **Fixed.** §5.3 is now architecture §A3's multiple-readback test: distinctive data, 54 bytes per window, whole-period comparison on both ADCs, then restore | bench §5.3 |
| E2-11 | minor | SW1 is a bare 2-pin header; no shunt or switch was listed, so the battery path stayed open | **Fixed.** A 2.54 mm jumper shunt or wired switch is added to "Before I order" item 5. New bench steps 0.6 and 1.12 (open/closed check) | handoff, bench §0, §1 |

The reviewer also confirmed as correct: all 128 ADS1299-6 pins against TI's pin tables,
the cascaded SPI topology with 1 kΩ DOUT resistors, TXU0304 directions and unpowered
isolation, battery polarity, the fuse, diode and LDO pinout, capacitor ratings, the bleed
currents, the DNP parts, and J11 pins 1, 2, 11 and 12 against Waveshare's V1.0 schematic.

## Checks after the fixes

First run on the working tree that became `9e5e2a6`, then re-run after the R3 fixes on
the tree committed after it, with KiCad 10.0.7. The table shows the R3 re-run [repo]:

| Check | Result |
| --- | --- |
| ERC (`kicad-cli sch erc --severity-all`) on a copy | 0 violations |
| Full schematic-parity DRC with zone refill, on a copy, and the guarded write after every step | 0 errors, 0 warnings, 0 unconnected, 0 parity |
| `check_a06_netlist.py` | 504 checks, 0 failures |
| `check_bom_a06.py` | 189 references, 1138 checks, 0 failures; 181 fitted positions, 35 distinct fitted MPNs (R32's 3.3k added one) |
| `check_routing_a06.py` | 10/10; 1218 tracks, 251 vias; via-in-pad exceptions: none |
| `check_jlc_a06.py` | all recorded JLCPCB limits met; smallest silkscreen text 1.0 mm / 0.15 mm |
| Silkscreen association (scratch `silkassoc.py`, read-only) | 108 references on F.Silkscreen; worst own-to-other distance ratio 0.59 (C135), limit 0.6 |
| `check_a05_preserved.py` | 134 A0.5 files identical to `2cc0529`; no change outside `hardware-a0.6/` and `docs/` |
| `export_fab_a06.py` | both ZIPs and the manifest regenerated; `Shop-notes.txt` now asks the fabricator to confirm the via margins (R3-03); all 8 source and 18 contained-file hashes match the manifest |
| `verify_cam.py` (Gerbonara 1.6.3) on the extracted bare-board ZIP | 9 layers plotted, 90 × 142 mm outline, 286 plated round holes, 251 vias, 28 slots, 4 NPTH, no In1 tracks |
| `check_cam_via_mask_a06.py` | 251 drills, none inside a mask opening |
| Drill and ring scan (scratch `viamargin.py`, read-only) | No drill inside an opening. 14 vias have part of the ring inside a mask opening, with the drill outside: the 13 accepted in review R2 (drill edge 0.018–0.140 mm from the opening) and the R41 via (0.145 mm, ring overlap about 0.005 mm). The R141 via is at 0.150 mm with its ring tangent |

## Copper re-review findings (R3)

GPT-6.1 Terra (Codex) re-reviewed the fixes at `9e5e2a6` read-only, from disposable exports.
The review is preserved verbatim in
[reviews/a0.6-r3-9e5e2a6](reviews/a0.6-r3-9e5e2a6/review-R3-copper-recheck.md). Its verdict
was "release with fixes". It confirmed DRC 0/0/0/0, the unchanged pad-to-net maps of all 193
footprints, the 14 direct jack links, the tidy, R32's consistency across every file, and the
fabrication package hashes. All three findings were accepted.

| ID | Severity | Finding (short) | Disposition |
| --- | --- | --- | --- |
| R3-01 | medium | Several new reference labels sat midway between two parts (C1 2.02 mm from C1 and 1.98 mm from C2; C137 nearer R76 than C137), so they could be read as the wrong part | **Fixed.** `silk-refs --redo` removed all 119 labels and placed them again with an association rule: a label is kept only where its distance to its own pads is at most 0.6 × its distance to any other part, and it may sit inside its own courtyard. 108 placed; the worst ratio is 0.59 (C135). 46 references with no unambiguous spot moved to the drawing-only list in K-08 [repo] |
| R3-02 | medium | The catalog said 3.3 kΩ *holds* both ADCs in power-down and Y1 off. SiTime gives the OE pull-up as 87 kΩ typical with no minimum; with R32 1 % high and both PWDN inputs at 10 µA, a guaranteed low below 0.66 V needs a pull-up of at least about 14.8 kΩ | **Wording fixed; bounded circuit for A0.7.** The catalog, architecture §B2–§B3 and bench §2.5 now say the 0.12 V is typical and not guaranteed. Bench §2.5 measures PWDN on every board. An integrated 87 kΩ resistor below 15 kΩ is unlikely [assumed] but unproven. A0.7: give PWDN a default that does not depend on Y1 (OE on its own pulled-down line, or tied to DVDD). No part changed |
| R3-03 | medium | The SPI_SCLK via moved out of R41.2 (K-04) kept only 0.069 mm between its drill edge and R41.2's mask opening (`pad_to_mask_clearance` is 0); R141's was 0.150 mm | **Fixed as far as the gap allows; fabricator to confirm.** `r41_via_up` moved the via up to 0.205 mm from R42.2 (another net). The drill edge is now 0.145 mm from the R41.2 opening [repo]. A wider gap would push R42 into the ADS_CS1_N and BUF_SPI_MOSI runs. The 13 older ring-to-opening contacts the reviewer listed (11 GND decoupling vias at 0.018–0.080 mm, C135.1 at 0.140 mm, U5.11 at 0.063 mm) are same-net and were accepted in review R2. No drill reaches an opening (`check_cam_via_mask_a06.py`). These nominal margins do not include the fabricator's registration and drill tolerance, so the order notes ask JLCPCB to confirm them ("Before I order") |

## Still not verified

- Nothing has been built or powered. Every bench step is **[pending]**.
- No A0.6 firmware exists yet. The start-up order in architecture §F is documentation only.
- Physical fit (plug pitch, J11 holes, the P4 header table) and the supplier CAM review are
  still "Before I order" items.
- Safety: no galvanic isolation, and the carrier and the whole-system fault and leakage
  review are pending. **Keep electrodes off people.**
