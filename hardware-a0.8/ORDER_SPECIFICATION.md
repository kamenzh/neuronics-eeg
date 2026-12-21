# Neuronics EEG A0.8 RC2 — Controlled Bare-PCB Fabrication Order Specification

> **STATUS: `ORDER HOLD` / `fabrication_verdict: "NO-GO"` — DO NOT SUBMIT, UPLOAD, OR PLACE AN ORDER.**
>
> This controlled specification (`hardware-a0.8/ORDER_SPECIFICATION.md`) defines every bare-board manufacturing parameter required for any **future explicitly authorized** JLCPCB prototype fabrication order of **Neuronics A0.8 RC2** (`neuronic_a08.kicad_pcb` with native KiCad 10 `JLC04161H-7628` stackup metadata and zero copper changes). **No fabrication order, upload, or supplier contact is authorized by this document.**
>
> **Project Owner Decision & Open Release Gates (Mandatory):**
> - **V-07** (Sinelink `81000000040` / `850002-05` jack & `H88222-1.5` electrode-lead compatibility): **`CLOSED — OWNER-CONFIRMED COMPATIBILITY`** (retaining mandatory incoming inspection, jack mounting, soldering, floating-tab isolation, and assembled-board fit verification; **no claim of independent physical measurements**).
> - **Required evidence for any future release keeping `ORDER HOLD` / `NO-GO` in force:**
>   1. **V-08** — Samtec ESQ (`J18`/`J19`) exact part/lot geometry and solder-process confirmation, unforced 36-contact dry insertion, assembly, soldering, tail alignment, and 5-mate continuity qualification
>   2. **V-09 / USB-01** — Controller power, ground, and signal full disconnect plus two-way mechanical USB-exclusion interlock
>   3. **V-10** — Mechanical stack alignment, local installed gap/standoff/stud fit, and alignment fixture verification
>   4. **Production-file CAM approval** — Written JLCPCB `Confirm Production File` approval and actual production-data verification covering stackup `JLC04161H-7628`, `94.00 × 100.00 mm` outline, `16` floating plated slots, tented-via retention, the conditional `T3`/`T2` finished-hole tolerance disposition, all `8` primary same-net CAM items, the separate additional local CAM review sites (`N-1`, `N-2`, `P1-C3b`, `P1-C4`, `P1-C5`, `P1-D1`, `P1-D2`), and the single class-level same-net near-contact sweep
>   5. **P-03 / P-05 / P-09** — Power-path, reverse-current, and rail-collapse bench qualification (battery operation remains held)
>   6. **GB-004 clean-commit provenance & held-archive preservation** — Preserve the held review archive and its SHA-256 hash untouched (`hardware-a0.8/tools/check_fab_a08.py` intentionally enforces `ORDER HOLD`, `Electrodes stay off people`, and `fabrication_verdict == "NO-GO"`). Never strip hold text from the held archive to reuse its validation. Any future separately authorized supplier fabrication package requires an export from a clean committed Git revision (`check_fab_a08.py` `13/13` PASS on the held baseline, exact raw `pcb_exact_sha256` verification against the archived PCB, full reviewed project manifest binding including interface/mechanics/tooling/libraries, its own package hash, and an explicitly reviewed, allowlisted delta).
> - **Safety boundary:** Bare PCB is for **instrumented bench evaluation with dummy signals only**. **Electrodes stay off people** (no galvanic isolation).

---

**Source limits.** [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) list ±0.05 mm under press-fit holes. Request equivalent control for these **soldered** connectors. Availability, price and the selected finished-hole range require a written reply. Do not select press-fit assembly. See the [Samtec layout](https://suddendocs.samtec.com/prints/esq-sdt.pdf) and [JST XH layout](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf#page=2). Nominal layouts alone cannot establish fit. Log lot, gauges, uncertainty, selected range and actual fit for incoming inspection. Use a separate representative coupon for any pre-order fit evidence. Production sample acceptance can only occur after fabrication.

## 1. Authoritative Fabrication Order Parameters (JLCPCB Web Form & Production Notes)

| Parameter | Required Order Selection | KiCad `.gbrjob` Representation | Evidence Basis |
| --- | --- | --- | --- |
| **Base Material** | FR-4 (`NP-155F` mid-Tg core, `7628` prepreg) | `Material: "FR4 7628"` / `"FR4 NP-155F"` | `[JLCPCB Primary Doc]` |
| **Copper Layers** | **4 Layers** (`F.Cu / In1.Cu / In2.Cu / B.Cu`) | `LayerNumber: 4` | `[Repository-Verified]` |
| **Board Dimensions** | **`94.00 × 100.00 mm`** (Edge_Cuts profile centerline; confirm final outline and pricing tier directly — no pricing tier is guaranteed) | `Size: {X: 94.05, Y: 100.05}` *(stroked extent incl. `0.05 mm` Edge_Cuts stroke — fabricate to `94.00 × 100.00 mm` centerline; do not shrink CAD outline)* | `[Gerber-Measured]` |
| **PCB Thickness** | **`1.60 mm` nominal** (`±10%` → `1.44–1.76 mm`) | `BoardThickness: 1.6` *(stackup geometric sum: `1.5862 mm` Cu+dielectric, `1.6062 mm` incl. `2 × 0.01 mm` mask)* | `[JLCPCB Primary Doc]` |
| **Layer Stackup Code** | **`JLC04161H-7628`** *(verify in `Confirm Production File`)* | **Not representable as code name in `.gbrjob`** (individual layer thicknesses match exactly) | `[JLCPCB Primary Doc]` |
| **Outer Copper Weight** | **`1 oz` (`0.035 mm` finished)** on `F.Cu` and `B.Cu` | `F.Cu: 0.035`, `B.Cu: 0.035` | `[JLCPCB Primary Doc]` |
| **Inner Copper Weight** | **`0.5 oz` (`0.0152 mm` finished / `0.0175 mm` raw foil)** on `In1.Cu` and `In2.Cu` | `In1.Cu: 0.0152`, `In2.Cu: 0.0152` | `[JLCPCB Primary Doc]` |
| **Surface Finish** | **`ENIG-RoHS` (`1 µin` / `0.025 µm` Au over Ni)** | `Finish: "ENIG"` *(standard Ucamco enum; `1 µin` & `RoHS` cannot be encoded by KiCad 10)* | `[JLCPCB Primary Doc]` |
| **Solder Mask Color** | **Green** LPI (`1:1` / `0 mm` expansion; `≥ 0.10 mm` green web rule) | `Color: "Green"`, `Thickness: 0.01` | `[JLCPCB Primary Doc]` |
| **Silkscreen (Legend)** | **White** (Top & Bottom) | `Color: "White"` | `[Repository-Verified]` |
| **Via Covering** | **`Tented`** (both sides — **MANDATORY**; **`Plugged` PROHIBITED**; do NOT accept `Untented` without engineering review) | **Not enforced in `.gbrjob`** (`F_Mask`/`B_Mask` have `0` via openings; `.kicad_pcb` has `(tenting (front yes) (back yes))`, `(plugging (front no) (back no))`) | `[Gerber-Measured]` |
| **Impedance Control Coupon** | **Not required** (2.048 MHz clock / 1 MHz SPI); select `JLC04161H-7628` layer stackup | `dielectric_constraints no` (preserves `εr`/`tan δ` in `.kicad_pcb`, avoids false `ImpedanceControlled: true` & Windows locale-comma formatting in `.gbrjob`) | `[Repository-Verified]` |
| **Deliverable / Panel** | Single PCB design (no panelization), bare board only (no stencil, no PCBA) | — | `[Repository-Verified]` |
| **Production File Review** | **`Confirm Production File = YES`** (mandatory hold before etch) | — | `[Mandatory Gate]` |
| **Mark on PCB** | **Remove Order Number** where offered (never over pads or mask openings) | — | `[Repository-Verified]` |

Primary fabricator references:
- JLCPCB PCB Capabilities: `https://jlcpcb.com/capabilities/pcb-capabilities`
- JLCPCB Controlled Impedance / Stackup (`JLC04161H-7628`): `https://jlcpcb.com/impedance`

---

## 2. Exact `JLC04161H-7628` Physical Layer Stackup

| # | Layer / Medium | Function | Material | Nominal Thickness (mm) | $\varepsilon_r$ ($D_k$) | $\tan\delta$ ($D_f$) | Notes |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| 1 | `F.SilkS` | Top Legend | White ink | — | — | — | Min stroke `0.15 mm`, min text height `1.00 mm` |
| 2 | `F.Mask` | Top Solder Mask | Green LPI | `0.0100` *(KiCad nom.)* | `3.8` *(JLC calc)* | — | JLC calc: `C2 = 0.6 mil (0.0152 mm)` over trace, `C1 = 1.2 mil` over substrate |
| 3 | **`F.Cu` (L1)** | Top Signal | Electroplated Cu (`1 oz`) | **`0.0350`** | — | — | Outer `1 oz` finished; min track `0.15 mm` |
| 4 | `dielectric 1` | Prepreg L1–L2 | FR-4 `7628 × 1` | **`0.2104`** | **`4.4`** | `~0.02` | Single-ply `7628` prepreg |
| 5 | **`In1.Cu` (L2)** | **Solid Ground Plane** | Cu foil (`0.5 oz` fin.) | **`0.0152`** | — | — | **ZERO tracks/cuts (`0` tracks, `99.74%` main GND sheet)**; raw foil `0.0175 mm` |
| 6 | `dielectric 2` | Core L2–L3 | FR-4 `NP-155F` (mid-Tg) | **`1.0650`** | **`4.6`** | `~0.02` | `Tg ≥ 150–155 °C`; ~`1.10 mm` clad core incl. inner Cu |
| 7 | **`In2.Cu` (L3)** | Routing + GND Pour | Cu foil (`0.5 oz` fin.) | **`0.0152`** | — | — | `530` tracks + GND pour; raw foil `0.0175 mm` |
| 8 | `dielectric 3` | Prepreg L3–L4 | FR-4 `7628 × 1` | **`0.2104`** | **`4.4`** | `~0.02` | Single-ply `7628` prepreg |
| 9 | **`B.Cu` (L4)** | Bottom Signal | Electroplated Cu (`1 oz`) | **`0.0350`** | — | — | Outer `1 oz` finished |
| 10 | `B.Mask` | Bottom Solder Mask | Green LPI | `0.0100` *(KiCad nom.)* | `3.8` *(JLC calc)* | — | Green LDI `1:1` (`0 mm` expansion) |
| 11 | `B.SilkS` | Bottom Legend | White ink | — | — | — | Min stroke `0.15 mm`, min text height `1.00 mm` |
| **Σ** | **Total** | — | — | **`1.5862` bare / `1.6062` w/ mask** | — | — | **Nominal order thickness: `1.60 mm ±10%` (`1.44–1.76 mm`)** |

---

## 3. Drill, Plated Slot, Tolerance & Registration Contract

All drill sizes in `neuronic_a08-PTH.drl` and `neuronic_a08-NPTH.drl` are **finished** diameters sharing one absolute Gerber origin (`y_drl = -y_kicad`). Standard JLCPCB PTH hole size tolerance is **`+0.13 / -0.08 mm`** and hole position tolerance is **`±0.075 mm`**; JLCPCB also lists an optional **`±0.05 mm`** finished-hole tolerance for selected circular holes (`0.55–2.0 mm` on eligible multilayer ENIG boards) when requested by explicit production remark and accepted by the fabricator.

| File | Tool / Type | Nominal Finished Size (mm) | Qty | Components / Pin Function / Purpose | Required Finished Envelope & CAM Rule |
| --- | --- | --- | ---: | --- | --- |
| `PTH.drl` | `T1` Round PTH | `Ø0.30` | `489` | Vias (`Ø0.50–0.60 mm` pads; `23×` at `0.100 mm` min radial ring) | **Tented both sides** (`0` mask openings); **Plugged PROHIBITED** (`103` plotted drill locations / `104` conservative CAD polygon screen and `240` plotted rings `< 0.35 mm` to mask); do NOT convert to untented without engineering review (`0.1700 mm` `B.Mask` `R106.2` / `0.1701 mm` `F.Mask` `R115.1` drill-to-mask, `0.020 mm` ring-to-mask); verify `0.100 mm` annular rings intact |
| `PTH.drl` | **`T2` Round PTH** | **`Ø1.00`** | **`4`** | **JST XH `B2B-XH-A` (`2.50 mm` pitch, 2-pos vertical): `J12` battery input (`1: VBAT_RAW`, `2: GND`) & `J17` bench-only marker input (`1: MARK_IN`, `2: GND`)** | Keep nominal `1.00 mm` drill (JST XH 2-circuit top-entry layout `https://www.jst-mfg.com/product/pdf/eng/eXH.pdf#page=2` specifies `1.00 ±0.05 mm`). **Subject to Conditional Selected-Hole Tolerance Contract (§3.1):** request `±0.05 mm` finished (`0.95–1.05 mm`); standard `+0.13 / -0.08 mm` (`0.92–1.13 mm`) fallback requires explicit engineering disposition & dry-fit before etch approval. `≥ 0.35 mm` annular ring. *(Mis-mating control G-012: see §3.2.)* |
| `PTH.drl` | **`T3` Round PTH** | **`Ø1.02`** | **`36`** | **`J18` (`24`), `J19` (`12`) Samtec `ESQ-112-13-G-D` / `ESQ-106-13-G-D` (`2.54 mm` grid)** | Keep nominal `1.02 mm` drill (Samtec recommends `1.02 mm` / `0.040"` finished hole on `https://suddendocs.samtec.com/prints/esq-sdt.pdf`). Exact `2.54 mm` grid; do NOT round drill tool down below `1.02 mm` nominal. **Subject to Conditional Selected-Hole Tolerance Contract (§3.1):** request `±0.05 mm` finished (`0.97–1.07 mm`); standard `+0.13 / -0.08 mm` (`0.94–1.15 mm`) fallback requires explicit engineering disposition & fit verification before etch approval (**no silent minimum-bore threshold**). |
| `PTH.drl` | `T4` Round PTH | `Ø1.10` | `16` | `J11` (`14`), `SW1` (`2`) | Standard `+0.13 / -0.08 mm` (`1.02–1.23 mm`); min PTH ring `0.300 mm` (`J11.1`) |
| `PTH.drl` | `T5` Round PTH | `Ø2.10` | `8` | `J1–J6, J9, J10` Sinelink `81000000040` signal pins (`X = 67.026 mm`) | **`≥ 2.00 mm` finished min** (`2.02–2.23 mm` under `+0.13 / -0.08 mm`); `0.50 mm` ring |
| `PTH.drl` | **`T5` Oblong `G85` Plated Slot** | **`4.20 × 2.10`** (`L/W = 2.00`) | **`16`** | **`J1–J6, J9, J10` floating mechanical mounting tabs (`X = 56.866 mm`)** | **CRITICAL: KEEP PLATED (PTH) AND RETAIN FLOATING `5.00 × 2.90 mm` COPPER PADS (`0.400 mm` ring) ON `F.Cu` AND `B.Cu`!** Do NOT convert to NPTH or strip unconnected pads. Finished min **`≥ 4.10 × 2.00 mm`**. Maintain signal-to-slot registration **`±0.15 mm` per axis** (`dx = 10.160 mm`, `dy = ±2.540 mm`). |
| `NPTH.drl` | `T1` Round NPTH | `Ø3.20` | `4` | `H1–H4` M3 keyed stack mounting holes (`0` NPTH slots) | Exact KiCad centers `(61, 54)`, `(140, 54)`, `(140, 146)`, `(63, 146) mm` (asymmetric front keying `61` vs `63 mm`) |

### 3.1 Conditional Finished-Hole Tolerance Decision for Selected Circular Holes (`T3` and `T2`)

One consistent conditional contract governs the `36× T3 (Ø1.02 mm)` Samtec ESQ holes (`J18`/`J19`) and `4× T2 (Ø1.00 mm)` JST XH holes (`J12`/`J17`):

1. **Primary Request (`±0.05 mm` Selected Circular Holes):** Keep nominal CAD finished diameters (`T3 = Ø1.02 mm`, `T2 = Ø1.00 mm`) and request JLCPCB's tighter **`±0.05 mm`** finished-hole tolerance for these `40` circular ENIG holes (`T3 = 0.97–1.07 mm`, `T2 = 0.95–1.05 mm`) if available and affordable. This tighter finished-hole tolerance must be explicitly accepted in writing by the fabricator in `Confirm Production File`. **This tolerance request is strictly for soldered through-hole connectors and does NOT convert `J18`/`J19` or `J12`/`J17` into press-fit assemblies.** Do NOT round `T3` down below `1.02 mm` nominal or `T2` down below `1.00 mm` nominal.
2. **Conditional Fallback (Standard `+0.13 / -0.08 mm` — No Silent Minimum-Bore Cut-Off):** If the tighter `±0.05 mm` process is unavailable, unaffordable, or declined by the fabricator, **do NOT silently fall back to standard tolerance (`T3 = 0.94–1.15 mm`, `T2 = 0.92–1.13 mm`) and do NOT apply any informal or unverified minimum-bore cut-off.** Accepting standard tolerance requires an **explicit written engineering disposition before etch approval**, recorded identically across this order specification, `Shop-notes.txt`, the mechanical screen, and incoming inspection.
3. **Mandatory Vendor & Physical Fit Evidence (Both Paths):** Because Samtec's `0.025"` (0.635 mm, rounded to 0.64 mm) square post is a reference dimension whose nominal `0.898 mm at 0.635 mm, 0.905 mm at 0.64 mm` diagonal does not guarantee maximum corner width, resolve actual lot pin-corner geometry and soldering process directly with Samtec (noting `https://suddendocs.samtec.com/prints/esq-sdt.pdf` recommends `Ø1.02 mm` finished hole). Incoming inspection and `V-08` require **unforced dry insertion of all 36 `J18`/`J19` contacts**, dry-fit verification of `J12`/`J17`, connector seating verification, and `V-08` coupon evidence. If tighter tolerance is unavailable and lot/fit confirmation fails, hold fabrication and revisit the footprint drill specification before proceeding.

### 3.2 `J12` vs `J17` Identical-Connector Mis-Mating Control (`G-012`)

`J12` (`BATTERY_6AA`: pin 1 `VBAT_RAW`, pin 2 `GND`) and `J17` (`MARKER_BENCH_ONLY`: pin 1 `MARK_IN`, pin 2 `GND`) both use the identical 2-position `2.50 mm` JST XH `B2B-XH-A` header (`T2 = Ø1.00 mm`), so a battery power plug can physically mate with the marker input. Before any purchasing, assembly, or bench power step:
- Explicitly label and identify `J12` on the board/fixture as battery power (`VBAT_RAW` / `GND`).
- Block `J17` (`MARK_IN` / `GND`) with a removable physical blank during initial qualification and keep `J17` unconnected.
- Cross-check all controlled notes against pin functions, MPN (`B2B-XH-A`), and the actual mating cable harnesses before any order.

---

## 4. Mandatory `Confirm Production File` Approval Checklist (Before Etch Release)

When any future explicitly authorized upload reaches JLCPCB's `Confirm Production File` preview, obtain written fabricator disposition AND compare the fabricator's returned production files against every item below before approving etch:

1. **Outline, Stackup & Solid `In1.Cu`:** Confirmed **`94.00 × 100.00 mm`** milled centerline (not `94.05 × 100.05 mm`), **`JLC04161H-7628`** (`0.035 / 0.2104 / 0.0152 / 1.065 / 0.0152 / 0.2104 / 0.035 mm`), **`1.60 mm ±10%`**, **`ENIG-RoHS` (`1 µin`)**, **Green** LPI mask, **White** legend, and **`In1.Cu`** 100% continuous GND plane with zero added tracks or cuts.
2. **All 16 Floating Plated Slots (`X = 56.866 mm`):** All 16 remain in the **plated (PTH)** drill/milling file (`4.20 × 2.10 mm` nominal, `≥ 4.10 × 2.00 mm` finished, `±0.15 mm` per-axis signal-to-slot registration) with intact floating `5.00 × 2.90 mm` copper pads on `F.Cu` and `B.Cu` (none moved to NPTH, none stripped).
3. **All 489 Vias Tented:** Confirm **`0` via openings** added to `F_Mask` or `B_Mask`, confirm **NOT** switched to `Plugged` (prohibited by `103` plotted drill locations / `104` conservative CAD polygon screen and `240` plotted rings `< 0.35 mm` to mask), confirm **NOT** switched to `Untented` without engineering review, and confirm intact `0.100 mm` radial rings on the `23` `Ø0.50/0.30 mm` vias.
4. **Green Solder Mask Webs:** Confirm intact dams `≥ 0.200 mm` at `U1` (TQFP-64) and `U13` (TSSOP-8), `≥ 0.250 mm` at `U4/U5/U7/U14/U17`, and `0.500 mm` at `Y1` (2520).
5. **Selected Circular Hole Tolerance (`T3 = Ø1.02 mm`, `T2 = Ø1.00 mm`):** Confirm written acceptance of the requested `±0.05 mm` finished-hole tolerance (`T3 = 0.97–1.07 mm`, `T2 = 0.95–1.05 mm`) with nominal tools un-shrunk, OR hold etch until an explicit written engineering disposition records standard `+0.13 / -0.08 mm` fallback and lot/fit verification per §3.1 (no silent minimum-bore threshold).
6. **Eight Primary Same-Net CAM Confirmation Features (Frozen Copper Retained):** Confirm written disposition (**accept as-is** OR **benign same-net solid fill/bridge ONLY** — zero pad/track shaving, zero solder-mask expansion, zero different-net alteration, zero removal of essential interconnects) for:
   - `P1-A1`: `In2.Cu` (`0.5 oz`) `PG_LOCAL` — `25 µm × 770 µm` parallel slit at KiCad `(92.68, 123.29) mm` (preserve `≥ 0.20 mm` clearance to `J19.11`/`J19.12`; do not thin traces).
   - `P1-A3`: `B.Cu` (`1 oz`) `DVDD_3V3` — `45 µm × 478 µm` enclosed slit beside `U16.5` at `(112.47, 108.44) mm` (same-net fill on `B.Cu` ONLY; **zero `U16.5` `B.Mask` change**; review whole junction alongside `N-2`).
   - `P1-A4`: `F.Cu` (`1 oz`) `VREFP` *(protected analog net)* — `75 µm × 1,100 µm` parallel trench beside `C29.1` at `(99.41, 109.11) mm` (**zero `C29.1` `F.Mask` change, zero track thinning**).
   - `P1-A5`: `F.Cu` (`1 oz`) `PG_LOCAL` — `0 µm` tangent kiss / `27 µm` (`29 × 141 µm`) enclosed acute sliver at `(108.51, 133.12) mm` (confirm accept or benign same-net fill).
   - `P1-C1`: `F.Cu` & `B.Cu` (`1 oz`) `GND` (`In1`/`In2` solid GND) — `0.52 µm` circular via-pad kiss at `(115.09, 116.70) mm` (**do NOT shave via pads**).
   - `P1-C2`: **All 4L `AVDD_5V` *(protected power net)*** — `2.08 µm` circular via-pad kiss at `(113.03, 75.20) mm` (**PRESERVE BOTH VIAS `482715b0` at `(113.00, 75.50)` AND `629f4705` at `(113.05, 74.90)` — retain both paths. Removing 482715b0 would leave a subsequent failure of 629f4705 able to isolate D19.2 from both bleeds** Do NOT shave pads on any layer; confirm `F.Cu`/`B.Cu` accept/merge and `In1.Cu`/`In2.Cu` NFP handling without cutting `In1.Cu` GND plane; review alongside `N-1`).
   - `P1-C3a`: **`F.Cu` ONLY (`1 oz`) `GND`** (`B.Cu`, `In1.Cu`, `In2.Cu` already merged) — `2.08 µm` circular via-pad kiss at `(99.03, 103.80) mm` (**do NOT shave `F.Cu` pads**).
   - `PWDN_POCKET`: `In2.Cu` (`0.5 oz`) `ADS_PWDN_N` — enclosed acute pocket (`~32 µm` dia, `~2,600–2,665 µm²`, `13.6°`) at `(124.31, 109.38) mm` (confirm accept or same-net solid fill).
   *(Confirm `R145 / ADC_CLK` open exterior junctions `F.Cu (116.75, 103.85) mm` and `B.Cu (116.32, 104.35) mm` — zero enclosed voids — remain untouched.)*
7. **Additional Local CAM Review Sites (Separate From the 8 Primary Items):** Verify written disposition and actual production-file copper/mask integrity for all seven additional local CAM sites:
   - `N-1`: `F.Cu` (`1 oz`) `AVDD_5V` *(protected net)* — via `629f4705` to `D19.2` `50 µm` gap at `(113.375, 74.90) mm`; review explicitly alongside `P1-C2` (preserve both vias, `D19.2` pad/mask, no pad shaving).
   - `N-2`: `B.Cu` (`1 oz`) `DVDD_3V3` — `U16.5` and via `5bd64039` junction near `(112.10, 108.14) mm`; unioned copper bridges the nominal `30 µm` center gap while flanking clear regions remain — review the entire junction alongside `P1-A3` without treating the center as a freestanding slit (no `U16.5` `B.Mask` change, no pad shaving).
   - `P1-C3b`: `F.Cu` & `B.Cu` (`1 oz` external; `In1`/`In2` already covered) `GND` — `~40 µm` (`40.3 µm`) uncovered centerline via-to-via gap at `(98.55, 103.80) mm`; preserve `GND` via pads without shaving.
   - `P1-C4`: `F.Cu` & `B.Cu` (`1 oz` external; `In1`/`In2` already covered) `GND` — `~33 µm` (`32.6 µm`) uncovered centerline via-to-via gap at `(105.53, 88.86) mm`; preserve `GND` via pads without shaving.
   - `P1-C5`: **All 4L** `AVDD_5V` *(protected net)* — `~58 µm` (`57.7 µm`) uncovered centerline via-to-via gap at `(113.43, 78.05) mm`; preserve `AVDD_5V` pads without shaving and preserve solid `In1.Cu` GND plane (confirm inner NFP handling).
   - `P1-D1`: `F.Cu` & `B.Cu` (`1 oz`) `AVDD_5V` *(protected net)* — local enclosed same-net acute triangles at `F.Cu (96.53, 119.70) mm` and `B.Cu (96.93, 119.55) mm`; confirm accept or benign same-net fill while preserving `AVDD_5V` power-path cross section.
   - `P1-D2`: `F.Cu` (`1 oz`) `AVDD_5V` *(protected net)* — local enclosed same-net trapezoid (`~236 × 136 µm`) beside `C31.1` at `(96.79, 106.97) mm`; confirm accept or benign same-net fill while preserving `C31.1` `F.Mask` opening and `AVDD_5V` power-path cross section.
8. **Single Class-Level Same-Net Near-Contact Sweep Question:** Submit **one** class-level CAM question covering all remaining same-net near contacts on the board (do not open a separate issue for each primitive pair). Require written confirmation that CAM handles the class strictly by accept-as-is or benign same-net merge/fill with **zero pad shaving, zero track thinning, zero different-net encroachment, zero solder-mask modification, and zero removal of essential interconnects**. Close only upon written supplier disposition AND inspection of the actual returned production files. If an actual CAM rejection ever requires a local CAD correction, stop and open a new isolated candidate with an explicit protected-copper exception (where applicable), rerun cut and connectivity checks, and review the exact plot delta.
