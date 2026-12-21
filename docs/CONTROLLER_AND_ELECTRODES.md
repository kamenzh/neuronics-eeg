> [!NOTE]
> **HISTORICAL — A0.5 CONTROLLER & ELECTRODE RECORD (2026-12-06).**
> This document records the historical 8-channel A0.5 `ESP32-P4-WIFI6-DB` / 12-pin `J11` design and initial Sino-k `SGE117DN` / P1 jack discussion. The active **A0.8 RC2 (Phase 2D)** 12-channel candidate uses the Waveshare **`ESP32-S3-Zero`** via keyed **14-pin `J11`** + `TP10` (`GPIO14` `RUN_OK`) ([`hardware-a0.8/BENCH.md`](../hardware-a0.8/BENCH.md)), and **`V-07`** (Sinelink `81000000040` / `850002-05` jack + `H88222-1.5` leads) is **`CLOSED — OWNER-CONFIRMED COMPATIBILITY`** (no independent physical measurements claimed; retain incoming inspection, straightedge mounting, tab isolation, and fit checks). Original A0.5 document is preserved verbatim below.

---
# Controller and electrodes

Kamen selected the external Waveshare **ESP32-P4-WIFI6-DB** on 2026-12-06 for Neuronic and future projects. Purchase is unconfirmed. Kamen reports owning an ESP32-WROOM and an ESP32-S3-Zero. The P4 acquires frames over SPI and the onboard ESP32-C5 provides Wi-Fi over SDIO using ESP-Hosted. [Waveshare GPIO allocation](https://docs.waveshare.com/ESP32-P4-WIFI6-DB) · [Manufacturer firmware examples](https://github.com/waveshareteam/ESP32-P4-WIFI6-DB)

At 250 samples/s/channel the ADS1299 returns 27 bytes per frame, or 6,750 bytes/s
before packet metadata. Large PSRAM is convenient, not a requirement. Acquire
into bounded internal-memory buffers; do not assume PSRAM is suitable for every
DMA allocation. Send packets from a separate task and record overruns. The MCU
receives digital samples over SPI; its built-in ADC is not used for EEG.

## Wiring contract

The A0.5 EEG-side connector has the following fixed functions. P4 GPIO assignment and cable continuity remain pending. The controller GPIOs in `hardware/interface.json` describe the historical Nano harness. P4 GPIO6 serves the C5 wake signal.

| J11 pin | EEG board function |
| --- | --- |
| 1 | Signal ground |
| 2 | Blocked key, no wire |
| 3–6 | SPI clock, MOSI, MISO and active-low chip select, respectively |
| 7–10 | DRDY, RESET, START and PWDN, respectively |
| 11 | HOST_3V3 from the controller for the host-side buffer ports only |
| 12 | IF_EN, held low until supplies and outputs are ready |

Select nine P4 GPIOs, reserving radio and other active peripherals. Verify reset levels, DRDY interrupts and the keyed cable. Route the cable away from electrode inputs.

Use SPI mode 1 and initially 1 MHz. One ideal frame takes 216 us of the 4 ms
sample period; command timing, scheduling and radio interference still need testing.
Initial target gain is 12, eight enabled channels, 250 SPS. The schematic connects
REF_FILTERED directly to all eight INxN pins: MISC1=0x00 and CHnSET.SRB2=0.
Start with internal test/shorted-input modes, bias and lead-off disabled.
Verify register readback and TI startup timing before enabling conversions.
U4/U5 provide power-off tolerant buffering with separate supply ports; keep IF_EN LOW
until supplies and GPIO states are established. Analog injection and brownout still
need physical tests. These buffers are not galvanic isolation.

## Power concept

The six-AA pack supplies the EEG board at J12. Give the controller a separately protected supply branch. Before ordering the harness, confirm the P4 board revision, permitted power entry and voltage, regulator capacity, peak load during Wi-Fi, fuse sizing and low-pack headroom. Keep the pack off the P4 headers and controller load off the EEG regulators.

All grounds are shared. Design the carrier so all controller power, ground and signals disconnect before any USB plug can mate, and a connected plug prevents docking. Account for all accessible ports. Implementation and verification remain pending.

USB is for programming/bench testing with every electrode disconnected from a
person. The future recording arrangement is battery-only and wireless with USB,
chargers and mains-connected instruments disconnected, after the final body-use
review. The current schematic is not approved for body connection.

## Electrode set

The user supplied the Sino-k product link with variant **42757052924081**.
The page lists **SGE117DN**, ten gold-plated cup electrode leadwires. Allocate
8 to CH1–CH8, 1 to REF and 1 to BIAS. These ten physical contacts require only
eight measurement channels and one ADS1299. BIAS is an output, not protective
earth; REF is the shared measurement reference, not the PCB ground connection.

Kamen identifies the instrument-end connector as a female 1.5 mm DIN 42802 touchproof socket. A0.5 specifies the P1 36619 / `8R003661901F` right-angle PCB jack at J1–J10. Check real shroud seating and neighboring plugs at the 8.20 mm pitch. The [procurement handoff](PROCUREMENT.md) records the red P1 and Sinelink alternatives and the evidence still needed. Label and verify each lead-to-channel assignment.

The linked description says “cable diameter:1.9m”; that is ambiguous and is not
used as a verified length, diameter or cable-capacitance value in calculations.

## Primary sources checked 2026-11-15

- [Sino-k supplied product](https://www.sinokmed.com/collections/ecg-cables/products/eeg-cable-10-leadwires-golden-plated-cup-electrodes?variant=42757052924081)
- [TI ADS1299 datasheet](https://www.ti.com/lit/ds/symlink/ads1299.pdf)
