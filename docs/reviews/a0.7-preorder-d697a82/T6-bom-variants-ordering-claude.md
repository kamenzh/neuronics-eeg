# A0.7 pre-order review — Track T6: variant BOMs, MPN/package/derating audit, assembly package and ordering traps

Reviewer: Claude (independent adversarial review sub-agent). Report date: 2026-12-09.

## 0. Header

| Item | Value |
| --- | --- |
| Track | T6. Variant BOMs (Slot 1/2/3), MPN/package/derating audit, assembly package, ordering traps |
| Verified SHA | `d697a82ece1c3616b0399901e335458a3846b3a7` (branch a0.7/stackable-ads1299-6). Checked with `git rev-parse HEAD` in SNAP. `git status --short` in SNAP is empty. |
| Snapshot | `C:/Users/MSI/AppData/Local/Temp/claude/f19598858ea53bf1/1f862c6d-5bc7-4374-8fc1-96d03dac3db8/scratchpad/a07-preorder-d697a82` |
| Scratch (all my outputs) | `…/scratchpad/preorder/T6/claude/` (abbreviated `T6c/` below). The pre-existing files in `…/preorder/T6/` (audit_*.py, extract/, venv/, sch_*.*) belong to another process. I did not use or trust them. |
| Fallback worktree | Not used. |
| Files written outside scratch | Only this report. |

**Observation, not a finding.** Before my first command, the SNAP `hardware-a0.7/kicad/` folder already held `~neuronic_a07.kicad_pro.lck` (11:20) and a newer `neuronic_a07.kicad_prl` (11:09). Another process left them. `git status` is clean, both files are untracked or ignored, and the manifest source hashes still verify. All my KiCad work ran on a copy in `T6c/kicad_copy/`.

### Tools and scripts run (all outputs to T6c)

| Tool / script | Purpose |
| --- | --- |
| `kicad-cli` 10.0.7 `sch export bom` / `sch export netlist` on `T6c/kicad_copy` | Schematic BOM (`T6c/sch_bom.csv`) and netlist (`T6c/sch_net.xml`) |
| KiCad 10.0.7 pcbnew Python, `T6c/dump_pcb.py` | Footprint, attribute, field, pad-net, position and silk dump to `T6c/pcb_fps.json` and `T6c/pads.txt` |
| `T6c/an1.py`, `an2.py`, `an3.py` | Cross-check of the slot BOMs against the placement files and the PCB (refs, FIT/DNP, X/Y/rot, side, value/MPN/footprint) |
| `T6c/scripts/cmp_sch.py` | Schematic BOM against the slot BOMs (value, MPN, footprint, Variant field, DNP) |
| `T6c/scripts/purch.py` | Purchasing BOM against the slot BOMs (per-MPN counts, 6/12/18-ch arithmetic) |
| `T6c/scripts/hashes.py` | Manifest SHA-256 (CRLF→LF convention) of sources, CAM, assembly files and archives; zip members against committed files |
| `T6c/scripts/pdf2txt.py`, `render.py`, `crop.py`, `asm_nf.py`, `asm_cross.py` | Assembly-top.pdf text and legend extraction, per-page red-cross count, renders of page 15 (slot 3) |
| `T6c/scripts/silk.py`, `silk2.py`, `zones.py` | Silk text and refdes layer census, pin-1 marks, GND-zone thermal settings |
| `pdftotext -layout` | onsemi BAV199L / BAT54L pinout pages |
| `curl` (scratch only) | Datasheets listed below. Würth, Nexperia, Mouser and DigiKey returned "Access Denied" or a bot block. |

I ran no script from `hardware-a0.7/tools/`. I read nothing under `docs/reviews/`. I used `validation/` reports and the architecture and routing prose only to learn the stated intent.

### Datasheets and pages fetched

| Part(s) | Doc ID / revision | URL | Result |
| --- | --- | --- | --- |
| U2, U3 TPS7A2450/2433DBVR | TI SBVS386E (Sep 2022); package addendum 9-Nov-2026 | https://www.ti.com/lit/ds/symlink/tps7a24.pdf | Both MPNs **ACTIVE**. DBV pinout 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT. COUT 1–100 µF nominal, effective ≤ 50 µF recommended. CIN 1 µF. |
| U9 TPS3702CX50DDCR | TI SBVS251A (Feb 2024) | https://www.ti.com/lit/ds/symlink/tps3702.pdf | ACTIVE, MSL2. DDC pinout 1 UV, 2 GND, 3 SENSE, 4 SET, 5 VDD, 6 OV. Land 6×(1.1×0.6), 2.7 mm span. |
| U10, U12 TPS3808G33/G01DBVR | TI SBVS050N (Aug 2026) | https://www.ti.com/lit/ds/symlink/tps3808.pdf | ACTIVE. 1 RESET, 2 GND, 3 MR (90 kΩ pull-up), 4 CT, 5 SENSE, 6 VDD. G01 threshold 0.405 V. |
| U4, U5, U7 TXU0304PWR | TI SCES935A | https://www.ti.com/lit/ds/symlink/txu0304.pdf | ACTIVE. TSSOP-14 pinout verified. |
| U11 OPA376AIDBVR | TI SBOS406G | https://www.ti.com/lit/ds/symlink/opa376.pdf | ACTIVE, MSL2. 1 OUT, 2 V−, 3 +IN, 4 −IN, 5 V+. Isc +30/−50 mA. |
| U8 SN74LVC1G17DBVR | TI SCES351Y | https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf | ACTIVE. 1 NC, 2 A, 3 GND, 4 Y, 5 VCC. |
| U1 ADS1299-6PAG | TI SBAS499C | https://www.ti.com/lit/ds/symlink/ads1299.pdf | ACTIVE, tray of 160, **MSL3 / 168 h**. ESD HBM ±1000 V, CDM ±500 V. VCAP1 100 µF, VCAP2 1 µF, VCAP3 1 µF ∥ 0.1 µF, VCAP4 1 µF, VREFP ≥ 10 µF. |
| C1…C93 KEMET MLCC (10 MPNs) and C24 T491B107M006AT | KEMET spec sheets, generated 12/09/2026 | https://search.kemet.com/component-documentation/download/specsheet/<MPN> | All 10 MPNs resolve to the stated value, tolerance, voltage, dielectric and case. Y-SIM DC-bias curves read. T491B: 6.3 V, ESR 2 Ω, H 1.9 ± 0.2 mm. |
| Yageo RT0805BRD07127KL / RT0805BRD07100KL / RT0805BRD0710KL, RC0805FR-07xxx, RC1206FR-07100RL, RC0805JR-070RL | Yageo spec sheets / PYu-RT_1-to-0.01_RoHS_L_12 | https://www.yageogroup.com/component-documentation/download/specsheet/<MPN> | RT: 0.1 %, 25 ppm, 0.125 W at 70 °C. RC0805: 0.125 W. RC1206: 0.25 W. |
| F1 MF-MSMF020/33X-2 | Bourns MF-MSMF rev BE 09/26 | https://www.bourns.com/docs/product-datasheets/mf-msmf.pdf | 33 V, Imax 40 A, Ihold 0.20 A, Itrip 0.40 A, R1max 5.0 Ω. No NRND mark. "Hand soldering is not recommended for these devices." `-2` = tape and reel. |
| J18, J19 ESQ-112/106-13-G-D | Samtec F-226 (Rev 16JUN26) | https://suddendocs.samtec.com/catalog_english/esq_th.pdf | Lead style −13: A = 7.36 mm, B = 11.05 mm. Tail 0.64 mm sq. Insertion 3.68–6.35 mm. "Lead-Free Solderable: No, Lead Wave only". "Some lengths, styles and options are non-standard, non-returnable." Insulator: glass-filled polyester. |
| Y1 SIT8008BI-33-33E-2.048000 | SiTime SiT8008 Rev 1.11 (2013, "mature" archive); lead copy SiT8008B rev 1.08 | https://www.sitime.com/sites/default/files/mature-datasheets/SiT8008-datasheet.pdf ; https://lcsc.com/datasheet/lcsc_datasheet_2311020744_SiTime-SIT8008BI-33-33E-2-048000_C17524916.pdf | Ordering code: package "3" = 5.0 × 3.2 mm, stability "3" = ±50 ppm, "33" = 3.3 V, "E" = OE, blank = bulk. Land 1.5 × 1.6 mm pads at 2.54 / 2.2 mm. |
| J12, J17 B2B-XH-A(LF)(SN) | JST eXH catalogue | https://www.jst-mfg.com/product/pdf/eng/eXH.pdf | Mating XHP-2 housing and SXH-001T-P0.6 (or -P0.6N) contacts. Hand tool for XH contacts. |
| J1–J6, J9, J10 8R003661901F | P1 Technologies 36619 drawing rev H | https://catalog.p1tec.com/dash50/36619_dash50.pdf | PBT body. "NOT RECOMMENDED FOR WAVE SOLDERING". +5 to +60 °C. |
| D10 SS14-E3/61T | Vishay SS12–SS16, 23-Apr-2020 | https://www.vishay.com/docs/88746/ss12.pdf | SMA. `61T` = 7" reel of 1800. Cathode band. |
| U3 substitute NCP730ASN330T1G | onsemi NCP730 Rev 7 (Dec 2025) | https://www.onsemi.com/pdf/datasheet/ncp730-d.pdf | TSOP-5 1 IN, 2 GND, 3 EN, 4 NC (fixed), 5 OUT. Stable with effective COUT 1–100 µF, ESR 1–200 mΩ. **NCV8730 is not in this document.** |
| D1–D6, D9, D16 BAV199; D15, D17–D19 BAT54 (pinout cross-check) | onsemi BAV199L (CASE 318 Style 11); BAT54L (Style 8) | https://www.onsemi.com/pdf/datasheet/bav199lt1-d.pdf ; https://www.onsemi.com/pdf/datasheet/bat54lt1-d.pdf | BAV199L: 1 anode, 2 cathode, 3 cathode/anode. BAT54L: 1 anode, 3 cathode. These are **second-source** documents. The Nexperia primaries `assets.nexperia.com/documents/data-sheet/BAV199.pdf` and `BAT54_SER.pdf` returned Access Denied. |
| VCAP pin voltages (supporting only) | TI E2E user-posted "Pins-Voltage.pdf"; E2E threads 74026, 892584, 1375611 | https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/73/Pins-Voltage.pdf | At AVDD 5 V: VCAP1 ≈ 1.3 V, VCAP2 ≈ 2.5 V, VCAP3 ≈ 6.9 V. User data, not a TI specification. |
| J11 61301421121, SW1 61300211121 | Würth datasheets | https://www.we-online.com/components/products/datasheet/61301421121.pdf (and 61300211121) | **Access Denied.** I used RS listings 828-1538 and 163-5272 / 233-9506 through WebSearch snapshots. |

---

## 1. Findings (most severe first)

No P0 or P1 finding survived verification in the T6 scope. This does not show that the board works. It means only that the variant, BOM and assembly data I could check against primary sources would not, by themselves, guarantee a respin or damage. The highest risk below is a **build trap that bricks every stack built from the printed notes** (T6-01).

---

### T6-01 [P2] Slot-strap table is wrong in Polarity-notes.txt and on all 15 Assembly-top.pdf legends. Slot 1 gets R84 fitted and slot 3 gets R84 removed.

**Location**
- `Neuronic-A0.7-hand-assembly.zip › Polarity-notes.txt`, section 1, lines "Slot 1 …" and "Slot 3 …".
- `Assembly-top.pdf`: the page legend on pages 1–15.
- The source generator is `hardware-a0.7/tools/assembly_drawing_a07.py`. I did not run it and read it for intent only.

**Evidence**
- [CAD-verified — committed release-package file, read directly] `Polarity-notes.txt` (zip copy, byte-identical to the committed file after LF folding):
  ```
  Slot 1 (base, top of stack): FIT R80 (CS1), R83, R84. DNP R81, R82. Fit ALL + BASE parts.
  Slot 2 (expansion):          FIT R81 (CS2), R84.      DNP R80, R82, R83. Fit ALL parts only.
  Slot 3 (expansion):          FIT R82 (CS3), R83.      DNP R80, R81, R84. Fit ALL parts only.
  ```
- [CAD-verified — release-package file, PyMuPDF text extraction] `Assembly-top.pdf`. The extracted text has the same legend 15 times:
  ```
  Slot straps: S1(BASE)=R80,R83,R84(DNP:R81,R82) | S2=R81,R84(DNP:R80,R82,R83) | S3=R82,R83(DNP:R80,R81,R84)
  ```
- [CAD-verified] The authoritative sources all agree with each other and disagree with the notes:
  - `interface-a07.json` slots:
    - SLOT1: CS link R80, code `01`, `fitted_straps: [R83]`
    - SLOT2: R81, code `10`, `[R84]`
    - SLOT3: R82, code `11`, `[R83, R84]`
  - `bom-a07-slot1-base.csv`:
    - `R83,1k,R_0805_2012Metric,RC0805FR-071KL,Yageo,"SLOT1,SLOT3",FIT`
    - `R84,1k,…,"SLOT2,SLOT3",DNP`
  - `bom-a07-slot3.csv`: R82 FIT, R83 FIT, R84 FIT.
  - `pos-a07-slot1.csv` contains R80 and R83, not R84. `pos-a07-slot3.csv` contains R82, R83 and R84.
  - `design-a07.json` (slot table, around line 414) agrees with the BOMs.
  - PCB silkscreen (F.Silkscreen text, read with pcbnew): `SLOT / 1 BASE / 2 / 3`, `CS R80 / R81 / R82`, `STRAPS R83 / R84 / R83+R84`. This is correct.
  - The **red crosses** in the same Assembly-top.pdf are correct:
    - Slot 1: 6 crosses (R58, R72, R81, R82, **R84**, R98).
    - Slot 3: R83 and R84 are **not** crossed (page 15 render checked).
    - The drawing therefore contradicts its own legend.
- [calculated] Strap logic: R83 is 1 kΩ from DVDD to GPIO3_SLOT and R84 is 1 kΩ from DVDD to GPIO4_SLOT, each against a 10 kΩ pull-down (R39/R40). A fitted strap reads about 3.0 V (high); an open strap reads 0 V. The code is (GPIO4, GPIO3).
  - Built per the notes, slot 1 has R83 + R84 → code **11**. The correct code is 01.
  - Built per the notes, slot 3 has R83 only → code **01**. The correct code is 11.

**Primary-source proof.** The owning design data in `interface-a07.json` host rules says:
- keep GPIO49 (CS3) high-Z until slot code `01` is confirmed on CS1
- check "slot code == CS slot" on every frame

That is the stated contract, [CAD-verified as text]. The firmware is not in T6 scope.

**What breaks in real life**
- The assembler follows the printed notes, which the PDF repeats on every page.
- The **base board alone** (6-ch build) then reads code 11 on CS1. The host's own safety rule refuses to start, so every 6/12/18-ch build fails bring-up.
- On 18-ch, slot 3 also reads 01 on CS3.
- There is no electrical damage: the straps are 1 kΩ pull-ups. However, the failure looks like an SPI or stack fault and wastes bench time.
- If firmware were ever relaxed to "warn only", slots would be mislabeled in the data. That breaks the auditable-acquisition requirement in AGENTS.md.

**Minimal fix.** Correct the notes and legend so they match the BOM:
- `S1(BASE)=R80,R83 (DNP:R81,R82,R84)`
- `S2=R81,R84 (DNP:R80,R82,R83)`
- `S3=R82,R83,R84 (DNP:R80,R81)`

Then regenerate the zip and manifest. **[BOM / ASSEMBLY ONLY]** (documentation; copper and silk are correct). Rework on built boards: move R84 from slot 1 to slot 3.

**Confidence:** High. Three independent machine-readable sources, the silkscreen and the PDF's own crosses all disagree with the notes and legend.

---

### T6-02 [P2] KiCad sources carry no slot variants. Any KiCad-native export, and the bundled Assembly-top-kicad-fab.pdf, describes a board with all 155 parts fitted.

**Location**
- `hardware-a0.7/kicad/neuronic_a07.kicad_pcb` and the `.kicad_sch` hierarchy
- `Neuronic-A0.7-hand-assembly.zip › Assembly-top-kicad-fab.pdf`

**Evidence**
- [CAD-verified] pcbnew dump:
  - The DNP attribute is set only on R58, R72 and R98. No footprint has "exclude from BOM" or "exclude from pos" set.
  - The 72 BASE parts and R80–R84 carry only a custom `Variant` field (`ALL`, `BASE`, `SLOT1`, `SLOT2`, `SLOT3`, `"SLOT1,SLOT3"`, `"SLOT2,SLOT3"`, `DNP`).
- [CAD-verified] `kicad-cli sch export bom` on a copy gives 155 references.
  - Values, MPNs, footprints and the Variant field equal the committed slot BOMs (`cmp_sch.py`: 0 mismatches).
  - Schematic DNP is set only on R58, R72 and R98.
  - The schematic contains no `(variant …)` definitions.
- [CAD-verified — release-package file] `Assembly-top-kicad-fab.pdf` is a single generic page titled "Neuronic A0.7 …", dated 2026-12-07. It draws every footprint with no slot marking or DNP cross.
- [CAD-verified] Variant selection exists **only** in the custom CSVs written by repo tooling (`bom-a07-slot*.csv`, `pos-a07-slot*.csv`) and in the 15-page Assembly-top.pdf.

**What breaks in real life.** This bites whenever anyone does any of the following:
- uploads `neuronic_a07.kicad_pcb` to an assembler that builds its own BOM/CPL
- exports "Fabrication Outputs → BOM/Component placement" from KiCad
- assembles from the KiCad fab drawing

The resulting board, or every slot of the stack, gets all 155 parts. [calculated] With every board fitted like that:
- R80 + R81 + R82 tie CS1, CS2 and CS3 together through J18. A host CS selects every module at once, and the MISO outputs fight through R54 (1 kΩ).
- Every board fits R83 + R84, so every board reports code 11.
- On slots 2/3, the BASE drivers are duplicated onto shared stack nets: Y1 → ADS_CLK, U11 → REF_BUF, U8 → MARK and U3 → DVDD. Push-pull outputs fight each other through their 100 Ω series parts (R41–R46, R70, R95, R96, R141, R142). With 100–200 Ω in the loop at 3.3–5 V, contention currents are roughly 15–50 mA [calculated, order of magnitude]. Two LDOs would also run in parallel on DVDD.

The host would refuse to run, so this is probably not destructive. But it is an expensive mis-build, because the TQFP and ESQ parts are hard to rework.

**Minimal fix**
1. State in `Polarity-notes.txt` and `Shop-notes.txt` that `bom-a07-slot*.csv` and `pos-a07-slot*.csv` are the only valid BOM/CPL. Never let a fab or assembler auto-generate them from the board file.
2. Remove `Assembly-top-kicad-fab.pdf` from the hand-assembly zip, or watermark it "ALL PARTS – NOT A BUILD VARIANT".
3. Optionally define KiCad 10 design variants (Slot1/Slot2/Slot3) so that native exports are correct.

**[BOM / ASSEMBLY ONLY]**

**Confidence:** High for the data facts. The impact depends on someone using a native export, which the shipped generic PDF invites.

---

### T6-03 [P2] The purchasing BOM omits items without which the instrument cannot be powered, stacked, harnessed or trimmed, and it has no attrition allowance.

**Location:** `hardware-a0.7/bom/bom-a07-purchasing.csv` (45 MPN lines). Columns: `MPN,Manufacturer,Value,Footprint,Qty slot 1 (base),Qty slot 2,Qty slot 3,Qty 6 ch (slot 1),Qty 12 ch (slots 1-2),Qty 18 ch (slots 1-3),References,Not fitted,Substitute`.

**Evidence.** [CAD-verified] `purch.py`: every line equals the sum of FIT references across the slot BOMs, and the 6/12/18-ch columns add up correctly. The file contains PCB-mounted parts only. The following are absent:

| Missing item | Why it is required | Source of the requirement |
| --- | --- | --- |
| **SW1 mate**: 2.54 mm shunt or a 2-pin cable to a panel switch | SW1 (61300211121, a bare 1×2 header) is **in series** between `VBAT_DIODE` and `VBAT`. Pads: SW1.1 VBAT_DIODE, SW1.2 VBAT [CAD-verified]. With nothing on SW1, no board ever powers. | `pads.txt`; `docs/PROCUREMENT.md` ("SW1 shunt if used") |
| **J12 battery mate**: JST XHP-2 housing, 2 × SXH-001T-P0.6 contacts and a crimp tool (or a pre-crimped lead) | J12 is B2B-XH-A. The 6 × AA input has no other entry. | JST eXH [DS-verified]; design-a07.json:252 "6 x AA (7.2-10.2 V) on the base" |
| **6 × AA holder** (covered, with leads) and cells | Bench power source | design-a07.json:252; PROCUREMENT.md |
| **J17 mate** (XHP-2 and contacts), marker bench lead | J17 is fitted on the base | slot-1 BOM |
| **J11 mate**: 2×7 IDC socket or Dupont housing, cable, key plug for position 2 | The host link. V-09 keying depends on it. | parts-a07.json:234; Polarity-notes "socket cavity 2 blocked" |
| **Stack hardware**: M3 × 12 mm M-F hex standoffs (n = 4 per gap), M3 × 10 mm M-F feet (4), M3 nuts (4) | Required to stack. No MPN anywhere (V-10). | mechanics-a07.json lines 5–6 |
| **C15 trim stock**: 12, 18 and 22 pF C0G 0805 | Polarity-notes say "keep 12/15/18/22 pF trim stock". Only 15 pF (1 pc) is on the BOM. | Polarity-notes §1 |
| **V-08 coupon**: one spare ESQ-112-13-G-D and one ESQ-106-13-G-D, plus one spare bare PCB as alignment gauge | Polarity-notes make V-08 a **stop condition before any real board**, on "a spare bare board" | Polarity-notes header; A0_7_STACK_ARCHITECTURE (intent) |
| **Electrode leads** with 1.5 mm touch-proof plugs: 8 / 14 / 20 for 6 / 12 / 18 ch | The jacks need mating leads (bench use only, per AGENTS.md) | purchasing line 16 jack counts |
| **Host board** ESP32-P4-WIFI6-DB | Required for any acquisition | AGENTS.md |
| **Attrition**: +10 % or a minimum of +2 on 0805 passives, +1 on each IC, extra J18/J19 | The `Qty` columns equal placements exactly, so a single dropped 0805 or a lifted U1 pad stops the build. | — |

**What breaks in real life.** An order placed from this CSV alone gives assembled boards that cannot be switched on (SW1), powered (J12), stacked (standoffs) or connected to the host (J11 cable). It also gives no V-08 coupon parts. The V-08 gate then either blocks the build or is silently skipped.

**Minimal fix.** Add an "Off-board / mechanical / spares" section to `bom-a07-purchasing.csv`, or a second CSV, with the MPNs above and the 6/12/18-ch quantities. Include the attrition row. **[BOM / ASSEMBLY ONLY]**

**Confidence:** High.

---

### T6-04 [P2] J11 MPN 61301421121 is an **unshrouded** WR-PHD 2×7 pin header. The design data calls it shrouded or boxed and relies on it for keying.

**Location**
- `parts-a07.json:227–234` (J11)
- `bom-a07-*.csv` J11
- `Shop-notes.txt:23`
- footprint `PinHeader_2x07_P2.54mm_Vertical_KeyShroud`
- `Polarity-notes.txt` J11 line

**Evidence**
- [CAD-verified] `parts-a07.json:234`: `"review": "Base only. 2x7 shrouded header; pin 2 keyed. Pin 14 = HOST_ADS_CS3_N (A0.7)."`
- [CAD-verified] `Shop-notes.txt:23`: `J11 (2x7 box header) and SW1 (2-pin header): 16 plated 1.10 mm holes.`
- [CAD-verified] Footprint descr: "Wuerth WR-PHD 1.10 mm hole pattern; courtyard admits a shrouded box header; pad 2 is the keyed unconnected position". Fab outline 8.9 × 25.4 mm.
- [CAD-verified] `Polarity-notes.txt`: `J11 Wurth 2x7 header (base): pin 2 post removed / socket cavity 2 blocked; clip leads <= 1.5 mm (see V-09).`
- [unverified — Würth datasheet blocked; RS listing 828-1538 seen through a search snapshot] 61301421121 is "WR-PHD … 14 contacts, 2.54 mm, 2 row, **Unshrouded**", mating 6 mm, tail 3 mm. `mechanics-a07.json` itself cites "RS listing 828-1538: mating 6 mm, tail 3 mm".

**Primary-source proof:** Pending, because the Würth PDF was blocked. The RS listing and the Würth family naming (6130xx21121 = WR-PHD THT pin header, straight) both indicate a bare pin header. The Würth WR-BHD box headers are the 6120xx21621 family [assumed].

**What breaks in real life**
- An unshrouded 2×7 header has no polarisation wall. A 2×7 IDC or Dupont socket can be fitted rotated 180° or shifted by one row or column. Only the pin-2 key (a removed post plus a blocked socket cavity) prevents it, and that relies on the assembler physically removing the post.
- J11 carries host 3.3 V I/O, the buffer supply (pin 11) and IF_EN (pin 12), per the AGENTS.md J11 contract. A rotated plug puts host 3.3 V supply on a ground or signal pin.
- This is exactly the V-09 risk, made worse because the "shroud" in the design intent does not exist in the ordered part.

**Minimal fix.** Order a polarised 2×7 2.54 mm THT box header with a centre key slot, for example the Würth WR-BHD 2×7 straight. The footprint courtyard already admits it. Check the box header's pin diameter against the 1.10 mm holes. Keep the pin-2 key as a second barrier. Correct `parts-a07.json` and `Shop-notes` to name the real part. **[BOM / ASSEMBLY ONLY]**

**Confidence:** Medium-high. The listing evidence is consistent, but the primary datasheet could not be fetched.

---

### T6-05 [P2] ESQ stack-header ordering and processing traps (non-returnable; lead-wave-only insulator)

**Location**
- J18 `ESQ-112-13-G-D` and J19 `ESQ-106-13-G-D`: purchasing lines 19–20 and parts-a07.json
- Polarity-notes V-08 paragraph

**Evidence**
- [DS-verified] Samtec F-226 (Rev 16JUN26):
  - "Some lengths, styles and options are non-standard, non-returnable."
  - "Lead-Free Solderable: No, Lead Wave only."
  - Insulator: "Black Glass Filled Polyester".
  - Lead style −13: A (tail) = 7.36 mm, B (body) = 11.05 mm.
  - −12 = 2.29 mm tail (non-stack-through); −14 = 12.19 mm.
  - ESQ = 0.64 mm square tail. ESW is the alternate "x 0.79" tail.
  - Insertion depth 3.68–6.35 mm.
- [CAD-verified] The BOM names the right family and lead style (ESQ, −13, −G, −D). `mechanics-a07.json` uses body 11.05 mm and insertion 3.68–6.35 mm.
- [CAD-verified] The V-08 paragraph in Polarity-notes covers alloy, iron, dwell, insulator deformation and mate cycles. It does **not** quote the Samtec processing limit, and it gives no maximum iron temperature or dwell time.
- [unverified — search snapshots, not live] ESQ-112-13-G-D: Avnet showed stock 0 with a placeholder lead time; DigiKey showed about 29 pcs (May 2026 aggregator). ESQ-106-13-G-D is listed at several distributors.

**What breaks in real life**
1. Ordering errors are expensive here and may not be returnable. Each of these mistakes ruins the stack geometry:
   - ESW instead of ESQ
   - −12 or −14 instead of −13
   - −T/−L plating instead of −G
   - −S (single row) instead of −D

   For example, −12 does not reach the next board, and −14 bottoms out.
2. 18-ch needs 3 + 3 parts, plus the V-08 coupon parts (T6-03). ESQ-112 stock is thin [unverified].
3. The insulator is rated for leaded wave only. Hand soldering with lead-free alloy at high iron temperature, or hot air nearby, risks softening the insulator and tilting the posts. The alignment gauge would then fail. V-08 is the right gate, but the limit itself should be stated.

**Minimal fix**
- Lock the exact strings `ESQ-112-13-G-D` and `ESQ-106-13-G-D` with "no substitution".
- Buy the coupon parts in the same order.
- Add to Polarity-notes: "Samtec: not lead-free reflow rated (lead wave only). Use leaded or low-temperature alloy if V-08 permits; no hot air within X mm of J18/J19 after they are fitted."

**[BOM / ASSEMBLY ONLY]**

**Confidence:** High on the datasheet facts. Medium on stock, which is [unverified].

---

### T6-06 [P2] Single-source and low-stock parts on the critical path [unverified live stock]

**Location:** purchasing lines 3 (C9), 16 (J1–J6, J9, J10), 35 (R99), 19 (J18).

**Evidence**
- `8R003661901F` (P1 touch-proof, 8/14/20 pcs for 6/12/18 ch):
  - [DS-verified] The P1 36619 drawing rev H exists.
  - [unverified] A DigiKey search snapshot showed only the `-903F` variant, through Marketplace (https://www.digikey.com/en/products/detail/p1-technologies/8R003661903F/26236164). No distributor listing for `-901F` was found. It is probably direct-from-P1 only.
- `C0805C431F5GACTU` (C9, 430 pF ±1 % C0G):
  - [DS-verified] The KEMET spec sheet generates for this MPN, so the part exists.
  - [unverified] No distributor listing was found; only the J (±5 %) and K variants are listed (Avnet `c0805c431j5gactu`).
  - [calculated] design-a07.json:234 gives C9 + C15 = 445.7 pF as the clock or filter target. A ±5 % 430 pF part contributes ±21.5 pF, which is larger than the ±5 pF reach of the 12/15/18/22 pF C15 trim set.
- `RT0805BRD07127KL` (R99, 127 k 0.1 %): [unverified] digikey.be snapshot showed a 20-week factory lead time; X-ON showed 6271 pcs.
- `ESQ-112-13-G-D`: see T6-05.

**What breaks in real life.** The order stalls, or the purchaser substitutes. A J-tolerance C9 or a 1 % R99 silently degrades the trim (C9) or the VBAT trip (R99: 0.405 V × 137 k/10 k = 5.548 V nominal [calculated]). A 1 % pair moves the trip by about ±2 %, roughly ±0.11 V.

**Minimal fix.** Before ordering, confirm live stock for these four lines. Pre-approve substitutes and record them in the `Substitute` column:
- C9: any 430 pF C0G ±1 % 50 V 0805, or 430 pF ±2 % G-tolerance, which still needs a trim re-check
- R99: any 127 k 0.1 % 25 ppm 0805 thin film (Susumu RG, Panasonic ERA-6A)
- 8R003661901F: order direct from P1 early

**[BOM / ASSEMBLY ONLY]**

**Confidence:** Medium. All stock data is [unverified], because the distributor pages blocked automated fetches.

---

### T6-07 [P3] Look-alike parts: 0.1 % thin-film and 1 % thick-film resistors share the value "100k". The BAT54 and BAV199 SOT-23 parts share a footprint and print no refdes.

**Location**
- slot BOMs:
  - "100k" = RT0805BRD07100KL (0.1 %) on R1–R12, R17, R18
  - "100k" = RC0805FR-07100KL (1 %) on R37, R56, R57, R71, R88
- D1–D6, D9, D16 (BAV199) and D15, D17, D18, D19 (BAT54)

**Evidence**
- [CAD-verified] Both 100 k MPNs carry Value `100k`. The 10 k 0.1 % part is correctly labelled `10k 0.1%` (R100) and the 127 k part `127k 0.1%` (R99), so the 100 k labelling is inconsistent.
- [CAD-verified] 136 of 163 footprint refdes sit on F.Fab only. Silk refdes are printed only for D10, F1, J*, R80–R84, SW1, U1–U5, U7, U8 and Y1. All diodes except D10 rely on the drawing.
- [DS-verified, second source] Pinouts:
  - onsemi BAV199L Style 11: 1 anode, 2 cathode, 3 common.
  - BAT54L Style 8: 1 anode, 3 cathode.
- [CAD-verified] The pad nets match these pinouts:
  - D1: GND / AVDD_5V / EEG1
  - D17: VREFP → AVDD_5V
  - D18: STACK_PG → PG_LOCAL
  - D19: AVDD_5V → VBAT

**What breaks in real life**
- Unmarked 0805 thin-film and thick-film chips look the same. A 1 % part in the 0.1 % electrode-path network (R1–R12) degrades matching. A 0.1 % part in a 1 % position does no harm, but leaves the 0.1 % network short.
- A BAT54 swapped into a BAV199 position loses the positive clamp and adds microamp-level Schottky leakage on an EEG input. A BAV199 in a BAT54 position works, with a higher forward voltage.

**Minimal fix**
- Set Value to `100k 0.1%` on R1–R12, R17 and R18.
- Add "keep 0.1 % and 1 % reels separate; BAT54 vs BAV199 marking codes" to Polarity-notes.

**[BOM / ASSEMBLY ONLY]**

**Confidence:** High.

---

### T6-08 [P3] Hand-assembly process gaps: no ESD, MSL/bake or surface-finish decision. F1 needs hot air.

**Location:** `Polarity-notes.txt`; `Shop-notes.txt:31`.

**Evidence**
- [DS-verified] ADS1299-6PAG is MSL3 / 168 h. TPS3702CX50DDCR and OPA376AIDBVR are MSL2. ADS1299 ESD is HBM ±1000 V and CDM ±500 V, low for hand handling.
- [CAD-verified] Polarity-notes contains no ESD, MSL, bake or floor-life text: `grep -i "esd\|msl\|bake"` finds nothing.
- [DS-verified] Bourns MF-MSMF: "Hand soldering is not recommended for these devices." Polarity-notes already says "reflow with hot air or hotplate", [CAD-verified], which is good.
- [CAD-verified] `Shop-notes.txt:31`: "Lead-free HASL or ENIG to be agreed for hand assembly of U1 (0.50 mm pitch)." The finish is still open.
- [CAD-verified] The Y1 SiT8008 5032 is leadless. The footprint pads are 1.5 × 2.0 mm at ±1.27 / ±1.3 mm, which is the datasheet's 1.5 × 1.6 mm land extended 0.4 mm outward [DS-verified land]. That is good for hand soldering.
- [CAD-verified] The ESQ GND pins have thermal reliefs (0.5 mm spoke, 0.5 mm gap) on the In1/In2 GND zones, which helps the iron.

**What breaks in real life**
- If a TQFP tray is opened days before soldering and then reworked with hot air, popcorning or delamination is possible.
- Without ESD control, a CDM ±500 V part hand-placed on an ungrounded mat is at risk. A latent input-leakage defect would look like an EEG noise problem.
- HASL coplanarity on 0.3 mm × 0.5 mm-pitch TQFP pads and a leadless 5032 increases bridges and opens.

**Minimal fix**
- Add an ESD line to Polarity-notes: wrist strap and grounded mat.
- Add an MSL line: bake per J-STD-033 if the ADS1299 bag was opened more than 168 h ago.
- Choose **ENIG** in the fab order. **[FAB ORDER OPTION ONLY]** for the finish; **[BOM / ASSEMBLY ONLY]** for the notes.

**Confidence:** High.

---

### T6-09 [P3] Documentation and data drift in the release package

**Evidence and locations** (each line [CAD-verified] unless stated otherwise):

1. **Nonexistent diodes in Polarity-notes.** The notes read `D1-D9,D11-D14,D16 BAV199 SOT-23 … (D9/D14/D16 base only)`. In the BOM and PCB:
   - BAV199 = D1–D6, D9, D16
   - D10 = SS14
   - BAT54 = D15, D17, D18, D19

   D7, D8 and D11–D14 do not exist. D14 is named as "base only", but there is no D14.
2. **"F.Fab pin-1 dot"** is the pin-1 reference for U2–U5, U7–U12. F.Fab is not printed on the board. The board has silk pin-1 triangles on SOT/TSSOP/TQFP [CAD-verified], and Assembly-top.pdf says "Black dot = pin 1". The notes should point to the silk triangle or the drawing dot.
3. **"Tick each ref on the FIT/DNP sheet (architecture 3.5)"** (Assembly-top.pdf footer, every page). No FIT/DNP sheet is in the zip. Only the slot BOM CSVs are.
4. **parts-a07.json source URLs are wrong:**
   - C15 (`C0805C150J5GACTU`, 15 pF) points to `…/specsheet/C0805C100J5GACTU` (a 10 pF part) at line 408.
   - R30/R89/R130 (`RC0805FR-072K7L`) points to `…/specsheet/RC0805FR-0710KL` at line 532.
5. **U3 substitute cites an uncommitted document.**
   - `parts-a07.json:43` and purchasing line 39 say: "onsemi NCV8730ASN330T1G (backup NCP730ASN330T1G) … (docs/PROCUREMENT.md, uncommitted, 2026-12-06)".
   - The committed `docs/PROCUREMENT.md` has no NCV8730 entry.
   - [DS-verified] NCP730 Rev 7 confirms NCP730ASN330T1G: TSOP-5 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT, same order as TPS7A24 DBV. It is stable with 1–100 µF effective COUT, so it is compatible with about 20.5 µF on DVDD for 3 boards [calculated].
   - NCV8730 is **not** in that document, so the primary choice is [unverified].
6. **C15 value placeholder.** `15pF C0G (M4)` stands against a 17.5 pF routed estimate (Polarity-notes). The final value is a bench trim.
7. **Mounting-hole plating.** `mechanics-a07.json` says `"MountingHole_3.2mm_M3": "plated M3 hole"`. The PCB footprint is `np_thru_hole`, drill 3.2 [CAD-verified], and `Shop-notes.txt:27` says "4 non-plated 3.20 mm holes". Shop-notes and CAD agree, so the JSON is wrong.
8. **Manifest coverage.**
   - `manifest.json › source_sha256` covers the .kicad_* files, design-a07.json and parts-a07.json. It does **not** cover `bom/*.csv`, `pos/*.csv` or `interface-a07.json`.
   - The zip copies are hashed under `assembly_files`, but a later edit to the committed BOM CSVs would not invalidate the manifest's source section.
9. **Checklist premise "163 parts".** It is consistent, but not as a purchase count.
   - The manifest summary ("15 A4 pages … 163 parts") = 155 BOM refs + 8 SMD test-pad footprints (TP1–TP3, TP5–TP9; TP4 is unused). The PCB has 167 footprints, the 163 above plus H1–H4.
   - Purchased placements are **149 / 77 / 78** per slot, so 149 (6 ch), 226 (12 ch) and 304 (18 ch).
   - "13 jacks and connectors" = J1–J6, J9–J12, J17–J19 [CAD-verified].
10. **J11 "box header"/"shrouded" wording.** See T6-04.

**What breaks in real life.** Confusion at the bench and wasted time. Item 1 could send an assembler looking for D7/D8 pads that do not exist.

**Minimal fix.** Correct the text, URLs and JSON. Add the bom/pos/interface files to `source_sha256`. **[BOM / ASSEMBLY ONLY]**

**Confidence:** High.

---

### T6-10 [P3] R96 (REF buffer series, 100 Ω 1206) runs at about 88 % of its rating under a REF_BUF short

**Location:** R96 (`RC1206FR-07100RL`), REF_BUF_DRV → REF_BUF.

**Evidence**
- [DS-verified] OPA376 short-circuit current +30 / −50 mA. RC1206 is 0.25 W at 70 °C.
- [calculated] With REF_BUF shorted to AVDD and the op-amp sinking: (5 V − ~0.3 V)/100 Ω ≈ 47 mA, so P = 0.047² × 100 ≈ 0.22 W, about 88 % of rating.
- The fault is bounded by the op-amp's own current limit and is not sustained in normal use. Fine at bench temperature. The 1206 size was evidently chosen for this.

**Minimal fix:** None required. Optionally use a 0.5 W 1206, such as the anti-surge RCS or ERJ-P08 parts. **[BOM / ASSEMBLY ONLY]**

**Confidence:** Medium. The fault current depends on the op-amp output at the rail.

---

### T6-11 [P3] The notes never say that SW1 must be closed (shunt or switch lead) for the board to power

**Location:** SW1 `61300211121` (Value `POWER`); silk "POWER SW"; Polarity-notes SW1 line.

**Evidence**
- [CAD-verified] SW1.1 = VBAT_DIODE (D10 cathode side) and SW1.2 = VBAT. SW1 has no GND pin.
- [unverified — RS listing via search] 61300211121 is an unshrouded 1×2 WR-PHD header.
- [CAD-verified] The silk shows "POWER SW". The "1+ 2−" silk is a board text at (138, 73) beside J12 at (130, 73), so it marks the battery input, not SW1.
- [CAD-verified] The Polarity-notes SW1 line is only `SW1 2-pin header (base): clip leads <= 1.5 mm.` It does not say what mates with SW1 or that it must be closed.

**What breaks in real life**
- An assembler or first user may leave SW1 open, because nothing on the BOM mates with it (T6-03), and then report a "dead board".
- I checked whether a battery lead plugged onto SW1 by mistake could cause harm. It cannot: SW1 has no GND pin, and D10 blocks back-feed toward J12, so there is no current path [CAD-verified pad nets]. No hazard was found there.

**Minimal fix.** Add "SW1 = series power switch between D10 and VBAT; fit a 2.54 mm shunt or a panel-switch lead to power on" to Polarity-notes, and put the mate on the BOM (T6-03). **[BOM / ASSEMBLY ONLY]**

**Confidence:** High.

---

## 2. Checklist coverage

| # | Checklist item | Result | Finding / proof |
| --- | --- | --- | --- |
| 1.1 | Every MPN real, active and orderable; package matches footprint | **Partly clean; exceptions** | **Clean, [DS-verified]:** every TI part ACTIVE in the 2026 package addenda (TPS7A2450/2433DBVR SOT-23-5 DBV; TPS3702CX50DDCR SOT-23-6 DDC; TPS3808G33/G01DBVR; TXU0304PWR TSSOP-14; OPA376AIDBVR; SN74LVC1G17DBVR; ADS1299-6PAG TQFP-64). All 10 KEMET MLCCs and T491B exist with the stated value, tolerance, V, dielectric and case. Yageo RT/RC parts confirmed. Bourns MF-MSMF020/33X-2 (1812, no NRND). Vishay SS14-E3/61T (SMA). SiT8008 code decodes to 5032, ±50 ppm, 3.3 V, OE, which matches the `Oscillator_SiT8008_5032_HandSolder` footprint. Samtec ESQ −13 −G −D. JST B2B-XH-A. P1 36619. **Footprint lands [CAD-verified vs DS]:** TQFP-64 pad 1 at (−5.6625, −3.75), 1.475 × 0.3 mm, consistent with PAG. SOT-23-6 1.325 × 0.6 mm at 0.95 pitch, compatible with the DDC land 1.1 × 0.6 / 2.7 span. 5032 lands extended (T6-08). ESQ 1.02 mm drill for 0.64 mm sq tails (diagonal 0.905 mm [calculated]). XH 1.0 mm. **Exceptions:** T6-04 (J11 unshrouded); T6-06 (C9, 8R003661901F, R99 stock); T6-05 (ESQ stock). **Could not verify:** Würth 61301421121 / 61300211121 and Nexperia BAV199,215 / BAT54,215 primary datasheets (Access Denied). Pinouts confirmed from the onsemi second source; Nexperia active status only from search snapshots [unverified]. |
| 1.2 | J11 61301421121 and SW1 61300211121 match footprints and values | **Finding** | T6-04 (J11 is unshrouded, but documented as shrouded/box). T6-11 and T6-03 (SW1 is a bare header in series with VBAT; no mate on the BOM). The 1.10 mm holes suit 0.64 mm sq pins (diagonal 0.905 mm) [calculated]. Würth's recommended drill could not be verified (blocked). |
| 1.3 | Capacitor derating: VBAT | **Checked clean** [calculated from DS Y-SIM] | C0805C475K3RACTU 4.7 µF / 25 V X7R at 10.2 V max (6 × AA fresh, design-a07.json:252) = 41 % of rating. Y-SIM about −45 % at 10 V, so about 2.6 µF effective, above the TPS7A24 CIN of 1 µF [DS-verified]. |
| 1.3 | AVDD 5 V / DVDD 3.3 V | **Checked clean** [calculated] | AVDD about 17 µF effective (C0805C106K3PACTU X5R −32 % at 5 V; others small). DVDD per board plus the stack total about 20.5 µF for 3 boards. Both are within the TPS7A24 range (1 µF ≤ COUT_eff ≤ 50 µF recommended, SBVS386E). The NCP730 substitute is also stable (1–100 µF). |
| 1.3 | VREFP | **Checked clean** [calculated] | 2 × C1210C226K3RACTU: −17 % at 4.5 V gives 2 × 18.3 µF, well above the SBAS499C minimum of 10 µF. |
| 1.3 | VCAP3 ≈ 6.9 V | **Checked clean** [calculated; VCAP3 voltage from E2E user data, not a TI spec] | C0805C105K3RACTU (25 V X7R) at 6.9 V is −8 %, so 0.92 µF effective, plus C0805C104K5RACTU 100 nF / 50 V in parallel. This meets "1 µF ∥ 0.1 µF" within tolerance. SBAS499C states no VCAP3 voltage. The real voltage is bench-only. |
| 1.3 | VCAP1 tantalum | **Checked clean** | C24 T491B107M006AT, 100 µF ±20 %, 6.3 V at 85 °C [DS-verified]. VCAP1 ≈ 1.3 V (E2E user data) is 21 % of rating [calculated]. SBAS499C §11 allows tantalum. C24 pad 1 net = VCAP1, the + side, with silk polarity bracket [CAD-verified]. Leakage 6.3 µA max is acceptable on a reference-cap node [assumed; bench-only]. The KEMET anode-band convention is [assumed], not in the fetched sheet. |
| 1.3 | C0G parts and tolerances | **Checked clean except C9 stock** | C0805C471F5GACTU (470 pF ±1 %), C0805C431F5GACTU (430 pF ±1 %), C0805C152J5GACTU (1.5 nF ±5 %), C0805C150J5GACTU (15 pF ±5 %): all C0G / 50 V [DS-verified]. See T6-06 (C9 availability vs trim range) and T6-09 item 6 (C15 placeholder). |
| 1.4 | 0.1 % chains | **Checked clean; labelling finding** | RT0805BRD07100KL, RT0805BRD0710KL and RT0805BRD07127KL are 0.1 %, 25 ppm, 0.125 W at 70 °C [DS-verified]. The 100 k label is ambiguous (T6-07). |
| 1.4 | R99/R100 divider | **Checked clean** [calculated] | 127 k / 10 k into TPS3808G01 SENSE (0.405 V) gives a 5.548 V VBAT trip. R99 dissipation at 10.2 V is (10.2 × 127/137)²/127 k ≈ 0.70 mW, tiny. Lead-time risk in T6-06. |
| 1.4 | R50/R52 499 Ω | **Checked clean** [calculated] | Worst case, the full 5.0 V across: 5.0²/499 = 50 mW, 40 % of 0.125 W. |
| 1.4 | Every package rating | **Checked clean except R96 margin** | R51 ≈ 10.9 mW; R30/R89/R130 ≈ 4 mW; all others in the µW–mW range (0805 0.125 W). R96: T6-10. |
| 2.1 | No base-only part fitted on Slot 2/3; no required part DNP | **Checked clean** [CAD-verified] | Every `BASE` ref is FIT on slot 1 and DNP on slots 2/3. Every `ALL` ref is FIT on all three. Only R58, R72 and R98 are DNP everywhere, and these are the documented options (BIASINV_OPT, CLKSEL fallback, REF_BUF bypass). **Net-by-net shared-bus check** on J18/J19 found exactly one driver per stack net when built per the CSVs:<br>• VBAT and DVDD (U3 base only)<br>• STACK_PG (wired-OR through D18 on every slot, as intended)<br>• MARK (U8 base only)<br>• ADS_CLK (Y1 base only)<br>• REF_BUF (U11 base only)<br>• CS1/2/3 (one 0 Ω per slot)<br>• MISO (through R54 1 k on each slot)<br>D17 and D19 FIT on all slots matches the notes' "fitted deviations". |
| 2.2 | R80–R84 agree across interface-a07.json, BOMs, placement files, Assembly-top.pdf and silkscreen | **Finding** | interface-a07.json = BOMs = pos files = PCB silk table = PDF red crosses [CAD-verified]. The **Polarity-notes and the PDF legend text are wrong** (T6-01). The KiCad sources carry no variants (T6-02). |
| 2.3 | Purchasing quantities for 6/12/18 ch | **Checked clean (arithmetic); finding (scope)** | `purch.py`: 45 lines, 0 mismatches against the FIT sets; placements 149/226/304 [CAD-verified]. No spares and no off-board items: T6-03. |
| 2.4 | Off-BOM items (trim caps, standoffs, screws, nuts, feet, J11 mating cable and key, SW1 shunt or switch, battery holder, XH housings and crimps, J17 mate, electrode leads, host board) | **Finding** | All absent: T6-03. |
| 3.1 | Contradictions between PDFs, Polarity-notes and placement files | **Findings** | T6-01 (strap table). T6-02 (generic KiCad fab PDF). T6-09 items 1–3 (phantom diodes, F.Fab dot, missing FIT/DNP sheet). Placement X/Y/rotation = PCB (Y negated); all parts on the top side; refs = FIT sets [CAD-verified]. The Y1 "pin 1 bottom-left as drawn" and U4/U5/U7 "rotated 180°" statements match the PCB [CAD-verified]. |
| 3.2 | Zip copies equal committed files; manifest hashes match | **Checked clean** [CAD-verified] | `hashes.py`: every `source_sha256`, `cam_files`, `assembly_files` and `archives` entry matches under the stated CRLF→LF convention. All 10 zip members are byte-identical to the LF-folded committed files. The committed working-tree files are CRLF and the git blobs LF, so the convention is needed. Coverage gap: T6-09 item 8. |
| 3.3 | Hand-solder trap: F1 | **Documented; process gap** | Bourns: "Hand soldering is not recommended" [DS-verified]. The notes say hot air or hotplate [CAD-verified]. Fit F1 before J18/J19 (the notes already say J18/J19 go last). T6-08. |
| 3.3 | U1 0.5 mm pitch | **Process gap** | MSL3, ESD and finish: T6-08. Mask webs flagged in Shop-notes:30 (owned by the fab track). |
| 3.3 | Y1 leadless | **Checked clean (footprint); finding (finish)** | Extended lands [CAD-verified vs DS]. ENIG recommended (T6-08). Pin 1 = Y1_OE, 2 GND, 3 OUT, 4 VDD [CAD-verified = DS]. |
| 3.3 | J18/J19 | **Finding / gate** | T6-05. V-08 remains the gate. |
| 3.3 | Tantalum polarity | **Checked clean** | C24 pad 1 = VCAP1 (+); silk bracket present; rotation −90 matches the drawing [CAD-verified]. |
| 3.3 | MSL / bake | **Finding** | T6-08. |
| 3.3 | ESD | **Finding** | T6-08. |
| Premise | "163 parts" | **Discrepancy noted** | 163 = 155 BOM refs + 8 TP pads, not purchasable placements (149/77/78). T6-09 item 9. |
| Premise | Refdes / values in the checklist | **Checked** | R80–R84, R99/R100, R50/R52, F1, U1, Y1, J11, SW1, J18/J19, VCAP1/VCAP3 all exist with the stated roles. The VCAP3 ≈ 6.9 V premise comes from E2E user data, not SBAS499C [unverified as a TI spec]. |
| Gates | V-07 / V-08 / V-09 / V-10 (brief) | **Still open** | See section 4. |

---

## 3. Per-refdes variant matrix (every reference whose fit differs between slots)

77 references differ: 72 `BASE` and the 5 slot links and straps. [CAD-verified: slot BOMs = pos files = PCB fields = schematic fields.] Parts not listed are either `ALL` (FIT on every slot) or `DNP` everywhere (R58, R72, R98).

| Refdes | Value | MPN | Variant field | Slot 1 | Slot 2 | Slot 3 |
|---|---|---|---|---|---|---|
| C9 | 430pF C0G | C0805C431F5GACTU | BASE | FIT | DNP | DNP |
| C10 | 1.5nF C0G | C0805C152J5GACTU | BASE | FIT | DNP | DNP |
| C15 | 15pF C0G (M4) | C0805C150J5GACTU | BASE | FIT | DNP | DNP |
| C22 | 4.7uF 25V | C0805C475K3RACTU | BASE | FIT | DNP | DNP |
| C43 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| C44 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| C45 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| C46 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| C47 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| C48 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| C70 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| C71 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| C91 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| C93 | 100nF 50V | C0805C104K5RACTU | BASE | FIT | DNP | DNP |
| D9 | BAV199 | BAV199,215 | BASE | FIT | DNP | DNP |
| D10 | SS14 | SS14-E3/61T | BASE | FIT | DNP | DNP |
| D15 | BAT54 | BAT54,215 | BASE | FIT | DNP | DNP |
| D16 | BAV199 | BAV199,215 | BASE | FIT | DNP | DNP |
| F1 | 200mA_HOLD | MF-MSMF020/33X-2 | BASE | FIT | DNP | DNP |
| J9 | TOUCHPROOF | 8R003661901F | BASE | FIT | DNP | DNP |
| J10 | TOUCHPROOF | 8R003661901F | BASE | FIT | DNP | DNP |
| J11 | MCU_3V3_IO_ONLY | 61301421121 | BASE | FIT | DNP | DNP |
| J12 | BATTERY_6AA | B2B-XH-A(LF)(SN) | BASE | FIT | DNP | DNP |
| J17 | MARKER_BENCH_ONLY | B2B-XH-A(LF)(SN) | BASE | FIT | DNP | DNP |
| R17 | 100k | RT0805BRD07100KL | BASE | FIT | DNP | DNP |
| R18 | 100k | RT0805BRD07100KL | BASE | FIT | DNP | DNP |
| R20 | 1M | RC0805FR-071ML | BASE | FIT | DNP | DNP |
| R21 | 499k | RC0805FR-07499KL | BASE | FIT | DNP | DNP |
| R22 | 499k | RC0805FR-07499KL | BASE | FIT | DNP | DNP |
| R30 | 2.7k | RC0805FR-072K7L | BASE | FIT | DNP | DNP |
| R31 | 10k | RC0805FR-0710KL | BASE | FIT | DNP | DNP |
| R32 | 10k | RC0805FR-0710KL | BASE | FIT | DNP | DNP |
| R33 | 10k | RC0805FR-0710KL | BASE | FIT | DNP | DNP |
| R34 | 10k | RC0805FR-0710KL | BASE | FIT | DNP | DNP |
| R35 | 10k | RC0805FR-0710KL | BASE | FIT | DNP | DNP |
| R41 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| R42 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| R43 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| R44 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| R45 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| R46 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| R47 | 33R | RC0805FR-0733RL | BASE | FIT | DNP | DNP |
| R48 | 33R | RC0805FR-0733RL | BASE | FIT | DNP | DNP |
| R49 | 10k | RC0805FR-0710KL | BASE | FIT | DNP | DNP |
| R51 | 1k | RC0805FR-071KL | BASE | FIT | DNP | DNP |
| R56 | 100k | RC0805FR-07100KL | BASE | FIT | DNP | DNP |
| R57 | 100k | RC0805FR-07100KL | BASE | FIT | DNP | DNP |
| R70 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| R71 | 100k | RC0805FR-07100KL | BASE | FIT | DNP | DNP |
| R74 | 47k | RC0805FR-0747KL | BASE | FIT | DNP | DNP |
| R75 | 47k | RC0805FR-0747KL | BASE | FIT | DNP | DNP |
| **R80** | 0R link (CS1) | RC0805JR-070RL | SLOT1 | **FIT** | DNP | DNP |
| **R81** | 0R link (CS2) | RC0805JR-070RL | SLOT2 | DNP | **FIT** | DNP |
| **R82** | 0R link (CS3) | RC0805JR-070RL | SLOT3 | DNP | DNP | **FIT** |
| **R83** | 1k (GPIO3 strap) | RC0805FR-071KL | SLOT1,SLOT3 | **FIT** | DNP | **FIT** |
| **R84** | 1k (GPIO4 strap) | RC0805FR-071KL | SLOT2,SLOT3 | DNP | **FIT** | **FIT** |
| R89 | 2.7k | RC0805FR-072K7L | BASE | FIT | DNP | DNP |
| R90 | 10k | RC0805FR-0710KL | BASE | FIT | DNP | DNP |
| R92 | 10k | RC0805FR-0710KL | BASE | FIT | DNP | DNP |
| R95 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| R96 | 100R 1206 | RC1206FR-07100RL | BASE | FIT | DNP | DNP |
| R99 | 127k 0.1% | RT0805BRD07127KL | BASE | FIT | DNP | DNP |
| R100 | 10k 0.1% | RT0805BRD0710KL | BASE | FIT | DNP | DNP |
| R101 | 10k | RC0805FR-0710KL | BASE | FIT | DNP | DNP |
| R130 | 2.7k | RC0805FR-072K7L | BASE | FIT | DNP | DNP |
| R141 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| R142 | 100R | RC0805FR-07100RL | BASE | FIT | DNP | DNP |
| SW1 | POWER | 61300211121 | BASE | FIT | DNP | DNP |
| U3 | TPS7A2433DBVR | TPS7A2433DBVR | BASE | FIT | DNP | DNP |
| U4 | TXU0304PWR | TXU0304PWR | BASE | FIT | DNP | DNP |
| U5 | TXU0304PWR | TXU0304PWR | BASE | FIT | DNP | DNP |
| U7 | TXU0304PWR | TXU0304PWR | BASE | FIT | DNP | DNP |
| U8 | SN74LVC1G17DBVR | SN74LVC1G17DBVR | BASE | FIT | DNP | DNP |
| U10 | TPS3808G33DBVR | TPS3808G33DBVR | BASE | FIT | DNP | DNP |
| U11 | OPA376AIDBVR | OPA376AIDBVR | BASE | FIT | DNP | DNP |
| U12 | TPS3808G01DBVR | TPS3808G01DBVR | BASE | FIT | DNP | DNP |
| Y1 | 2.048MHz | SIT8008BI-33-33E-2.048000 | BASE | FIT | DNP | DNP |

Resulting slot codes [calculated from straps]: slot 1 = 01, slot 2 = 10, slot 3 = 11. These match `interface-a07.json`. Fitted counts: slot 1 = 149, slot 2 = 77, slot 3 = 78 [CAD-verified].

---

## 4. Bench-only items (cannot be closed by document review)

| Item | What to measure | Related finding |
| --- | --- | --- |
| **V-07** plug grip at 10.00 mm jack pitch | Fit 8 real touch-proof plugs side by side on a bare board and caliper the grip clearance. Shop-notes:20 confirms the 10.00 mm pitch [CAD-verified]. | — |
| **V-08** ESQ hand-solder coupon | Run it before any real board, with the actual alloy and iron. Record the temperature, dwell, insulator condition and alignment-gauge result. Samtec rates the part for leaded wave only. | T6-05, T6-03 (coupon parts not on the BOM) |
| **V-09** J11 harness keying | Prove that a rotated or offset socket cannot mate. With an unshrouded header this depends only on the pin-2 post removal. Retest with the box header. | T6-04 |
| **V-10** heights and standoff MPN | ESQ −13 engagement [calculated, assuming a 1.60 mm board (Shop-notes:7) and a 12.00 mm standoff gap]:<br>• tail below the board = 7.36 − 1.60 = 5.76 mm<br>• tail tip 6.24 mm above the lower board<br>• socket top at 11.05 mm<br>• insertion ≈ 4.81 mm, inside 3.68–6.35 mm<br>Confirm on hardware with the real standoff MPN, which is not yet chosen. Check that T491B (1.9 mm), the jacks and the bottom-side fillets (≤ 0.5 mm per the notes) clear. | T6-03 |
| Slot-code readback | Read the ADS1299 GPIO3/4 on each CS after assembly: expect 01 / 10 / 11. | T6-01 |
| VCAP1 / VCAP3 actual voltages | Measure at AVDD = 5.0 V and confirm the 1.3 V and 6.9 V figures (E2E user data). | Coverage 1.3 |
| Effective decoupling | Bench LDO stability with 1 and 3 boards stacked (DVDD about 20.5 µF calculated), and with the NCP730 substitute if it is used. | Coverage 1.3, T6-09 item 5 |
| C15 trim | Choose from 12/15/18/22 pF against the measured clock or filter target. C9 tolerance matters (T6-06). | T6-06, T6-09 item 6 |
| F1 hot-air reflow | Visual check and resistance of F1 after reflow, against the R1max of 5.0 Ω. | T6-08 |
| ESQ insulator survival and post alignment | Alignment gauge after soldering; 5 mate/unmate cycles. | T6-05 |
| Harness continuity | J11 cable pin-to-pin, SW1 lead and J12 polarity (silk "1+ 2−") before first power. | T6-03, T6-11 |
| Tantalum C24 leakage | VCAP1 settling and leakage with the real part. | Coverage 1.3 |

---

## 5. Sources (web pages used; distributor data are search snapshots, [unverified live])

- TI datasheets: https://www.ti.com/lit/ds/symlink/tps7a24.pdf, …/tps3702.pdf, …/tps3808.pdf, …/txu0304.pdf, …/opa376.pdf, …/sn74lvc1g17.pdf, …/ads1299.pdf
- KEMET spec sheets: https://search.kemet.com/component-documentation/download/specsheet/ (C0805C471F5GACTU, C0805C431F5GACTU, C0805C152J5GACTU, C0805C150J5GACTU, C0805C104K5RACTU, C0805C105K3RACTU, C0805C106K3PACTU, C0805C475K3RACTU, C1210C226K3RACTU, T491B107M006AT)
- Yageo spec sheets: https://www.yageogroup.com/component-documentation/download/specsheet/ (RT0805BRD07127KL, RT0805BRD07100KL, RC1206FR-07100RL, RC0805FR-07499RL, RC0805FR-072K7L)
- Bourns MF-MSMF: https://www.bourns.com/docs/product-datasheets/mf-msmf.pdf
- Samtec ESW/ESQ F-226: https://suddendocs.samtec.com/catalog_english/esq_th.pdf
- SiTime SiT8008: https://www.sitime.com/sites/default/files/mature-datasheets/SiT8008-datasheet.pdf ; https://lcsc.com/datasheet/lcsc_datasheet_2311020744_SiTime-SIT8008BI-33-33E-2-048000_C17524916.pdf
- JST XH: https://www.jst-mfg.com/product/pdf/eng/eXH.pdf
- P1 Technologies 36619: https://catalog.p1tec.com/dash50/36619_dash50.pdf
- Vishay SS12–SS16: https://www.vishay.com/docs/88746/ss12.pdf
- onsemi NCP730: https://www.onsemi.com/pdf/datasheet/ncp730-d.pdf
- onsemi BAV199L: https://www.onsemi.com/pdf/datasheet/bav199lt1-d.pdf ; onsemi BAT54L: https://www.onsemi.com/pdf/datasheet/bat54lt1-d.pdf
- TI E2E (user data, supporting only): https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/73/Pins-Voltage.pdf ; https://e2e.ti.com/support/data-converters-group/data-converters/f/data-converters-forum/74026/ads1298-vcap3 ; https://e2e.ti.com/support/data-converters/f/73/t/892584 ; https://e2e.ti.com/support/data-converters-group/data-converters/f/data-converters-forum/1375611/ads1299-not-reading-data-from-inx-inputs
- Distributor and listing snapshots [unverified live]:
  - https://www.digikey.de/en/products/detail/sitime/SIT8008BI-33-33E-2-048000/14632852
  - https://www.avnet.com/americas/product/samtec/esq-112-13-g-d/evolve-4341516
  - https://ichome.com/product-detail/samtec/esq-106-13-g-d
  - https://ie.rs-online.com/web/p/pcb-headers/8281538 (61301421121)
  - https://nz.rs-online.com/web/p/pcb-headers/2339506 and https://au.rs-online.com/web/p/pcb-headers/1635272 (61300211121)
  - https://www.digikey.com/en/products/detail/p1-technologies/8R003661903F/26236164
  - https://www.avnet.com/americas/product/kemet/c0805c431j5gactu/evolve-2994107/
  - https://octopart.com/part/nexperia/BAV199%2C215
  - https://octopart.com/part/vishay/SS14-E3%2F61T
  - https://azcus.digikey.com/en/products/detail/vishay-general-semiconductor-diodes-division/SS14-E3-61T/1091538
  - https://www.datasheets.com/kemet/t491b107m006at
- Blocked (Access Denied / bot wall):
  - https://assets.nexperia.com/documents/data-sheet/BAV199.pdf
  - https://assets.nexperia.com/documents/data-sheet/BAT54_SER.pdf
  - https://www.we-online.com/components/products/datasheet/61301421121.pdf
  - https://www.we-online.com/components/products/datasheet/61300211121.pdf
  - Mouser and DigiKey product pages via curl
