# A0.7 routed net tables

**9248e4ffb870bda6a9f56426a7d55086bb69d47c** [CAD-verified]. KiCad 10.0.7 pcbnew geometry, compared by net to an independent extraction. All 115 net-name groups including unassigned matched pad/segment/via counts and routed length within 0.01 mm. There are 1,351 segments, 243 vias and 510 pads. Every via barrel spans F.Cu through B.Cu. Actual layer attachments below reflect touching same-net tracks or filled ground copper, which differ from physical barrel span. Unused footprints appear in the CAD geometry even when DNP in a slot BOM.

Minimum clearances are planar Euclidean edge-to-edge between copper polygons in the saved design. Nearest non-GND unlike net is a geometric neighbor, including power, signal or an isolated pad. It need not switch. The board does not have a specified field-solved mutual capacitance. F.Cu references In1.Cu, In2.Cu references In1.Cu and B.Cu has nearest candidate In2.Cu. Where that plane is absent, In1.Cu may give a farther return. Gaps are projected lengths of track centerlines outside filled GND, including local antipads. A gap does not by itself break DC connectivity. The column shows total/max single contiguous projected gap for each routing layer. Segment geometry and via positions follow the summary.

## All nets [CAD-verified]

| Net | Pads | Segments | Layer length and width, mm | Via attachments | Nearest unlike non-GND copper, mm | Nearest plane gap total/max, mm |
| --- | ---: | ---: | --- | --- | --- | --- |
| Unassigned | 20 | 0 | — | — | — | — |
| ADS_CLK | 5 | 23 | F.Cu 9.84 @ 0.20, In2.Cu 39.93 @ 0.20, B.Cu 41.41 @ 0.20 | F.Cu/B.Cu ×3, F.Cu/In2.Cu ×1, In2.Cu/B.Cu ×1 | 0.200 to ADS_RESET_N via U1.37 and U1.36, F.Cu (106.3250, 101.9000) | B.Cu→In2.Cu 12.00/3.94, F.Cu→In1.Cu 2.20/0.55, In2.Cu→In1.Cu 1.10/0.55 |
| ADS_CS1_N | 4 | 18 | F.Cu 17.71 @ 0.20, In2.Cu 43.17 @ 0.20, B.Cu 7.75 @ 0.20 | F.Cu/B.Cu ×1, F.Cu/In2.Cu/B.Cu ×1 | 0.202 to VBAT via via1243 and seg1114, In2.Cu (109.8450, 103.4780) | B.Cu→In2.Cu 3.03/0.99, F.Cu→In1.Cu 2.20/1.10, In2.Cu→In1.Cu 1.65/1.10 |
| ADS_CS2_N | 4 | 32 | F.Cu 36.26 @ 0.20, In2.Cu 19.10 @ 0.20, B.Cu 11.43 @ 0.20 | F.Cu/B.Cu ×4, F.Cu/In2.Cu ×1 | 0.202 to ADS_CS3_N via via1274 and seg528, In2.Cu (115.3912, 130.3096) | B.Cu→In2.Cu 6.53/2.68, F.Cu→In1.Cu 4.47/1.10, In2.Cu→In1.Cu 1.69/1.10 |
| ADS_CS3_N | 4 | 19 | F.Cu 7.36 @ 0.20, In2.Cu 39.91 @ 0.20, B.Cu 8.27 @ 0.20 | F.Cu/In2.Cu ×1, F.Cu/In2.Cu/B.Cu ×1, In2.Cu/B.Cu ×1 | 0.202 to ADS_CS2_N via seg528 and via1274, In2.Cu (115.5929, 130.3096) | B.Cu→In2.Cu 6.76/5.46, F.Cu→In1.Cu 2.24/1.10, In2.Cu→In1.Cu 2.82/1.10 |
| ADS_CS_LOCAL_N | 5 | 26 | F.Cu 19.47 @ 0.20, In2.Cu 6.27 @ 0.20, B.Cu 20.45 @ 0.20 | F.Cu/B.Cu ×3, F.Cu/In2.Cu ×1, In2.Cu/B.Cu ×1 | 0.200 to ADS_START via U1.39 and U1.38, F.Cu (106.3250, 100.9000) | B.Cu→In2.Cu 2.65/0.60, F.Cu→In1.Cu 2.47/0.78, In2.Cu→In1.Cu 1.10/0.55 |
| ADS_DOUT | 2 | 6 | F.Cu 3.46 @ 0.20, B.Cu 4.55 @ 0.20 | F.Cu/B.Cu ×2 | 0.200 to GPIO1_MARK via U1.43 and U1.42, F.Cu (106.3250, 98.9000) | B.Cu→In2.Cu 1.58/1.03, F.Cu→In1.Cu 1.12/0.55 |
| ADS_DRDY_N | 4 | 23 | F.Cu 9.99 @ 0.20, B.Cu 57.67 @ 0.20 | F.Cu/B.Cu ×5 | 0.200 to GPIO4_SLOT via U1.47 and U1.46, F.Cu (106.3250, 96.9000) | B.Cu→In2.Cu 13.40/2.93, F.Cu→In1.Cu 3.64/0.85 |
| ADS_PWDN_N | 4 | 21 | F.Cu 9.92 @ 0.20, In2.Cu 41.67 @ 0.20, B.Cu 29.71 @ 0.20 | F.Cu/B.Cu ×1, F.Cu/In2.Cu/B.Cu ×2 | 0.200 to SPI_MOSI via U1.35 and U1.34, F.Cu (106.3250, 102.9000) | B.Cu→In2.Cu 13.15/2.96, F.Cu→In1.Cu 1.65/0.55, In2.Cu→In1.Cu 1.14/0.55 |
| ADS_RESET_N | 4 | 29 | F.Cu 29.70 @ 0.15/0.20, In2.Cu 39.96 @ 0.20, B.Cu 3.06 @ 0.20 | F.Cu/B.Cu ×1, F.Cu/In2.Cu ×1, In2.Cu/B.Cu ×1 | 0.200 to ADS_PWDN_N via U1.36 and U1.35, F.Cu (106.3250, 102.4000) | B.Cu→In2.Cu 3.06/1.56, F.Cu→In1.Cu 5.34/1.42, In2.Cu→In1.Cu 3.32/1.10 |
| ADS_START | 4 | 31 | F.Cu 11.90 @ 0.15/0.20, In2.Cu 8.32 @ 0.20, B.Cu 63.06 @ 0.20 | F.Cu/B.Cu ×5, F.Cu/In2.Cu/B.Cu ×1, In2.Cu/B.Cu ×3 | 0.200 to ADS_CLK via U1.38 and U1.37, F.Cu (106.3250, 101.4000) | B.Cu→In2.Cu 25.93/5.17, F.Cu→In1.Cu 5.51/1.19, In2.Cu→In1.Cu 2.25/0.55 |
| AVDD_5V | 35 | 127 | F.Cu 227.11 @ 0.15/0.25, In2.Cu 0.80 @ 0.25, B.Cu 50.90 @ 0.25 | F.Cu/B.Cu ×8, F.Cu/In2.Cu/B.Cu ×2 | 0.200 to REF_MOD via U1.4 and U1.5, F.Cu (95.0000, 97.9000) | B.Cu→In2.Cu 17.43/5.60, F.Cu→In1.Cu 9.94/1.35, In2.Cu→In1.Cu 0.80/0.80 |
| BIASINV | 4 | 12 | F.Cu 16.15 @ 0.20 | — | 0.200 to unconnected-(U1-BIASREF-Pad60) via U1.61 and U1.60, F.Cu (97.9000, 93.6750) | F.Cu→In1.Cu 0.00/0.00 |
| BIASINV_OPT | 2 | 8 | F.Cu 2.13 @ 0.20, In2.Cu 39.91 @ 0.20 | F.Cu/In2.Cu ×1 | 0.206 to BIASOUT via seg1488 and via616, In2.Cu (94.9136, 94.1477) | F.Cu→In1.Cu 0.55/0.55, In2.Cu→In1.Cu 1.65/1.10 |
| BIASOUT | 4 | 14 | F.Cu 37.42 @ 0.20, B.Cu 5.01 @ 0.20 | F.Cu/B.Cu ×2 | 0.200 to unconnected-(U1-RESERVED-Pad64) via U1.63 and U1.64, F.Cu (96.6000, 93.6750) | B.Cu→In2.Cu 1.67/0.57, F.Cu→In1.Cu 1.10/0.55 |
| BIAS_LIMIT_MID | 2 | 1 | F.Cu 2.18 @ 0.20 | — | 0.800 to BIASOUT via R21.2 and R21.1, F.Cu (74.6000, 65.4500) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_ADS_CS1_N | 2 | 3 | F.Cu 2.97 @ 0.20 | — | 0.250 to SPI_MISO via U4.11 and U4.10, F.Cu (120.5000, 95.8000) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_ADS_CS2_N | 2 | 3 | F.Cu 2.35 @ 0.20 | — | 0.223 to DVDD_3V3 via R141.1 and seg215, F.Cu (118.4000, 129.0500) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_ADS_CS3_N | 2 | 2 | F.Cu 2.74 @ 0.20 | — | 0.223 to DVDD_3V3 via R142.1 and seg215, F.Cu (118.4000, 126.8500) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_ADS_PWDN_N | 2 | 3 | F.Cu 2.97 @ 0.20 | — | 0.223 to DVDD_3V3 via R46.1 and seg258, F.Cu (118.4000, 109.8500) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_ADS_RESET_N | 2 | 3 | F.Cu 2.85 @ 0.20 | — | 0.223 to DVDD_3V3 via R44.1 and seg258, F.Cu (118.4000, 114.2500) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_ADS_START | 2 | 2 | F.Cu 2.25 @ 0.20 | — | 0.223 to DVDD_3V3 via R45.1 and seg258, F.Cu (118.4000, 112.0500) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_HOST_ADS_DRDY_N | 2 | 1 | F.Cu 2.93 @ 0.20 | — | 0.250 to HOST_ADS_PWDN_N via U5.5 and U5.4, F.Cu (127.5000, 110.5500) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_HOST_SPI_MISO | 2 | 1 | F.Cu 2.93 @ 0.20 | — | 0.250 to HOST_ADS_CS1_N via U4.5 and U4.4, F.Cu (127.5000, 95.5500) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_SPI_MOSI | 2 | 2 | F.Cu 2.25 @ 0.20 | — | 0.250 to BUF_ADS_CS1_N via U4.12 and U4.11, F.Cu (120.5000, 96.4500) | F.Cu→In1.Cu 0.00/0.00 |
| BUF_SPI_SCLK | 2 | 3 | F.Cu 2.85 @ 0.20 | — | 0.223 to DVDD_3V3 via U4.13 and seg212, F.Cu (121.8457, 97.4707) | F.Cu→In1.Cu 0.00/0.00 |
| CLKSEL | 3 | 12 | F.Cu 5.85 @ 0.20, B.Cu 10.92 @ 0.20 | F.Cu/B.Cu ×3 | 0.238 to DVDD_3V3 via R72.1 and via307, F.Cu (107.7000, 87.4684) | B.Cu→In2.Cu 2.23/0.55, F.Cu→In1.Cu 1.73/0.55 |
| CONTACT_1 | 2 | 1 | F.Cu 3.06 @ 0.20 | — | 0.800 to INPUT_RMID_1 via R1.1 and R1.2, F.Cu (70.6000, 124.5500) | F.Cu→In1.Cu 1.97/1.97 |
| CONTACT_2 | 2 | 1 | F.Cu 3.06 @ 0.20 | — | 0.800 to INPUT_RMID_2 via R3.1 and R3.2, F.Cu (70.6000, 114.5500) | F.Cu→In1.Cu 1.97/1.97 |
| CONTACT_3 | 2 | 1 | F.Cu 3.06 @ 0.20 | — | 0.800 to INPUT_RMID_3 via R5.1 and R5.2, F.Cu (70.6000, 104.5500) | F.Cu→In1.Cu 1.97/1.97 |
| CONTACT_4 | 2 | 1 | F.Cu 3.06 @ 0.20 | — | 0.800 to INPUT_RMID_4 via R7.1 and R7.2, F.Cu (70.6000, 94.5500) | F.Cu→In1.Cu 1.97/1.97 |
| CONTACT_5 | 2 | 1 | F.Cu 3.06 @ 0.20 | — | 0.800 to INPUT_RMID_5 via R9.1 and R9.2, F.Cu (70.6000, 84.5500) | F.Cu→In1.Cu 1.97/1.97 |
| CONTACT_6 | 2 | 1 | F.Cu 3.06 @ 0.20 | — | 0.800 to INPUT_RMID_6 via R11.1 and R11.2, F.Cu (70.6000, 74.5500) | F.Cu→In1.Cu 1.97/1.97 |
| CONTACT_BIAS | 2 | 1 | F.Cu 3.06 @ 0.20 | — | 0.800 to BIAS_LIMIT_MID via R22.2 and R22.1, F.Cu (70.6000, 65.4500) | F.Cu→In1.Cu 1.97/1.97 |
| CONTACT_REF | 2 | 1 | F.Cu 3.06 @ 0.20 | — | 0.800 to INPUT_RMID_REF via R17.1 and R17.2, F.Cu (70.6000, 134.5500) | F.Cu→In1.Cu 1.97/1.97 |
| DVDD_3V3 | 38 | 111 | F.Cu 230.33 @ 0.15/0.20/0.25, In2.Cu 36.10 @ 0.25 | F.Cu/In2.Cu ×3 | 0.200 to ADS_DRDY_N via U1.48 and U1.47, F.Cu (106.3250, 96.4000) | F.Cu→In1.Cu 2.39/1.05, In2.Cu→In1.Cu 4.95/1.10 |
| EEG1 | 4 | 8 | F.Cu 32.44 @ 0.20 | — | 0.200 to REF_MOD via U1.16 and U1.15, F.Cu (93.6750, 103.6000) | F.Cu→In1.Cu 0.00/0.00 |
| EEG2 | 4 | 19 | F.Cu 23.95 @ 0.20, In2.Cu 5.62 @ 0.20 | F.Cu/In2.Cu ×2 | 0.200 to REF_MOD via U1.14 and U1.13, F.Cu (93.6750, 102.6000) | F.Cu→In1.Cu 1.14/0.55, In2.Cu→In1.Cu 1.10/0.55 |
| EEG3 | 4 | 14 | F.Cu 19.57 @ 0.15/0.20, B.Cu 5.78 @ 0.20 | F.Cu/B.Cu ×2 | 0.200 to REF_MOD via U1.12 and U1.11, F.Cu (93.6750, 101.6000) | B.Cu→In2.Cu 1.12/0.55, F.Cu→In1.Cu 1.15/0.55 |
| EEG4 | 4 | 19 | F.Cu 17.76 @ 0.20, In2.Cu 5.50 @ 0.20, B.Cu 4.81 @ 0.20 | F.Cu/B.Cu ×1, F.Cu/In2.Cu ×1, In2.Cu/B.Cu ×1 | 0.200 to REF_MOD via U1.10 and U1.9, F.Cu (93.6750, 100.6000) | B.Cu→In2.Cu 1.10/0.55, F.Cu→In1.Cu 1.14/0.55, In2.Cu→In1.Cu 1.11/0.55 |
| EEG5 | 4 | 18 | F.Cu 31.59 @ 0.20 | — | 0.200 to REF_MOD via U1.8 and U1.7, F.Cu (93.6750, 99.6000) | F.Cu→In1.Cu 0.00/0.00 |
| EEG6 | 4 | 9 | F.Cu 34.05 @ 0.20 | — | 0.200 to REF_MOD via U1.6 and U1.5, F.Cu (93.6750, 98.6000) | F.Cu→In1.Cu 0.00/0.00 |
| GND | 119 | 109 | F.Cu 128.76 @ 0.15/0.25 | F.Cu/In1.Cu/In2.Cu ×95 | — | — |
| GPIO1_MARK | 3 | 16 | F.Cu 22.89 @ 0.15/0.20, In2.Cu 10.12 @ 0.20, B.Cu 5.82 @ 0.20 | F.Cu/B.Cu ×2, F.Cu/In2.Cu ×2 | 0.200 to ADS_DOUT via U1.42 and U1.43, F.Cu (105.0000, 99.1000) | B.Cu→In2.Cu 3.95/2.81, F.Cu→In1.Cu 3.31/1.06, In2.Cu→In1.Cu 1.10/0.55 |
| GPIO2_PG | 2 | 9 | F.Cu 4.41 @ 0.15/0.20, B.Cu 32.77 @ 0.20 | F.Cu/B.Cu ×2 | 0.200 to ADS_DOUT via U1.44 and U1.43, F.Cu (106.3250, 98.4000) | B.Cu→In2.Cu 1.10/0.55, F.Cu→In1.Cu 1.10/0.55 |
| GPIO3_SLOT | 3 | 22 | F.Cu 16.53 @ 0.20, In2.Cu 8.80 @ 0.20, B.Cu 9.86 @ 0.20 | F.Cu/B.Cu ×2, F.Cu/In2.Cu ×1, F.Cu/In2.Cu/B.Cu ×1, In2.Cu/B.Cu ×2 | 0.200 to GPIO2_PG via U1.45 and U1.44, F.Cu (106.3250, 97.9000) | B.Cu→In2.Cu 6.63/2.37, F.Cu→In1.Cu 2.56/1.05, In2.Cu→In1.Cu 2.25/0.55 |
| GPIO4_SLOT | 3 | 16 | F.Cu 6.83 @ 0.20, In2.Cu 22.40 @ 0.20, B.Cu 5.85 @ 0.20 | F.Cu/B.Cu ×1, F.Cu/In2.Cu ×1, In2.Cu/B.Cu ×1 | 0.200 to GPIO3_SLOT via U1.46 and U1.45, F.Cu (106.3250, 97.4000) | B.Cu→In2.Cu 5.09/3.66, F.Cu→In1.Cu 1.79/0.73, In2.Cu→In1.Cu 1.14/0.55 |
| HOST_3V3 | 10 | 27 | F.Cu 58.35 @ 0.25 | — | 0.202 to HOST_ADS_CS1_N via U4.1 and seg402, F.Cu (126.1250, 98.0500) | F.Cu→In1.Cu 1.10/1.10 |
| HOST_ADS_CS1_N | 3 | 12 | F.Cu 30.77 @ 0.20, B.Cu 14.12 @ 0.20 | F.Cu/B.Cu ×1 | 0.202 to HOST_3V3 via seg402 and U4.1, F.Cu (125.9226, 98.0500) | B.Cu→In2.Cu 1.65/1.10, F.Cu→In1.Cu 1.65/1.10 |
| HOST_ADS_CS2_N | 3 | 12 | F.Cu 6.31 @ 0.20, In2.Cu 17.48 @ 0.20 | F.Cu/In2.Cu ×1 | 0.236 to HOST_ADS_CS3_N via seg492 and U7.3, F.Cu (127.7378, 127.9878) | F.Cu→In1.Cu 1.30/0.65, In2.Cu→In1.Cu 1.68/1.10 |
| HOST_ADS_CS3_N | 3 | 13 | F.Cu 4.39 @ 0.20, In2.Cu 23.43 @ 0.20, B.Cu 5.69 @ 0.20 | F.Cu/B.Cu ×1, F.Cu/In2.Cu/B.Cu ×1 | 0.236 to HOST_ADS_CS2_N via U7.3 and seg492, F.Cu (127.5707, 127.8207) | B.Cu→In2.Cu 1.14/0.55, F.Cu→In1.Cu 1.10/0.55, In2.Cu→In1.Cu 1.99/1.10 |
| HOST_ADS_DRDY_N | 2 | 4 | F.Cu 1.94 @ 0.20, In2.Cu 7.02 @ 0.20 | F.Cu/In2.Cu ×1 | 0.202 to HOST_ADS_RESET_N via via374 and seg418, F.Cu (131.8879, 108.4019) | F.Cu→In1.Cu 0.55/0.55, In2.Cu→In1.Cu 1.68/1.10 |
| HOST_ADS_PWDN_N | 2 | 6 | F.Cu 1.43 @ 0.20, B.Cu 16.91 @ 0.20 | F.Cu/B.Cu ×1 | 0.250 to HOST_ADS_START via U5.4 and U5.3, F.Cu (127.5000, 111.2000) | B.Cu→In2.Cu 3.34/0.99, F.Cu→In1.Cu 0.60/0.35 |
| HOST_ADS_RESET_N | 2 | 10 | F.Cu 18.90 @ 0.20 | — | 0.202 to HOST_ADS_DRDY_N via seg418 and via374, F.Cu (131.7448, 108.2588) | F.Cu→In1.Cu 1.10/1.10 |
| HOST_ADS_START | 2 | 6 | F.Cu 1.33 @ 0.20, B.Cu 13.74 @ 0.20 | F.Cu/B.Cu ×1 | 0.250 to HOST_ADS_RESET_N via U5.3 and U5.2, F.Cu (127.5000, 111.8500) | B.Cu→In2.Cu 2.35/1.10, F.Cu→In1.Cu 0.55/0.55 |
| HOST_SPI_MISO | 2 | 3 | F.Cu 7.96 @ 0.20 | — | 0.207 to HOST_SPI_SCLK via R47.2 and seg377, F.Cu (131.3500, 94.6500) | F.Cu→In1.Cu 1.10/1.10 |
| HOST_SPI_MOSI | 2 | 7 | F.Cu 1.55 @ 0.20, B.Cu 12.41 @ 0.20 | F.Cu/B.Cu ×1 | 0.202 to HOST_ADS_CS1_N via U4.3 and seg402, F.Cu (126.1250, 96.7500) | B.Cu→In2.Cu 3.38/1.00, F.Cu→In1.Cu 0.55/0.55 |
| HOST_SPI_SCLK | 2 | 10 | F.Cu 15.42 @ 0.20 | — | 0.202 to HOST_ADS_CS1_N via U4.2 and seg402, F.Cu (126.1250, 97.4000) | F.Cu→In1.Cu 1.10/1.10 |
| IF_EN | 5 | 21 | F.Cu 28.78 @ 0.20, In2.Cu 39.99 @ 0.20 | F.Cu/In2.Cu ×2 | 0.206 to HOST_3V3 via seg480 and J11.11, In2.Cu (136.9167, 109.7517) | F.Cu→In1.Cu 1.10/0.55, In2.Cu→In1.Cu 2.20/1.10 |
| INPUT_RMID_1 | 2 | 1 | F.Cu 2.18 @ 0.20 | — | 0.800 to EEG1 via R2.1 and R2.2, F.Cu (74.6000, 124.5500) | F.Cu→In1.Cu 0.00/0.00 |
| INPUT_RMID_2 | 2 | 1 | F.Cu 2.18 @ 0.20 | — | 0.800 to CONTACT_2 via R3.2 and R3.1, F.Cu (71.4000, 114.5500) | F.Cu→In1.Cu 0.00/0.00 |
| INPUT_RMID_3 | 2 | 1 | F.Cu 2.18 @ 0.20 | — | 0.800 to CONTACT_3 via R5.2 and R5.1, F.Cu (71.4000, 104.5500) | F.Cu→In1.Cu 0.00/0.00 |
| INPUT_RMID_4 | 2 | 1 | F.Cu 2.18 @ 0.20 | — | 0.800 to CONTACT_4 via R7.2 and R7.1, F.Cu (71.4000, 94.5500) | F.Cu→In1.Cu 0.00/0.00 |
| INPUT_RMID_5 | 2 | 1 | F.Cu 2.18 @ 0.20 | — | 0.800 to EEG5 via R10.1 and R10.2, F.Cu (74.6000, 84.5500) | F.Cu→In1.Cu 0.00/0.00 |
| INPUT_RMID_6 | 2 | 1 | F.Cu 2.18 @ 0.20 | — | 0.800 to CONTACT_6 via R11.2 and R11.1, F.Cu (71.4000, 74.5500) | F.Cu→In1.Cu 0.00/0.00 |
| INPUT_RMID_REF | 2 | 1 | F.Cu 2.18 @ 0.20 | — | 0.275 to AVDD_5V via R18.1 and seg913, F.Cu (74.6000, 134.5500) | F.Cu→In1.Cu 0.00/0.00 |
| MARK | 3 | 31 | F.Cu 57.06 @ 0.20, B.Cu 45.71 @ 0.15/0.20 | F.Cu/B.Cu ×9 | 0.206 to ADS_CS2_N via J18.12 and seg1252, F.Cu (114.5429, 146.5792) | B.Cu→In2.Cu 23.45/4.10, F.Cu→In1.Cu 5.50/1.10 |
| MARK_IN | 3 | 12 | F.Cu 7.22 @ 0.20, In2.Cu 5.38 @ 0.20, B.Cu 7.21 @ 0.20 | F.Cu/B.Cu ×1, F.Cu/In2.Cu/B.Cu ×1 | 0.247 to MARK_SCHMITT via R74.2 and seg322, F.Cu (96.6500, 60.7000) | B.Cu→In2.Cu 1.10/0.55, F.Cu→In1.Cu 1.10/0.55, In2.Cu→In1.Cu 1.82/1.25 |
| MARK_OUT | 2 | 3 | F.Cu 2.23 @ 0.20 | — | 0.538 to DVDD_3V3 via U8.4 and seg282, F.Cu (102.2561, 62.1939) | F.Cu→In1.Cu 0.00/0.00 |
| MARK_PU | 2 | 7 | F.Cu 7.39 @ 0.20, In2.Cu 7.29 @ 0.20 | F.Cu/In2.Cu ×2 | 0.246 to DVDD_3V3 via seg681 and D15.1, F.Cu (95.9300, 56.1200) | F.Cu→In1.Cu 1.10/0.55, In2.Cu→In1.Cu 1.10/0.55 |
| MARK_SCHMITT | 3 | 9 | F.Cu 15.46 @ 0.20 | — | 0.247 to MARK_PU via seg322 and R74.1, F.Cu (94.8250, 60.4526) | F.Cu→In1.Cu 0.00/0.00 |
| PG_LOCAL | 6 | 38 | F.Cu 37.12 @ 0.20, B.Cu 29.33 @ 0.20 | F.Cu/B.Cu ×6 | 0.202 to DVDD_3V3 via U9.6 and seg269, F.Cu (106.7561, 129.7939) | B.Cu→In2.Cu 13.22/2.95, F.Cu→In1.Cu 4.09/0.76 |
| REF_BUF | 5 | 18 | F.Cu 27.58 @ 0.20, In2.Cu 11.48 @ 0.20, B.Cu 20.32 @ 0.20 | F.Cu/B.Cu ×1, F.Cu/In2.Cu ×1 | 0.203 to EEG2 via seg586 and C2.1, F.Cu (88.6206, 109.7956) | B.Cu→In2.Cu 2.87/1.22, F.Cu→In1.Cu 1.10/0.55, In2.Cu→In1.Cu 1.65/1.10 |
| REF_BUF_DRV | 3 | 8 | F.Cu 4.01 @ 0.20, In2.Cu 2.51 @ 0.20 | F.Cu/In2.Cu ×2 | 0.208 to AVDD_5V via via650 and U11.5, F.Cu (96.7473, 134.5580) | F.Cu→In1.Cu 1.77/0.43, In2.Cu→In1.Cu 1.14/0.55 |
| REF_FILTERED | 6 | 11 | F.Cu 26.57 @ 0.20 | — | 0.237 to AVDD_5V via R18.2 and seg921, F.Cu (76.1750, 135.7000) | F.Cu→In1.Cu 0.00/0.00 |
| REF_MOD | 8 | 15 | F.Cu 21.91 @ 0.15/0.20 | — | 0.200 to AVDD_5V via U1.5 and U1.4, F.Cu (93.6750, 98.1000) | F.Cu→In1.Cu 0.00/0.00 |
| SPI_MISO | 3 | 12 | F.Cu 2.98 @ 0.20, In2.Cu 52.40 @ 0.20, B.Cu 14.07 @ 0.20 | F.Cu/B.Cu ×1, F.Cu/In2.Cu/B.Cu ×1 | 0.240 to SPI_MOSI via seg1298 and seg1365, In2.Cu (120.8982, 139.2849) | B.Cu→In2.Cu 6.23/2.64, F.Cu→In1.Cu 1.10/0.55, In2.Cu→In1.Cu 1.65/1.10 |
| SPI_MOSI | 4 | 56 | F.Cu 41.21 @ 0.20, In2.Cu 9.25 @ 0.20, B.Cu 49.71 @ 0.20 | F.Cu/B.Cu ×6, F.Cu/In2.Cu ×1, In2.Cu/B.Cu ×3 | 0.200 to ADS_PWDN_N via U1.34 and U1.35, F.Cu (105.0000, 103.1000) | B.Cu→In2.Cu 27.37/3.39, F.Cu→In1.Cu 3.89/0.55, In2.Cu→In1.Cu 2.24/0.55 |
| SPI_SCLK | 4 | 53 | F.Cu 29.79 @ 0.15/0.20, In2.Cu 35.69 @ 0.20, B.Cu 55.66 @ 0.20 | F.Cu/B.Cu ×4, F.Cu/In2.Cu ×3, F.Cu/In2.Cu/B.Cu ×1, In2.Cu/B.Cu ×1 | 0.200 to ADS_CS_LOCAL_N via U1.40 and U1.39, F.Cu (106.3250, 100.4000) | B.Cu→In2.Cu 6.47/1.99, F.Cu→In1.Cu 6.64/1.13, In2.Cu→In1.Cu 3.39/0.55 |
| STACK_PG | 6 | 37 | F.Cu 39.99 @ 0.20, In2.Cu 2.85 @ 0.20, B.Cu 36.03 @ 0.20 | F.Cu/B.Cu ×3, F.Cu/In2.Cu ×1, In2.Cu/B.Cu ×1 | 0.204 to DVDD_3V3 via seg1124 and R92.2, F.Cu (122.9750, 139.7044) | B.Cu→In2.Cu 20.13/2.37, F.Cu→In1.Cu 3.18/0.97, In2.Cu→In1.Cu 1.10/0.55 |
| VBAT | 11 | 40 | F.Cu 49.84 @ 0.25, In2.Cu 53.44 @ 0.25, B.Cu 15.24 @ 0.25 | F.Cu/In2.Cu ×1, F.Cu/In2.Cu/B.Cu ×1 | 0.202 to ADS_PWDN_N via J18.1 and seg758, B.Cu (103.3500, 144.3500) | B.Cu→In2.Cu 9.11/2.97, F.Cu→In1.Cu 4.41/1.10, In2.Cu→In1.Cu 1.11/0.55 |
| VBAT_DIODE | 2 | 1 | F.Cu 6.00 @ 0.25 | — | 0.844 to VBAT via SW1.1 and SW1.2, F.Cu (104.0833, 68.8500) | F.Cu→In1.Cu 1.10/1.10 |
| VBAT_FUSED | 2 | 1 | F.Cu 4.36 @ 0.25 | — | 1.500 to VBAT_DIODE via D10.2 and D10.1, F.Cu (112.7500, 67.3500) | F.Cu→In1.Cu 0.00/0.00 |
| VBAT_RAW | 2 | 3 | F.Cu 9.43 @ 0.25 | — | 3.150 to VBAT_FUSED via F1.1 and F1.2, F.Cu (122.0750, 69.4500) | F.Cu→In1.Cu 1.10/1.10 |
| VBAT_SENSE | 3 | 10 | F.Cu 7.71 @ 0.25 | — | 0.235 to SPI_MOSI via R99.2 and seg1326, F.Cu (114.1000, 130.4250) | F.Cu→In1.Cu 0.00/0.00 |
| VCAP1 | 2 | 3 | F.Cu 6.95 @ 0.15 | — | 0.200 to unconnected-(U1-NC-Pad27) via U1.28 and U1.27, F.Cu (101.6000, 105.0000) | F.Cu→In1.Cu 0.00/0.00 |
| VCAP2 | 2 | 3 | F.Cu 3.57 @ 0.15 | — | 0.200 to unconnected-(U1-NC-Pad29) via U1.30 and U1.29, F.Cu (102.6000, 105.0000) | F.Cu→In1.Cu 0.00/0.00 |
| VCAP3 | 3 | 4 | F.Cu 5.62 @ 0.15 | — | 0.200 to AVDD_5V via U1.55 and U1.54, F.Cu (100.9000, 93.6750) | F.Cu→In1.Cu 0.00/0.00 |
| VCAP4 | 2 | 4 | F.Cu 5.55 @ 0.15 | — | 0.200 to unconnected-(U1-NC-Pad27) via U1.26 and U1.27, F.Cu (100.9000, 105.0000) | F.Cu→In1.Cu 0.00/0.00 |
| VREFP | 5 | 16 | F.Cu 23.79 @ 0.15/0.20 | — | 0.275 to VCAP4 via C29.1 and seg1590, F.Cu (100.6000, 107.3000) | F.Cu→In1.Cu 0.00/0.00 |
| Y1_OE | 3 | 14 | F.Cu 6.52 @ 0.15/0.20, In2.Cu 2.18 @ 0.20, B.Cu 9.01 @ 0.20 | F.Cu/B.Cu ×2, F.Cu/In2.Cu ×2 | 0.230 to PG_LOCAL via via1000 and via980, F.Cu (116.6203, 134.4902) | B.Cu→In2.Cu 4.53/2.28, F.Cu→In1.Cu 2.84/0.55, In2.Cu→In1.Cu 1.15/0.55 |
| Y1_OUT | 2 | 1 | F.Cu 2.72 @ 0.20 | — | 0.496 to DVDD_3V3 via Y1.3 and seg216, F.Cu (127.5639, 134.1439) | F.Cu→In1.Cu 0.00/0.00 |
| unconnected-(D15-NC-Pad2) | 1 | 0 | — | — | — | — |
| unconnected-(D17-NC-Pad2) | 1 | 0 | — | — | — | — |
| unconnected-(D18-NC-Pad2) | 1 | 0 | — | — | — | — |
| unconnected-(D19-NC-Pad2) | 1 | 0 | — | — | — | — |
| unconnected-(J11-Pin_2-Pad2) | 1 | 0 | — | — | — | — |
| unconnected-(U1-BIASREF-Pad60) | 1 | 0 | — | — | — | — |
| unconnected-(U1-NC-Pad27) | 1 | 0 | — | — | — | — |
| unconnected-(U1-NC-Pad29) | 1 | 0 | — | — | — | — |
| unconnected-(U1-RESERVED-Pad64) | 1 | 0 | — | — | — | — |
| unconnected-(U1-SRB1-Pad17) | 1 | 0 | — | — | — | — |
| unconnected-(U1-SRB2-Pad18) | 1 | 0 | — | — | — | — |
| unconnected-(U10-CT-Pad4) | 1 | 0 | — | — | — | — |
| unconnected-(U12-CT-Pad4) | 1 | 0 | — | — | — | — |
| unconnected-(U12-~{MR}-Pad3) | 1 | 0 | — | — | — | — |
| unconnected-(U4-NC-Pad6) | 1 | 0 | — | — | — | — |
| unconnected-(U4-NC-Pad9) | 1 | 0 | — | — | — | — |
| unconnected-(U5-NC-Pad6) | 1 | 0 | — | — | — | — |
| unconnected-(U5-NC-Pad9) | 1 | 0 | — | — | — | — |
| unconnected-(U7-A4Y-Pad5) | 1 | 0 | — | — | — | — |
| unconnected-(U7-B3Y-Pad11) | 1 | 0 | — | — | — | — |
| unconnected-(U7-NC-Pad6) | 1 | 0 | — | — | — | — |
| unconnected-(U7-NC-Pad9) | 1 | 0 | — | — | — | — |
| unconnected-(U8-NC-Pad1) | 1 | 0 | — | — | — | — |

## DC power path estimates [calculated]

The two-board analysis uses 60 mA typical and 80 mA planning peak at the base pack input. Excludes radio supply and inrush. U2 local path 28 mA base and 26 mA expansion. U3 and DVDD use 8 mA planning, host translator branch 5 mA planning. 35/17.5 µm copper nominal and Cu resistivity 1.724×10⁻⁵ Ω·mm at 20 °C. For the vendor's actual inner 15.2 µm, multiply inner-layer R and density by 1.15. R=ρL/(wt), ΔV=IR, J=I/(wt). Via wall 20 µm [assumed] has A≈π×0.30×0.020 mm² and J≈4.24 A/mm² at 80 mA. Average DC copper loss is small at these loads. IPC-2152-style assessment uses section, layer, neighboring fill and I²R. Values are neither an IPC-qualified temperature-rise curve nor a guarantee under faults or inrush. T2 has the end-to-end paths and components. Capacitor nodes carry transient/regulator and AC currents. Their steady load is approximated below.

| Power or reference net | Minimum path width mm | Through vias, effective attachments | I planning | R and drop | Peak model density |
| --- | --- | --- | --- | --- | --- |
| VBAT_RAW | 0.25 F | 0 | 80 mA base input | 18.6 mΩ J12→F1, 1.49 mV | 9.1 A/mm² |
| VBAT_FUSED | 0.25 F | 0 | 80 mA | 8.6 mΩ F1→D10, 0.69 mV | 9.1 A/mm² |
| VBAT_DIODE | 0.25 F | 0 | 80 mA | 11.8 mΩ D10→SW1, 0.94 mV | 9.1 A/mm² |
| VBAT | 0.25 F/B/In2 | 2, one F/In2/B, one F/In2 | 80 mA common or 26 mA per expansion | 309–314 mΩ base SW1→J18, 8.2 mV at 26 mA. 288–293 mΩ J18→expansion U2, 7.6 mV at 26 mA | Up to 18.3 A/mm² if all 80 mA were on one inner segment |
| AVDD_5V | 0.15 F, 0.25 distribution | 10 (8 F/B, 2 F/In2/B) | 28 mA whole base. Individual bleeds 10 mA | Max listed path ~193 mΩ to sense only. Full rail stress over that path ~5.4 mV. Each bleed's feed ~0.11–0.16 mV at its own current | ≤5.3 A/mm² allocating full load to 0.15 mm outer |
| DVDD_3V3 | 0.15 F, 0.25 to stack | 3 F/In2 | 8 mA | U3→J18 ~189 mΩ, ≤1.51 mV. U3→U8 ~257 mΩ and actual MARK current small | ≤1.83 A/mm² on inner 0.25 mm |
| HOST_3V3 | 0.25 F | 0 | 5 mA assumed distributed loading | up to ~65 mΩ J11→TXU, ≤0.33 mV | ≤0.57 A/mm² |
| GND | 0.15 F access, 0.25 F trunks, two planes | 95 F/In1/In2 plus ground PTHs | 80 mA stack return excluding host supply | Take 10 mm of 0.5 mm neck on 17.5 µm copper as sensitivity case, ~19.7 mΩ / 1.58 mV at 80 mA. Parallel continuous ground makes real DC drop lower where return is shared | 9.1 A/mm² in that neck case. 15.2 A/mm² if all 80 mA used one 0.15×0.035 mm access track |
| VBAT_SENSE | 0.25 F | 0 | ~40.5 µA divider near trip, SENSE ≤25 nA | route below 1 Ω, <0.041 mV for 40.5 µA. Divider ratio dominates | ≤0.006 A/mm² |
| VREFP | 0.15 F | 0 | µA leakage in idle reference plus dynamic conversion and protective discharge | U1 to C42 ~39 mΩ. At 1 mA sensitivity case, <0.04 mV | 0.19 A/mm² per mA |
| VCAP1–4 | 0.15 F | 0 | Internal bypass, no intentional external DC load besides leakage | 9–20 mΩ listed U1 to caps. At 1 mA sensitivity, <0.02 mV | 0.19 A/mm² per mA |
| MARK_PU / STACK_PG / PG_LOCAL / Y1_OE | See geometry | See geometry | ≤0.7 mA branch when asserted, sub-mA static | R74/R87/R92/R101 and sink drops dominate milliohm-scale copper | <0.27 A/mm² even for 0.15×0.0175 mm |

## Routed segment inventory [CAD-verified]

Coordinates in mm, IDs are positions in the KiCad track/via list. A gap max of 0 means the centerline is above the nominated plane throughout. Gap measurements include excursions inside a pad or via end and do not estimate return inductance.

<details>
<summary>All segments and projected plane coverage</summary>

| Segment | Net | Layer | Width | Length | Start | End | Reference layer | Gap total/max |
| ---: | --- | --- | ---: | ---: | --- | --- | --- | --- |
| 0 | GND | F.Cu | 0.25 | 1.1500 | (122.5500, 115.0000) | (123.7000, 115.0000) | In1.Cu | 0.000/0.000 |
| 1 | GND | F.Cu | 0.15 | 0.9000 | (100.4750, 116.2000) | (101.3750, 116.2000) | In1.Cu | 0.000/0.000 |
| 2 | GND | F.Cu | 0.25 | 1.0500 | (89.9500, 97.0000) | (91.0000, 97.0000) | In1.Cu | 0.000/0.000 |
| 3 | GND | F.Cu | 0.25 | 1.3500 | (101.2000, 139.0875) | (99.8500, 139.0875) | In1.Cu | 0.000/0.000 |
| 4 | GND | F.Cu | 0.25 | 1.0500 | (89.9500, 109.0000) | (91.0000, 109.0000) | In1.Cu | 0.000/0.000 |
| 5 | GND | F.Cu | 0.15 | 0.9000 | (95.0500, 92.2000) | (94.1500, 92.2000) | In1.Cu | 0.000/0.000 |
| 6 | GND | F.Cu | 0.25 | 1.2875 | (82.5625, 104.0500) | (81.2750, 104.0500) | In1.Cu | 0.000/0.000 |
| 7 | GND | F.Cu | 0.25 | 1.3125 | (129.1375, 79.9500) | (130.4500, 79.9500) | In1.Cu | 0.000/0.000 |
| 8 | GND | F.Cu | 0.25 | 1.1625 | (113.9125, 116.4000) | (115.0750, 116.4000) | In1.Cu | 0.000/0.000 |
| 9 | GND | F.Cu | 0.25 | 1.3750 | (115.5000, 131.6500) | (116.8750, 131.6500) | In1.Cu | 0.000/0.000 |
| 10 | GND | F.Cu | 0.25 | 1.3125 | (117.5625, 135.8000) | (116.2500, 135.8000) | In1.Cu | 0.000/0.000 |
| 11 | GND | F.Cu | 0.15 | 1.6625 | (100.2500, 105.6625) | (100.2500, 104.0000) | In1.Cu | 0.000/0.000 |
| 12 | GND | F.Cu | 0.25 | 1.3500 | (110.8000, 139.0875) | (109.4500, 139.0875) | In1.Cu | 0.000/0.000 |
| 13 | GND | F.Cu | 0.25 | 1.2875 | (82.5625, 96.0500) | (81.2750, 96.0500) | In1.Cu | 0.000/0.000 |
| 14 | GND | F.Cu | 0.25 | 1.4000 | (142.0000, 119.0000) | (140.6000, 119.0000) | In1.Cu | 0.000/0.000 |
| 15 | GND | F.Cu | 0.15 | 1.6625 | (105.6625, 99.7500) | (104.0000, 99.7500) | In1.Cu | 0.000/0.000 |
| 16 | GND | F.Cu | 0.15 | 0.9000 | (100.7500, 112.9500) | (100.7500, 113.8500) | In1.Cu | 0.000/0.000 |
| 17 | GND | F.Cu | 0.25 | 1.1000 | (91.8000, 100.2500) | (90.7000, 100.2500) | In1.Cu | 0.000/0.000 |
| 18 | GND | F.Cu | 0.25 | 0.4243 | (104.8000, 88.1500) | (104.5000, 87.8500) | In1.Cu | 0.000/0.000 |
| 19 | GND | F.Cu | 0.25 | 0.5000 | (98.4140, 88.1640) | (97.9236, 88.2615) | In1.Cu | 0.000/0.000 |
| 20 | GND | F.Cu | 0.15 | 0.9000 | (104.4500, 92.0000) | (105.3500, 92.0000) | In1.Cu | 0.000/0.000 |
| 21 | GND | F.Cu | 0.15 | 0.9000 | (110.9500, 92.5000) | (111.8500, 92.5000) | In1.Cu | 0.000/0.000 |
| 22 | GND | F.Cu | 0.25 | 1.0500 | (89.9500, 113.0000) | (91.0000, 113.0000) | In1.Cu | 0.000/0.000 |
| 23 | GND | F.Cu | 0.25 | 1.2875 | (82.5625, 108.0500) | (81.2750, 108.0500) | In1.Cu | 0.000/0.000 |
| 24 | GND | F.Cu | 0.15 | 0.9000 | (93.8000, 111.1500) | (93.8000, 112.0500) | In1.Cu | 0.000/0.000 |
| 25 | GND | F.Cu | 0.25 | 1.3875 | (121.1375, 126.3500) | (122.5250, 126.3500) | In1.Cu | 0.000/0.000 |
| 26 | GND | F.Cu | 0.15 | 1.6625 | (99.2500, 105.6625) | (99.2500, 104.0000) | In1.Cu | 0.000/0.000 |
| 27 | GND | F.Cu | 0.15 | 0.9000 | (110.9500, 86.0000) | (111.8500, 86.0000) | In1.Cu | 0.000/0.000 |
| 28 | GND | F.Cu | 0.25 | 1.1500 | (96.4500, 131.8000) | (97.6000, 131.8000) | In1.Cu | 0.000/0.000 |
| 29 | GND | F.Cu | 0.15 | 0.9000 | (109.5500, 96.2500) | (110.4500, 96.2500) | In1.Cu | 0.000/0.000 |
| 30 | GND | F.Cu | 0.25 | 1.3500 | (110.9000, 130.6875) | (109.5500, 130.6875) | In1.Cu | 0.000/0.000 |
| 31 | GND | F.Cu | 0.15 | 0.9625 | (97.2500, 94.3375) | (97.2500, 95.3000) | In1.Cu | 0.000/0.000 |
| 32 | GND | F.Cu | 0.25 | 1.3750 | (129.0000, 112.0500) | (130.3750, 112.0500) | In1.Cu | 0.000/0.000 |
| 33 | GND | F.Cu | 0.25 | 1.3125 | (94.3625, 135.0000) | (95.6750, 135.0000) | In1.Cu | 0.000/0.000 |
| 34 | GND | F.Cu | 0.15 | 1.6625 | (101.7500, 94.3375) | (101.7500, 96.0000) | In1.Cu | 0.000/0.000 |
| 35 | GND | F.Cu | 0.25 | 1.3500 | (118.0000, 139.0875) | (116.6500, 139.0875) | In1.Cu | 0.000/0.000 |
| 36 | GND | F.Cu | 0.25 | 1.1625 | (113.9125, 121.2000) | (115.0750, 121.2000) | In1.Cu | 0.000/0.000 |
| 37 | GND | F.Cu | 0.25 | 1.3500 | (113.2000, 139.0875) | (111.8500, 139.0875) | In1.Cu | 0.000/0.000 |
| 38 | GND | F.Cu | 0.25 | 1.2750 | (114.0000, 77.0500) | (112.7250, 77.0500) | In1.Cu | 0.000/0.000 |
| 39 | GND | F.Cu | 0.25 | 0.4999 | (99.0500, 90.1000) | (99.5119, 89.9087) | In1.Cu | 0.000/0.000 |
| 40 | GND | F.Cu | 0.25 | 1.3500 | (103.6000, 139.0875) | (102.2500, 139.0875) | In1.Cu | 0.000/0.000 |
| 41 | GND | F.Cu | 0.25 | 1.2875 | (82.5625, 134.0500) | (81.2750, 134.0500) | In1.Cu | 0.000/0.000 |
| 42 | GND | F.Cu | 0.25 | 1.3750 | (89.9500, 105.0000) | (89.9500, 103.6250) | In1.Cu | 0.000/0.000 |
| 43 | GND | F.Cu | 0.25 | 0.8500 | (96.1000, 109.3500) | (96.1000, 108.5000) | In1.Cu | 0.000/0.000 |
| 44 | GND | F.Cu | 0.15 | 1.6625 | (105.6625, 103.7500) | (104.0000, 103.7500) | In1.Cu | 0.000/0.000 |
| 45 | GND | F.Cu | 0.15 | 0.9000 | (107.1500, 106.7000) | (108.0500, 106.7000) | In1.Cu | 0.000/0.000 |
| 46 | GND | F.Cu | 0.25 | 1.3500 | (134.5000, 79.0875) | (133.1500, 79.0875) | In1.Cu | 0.000/0.000 |
| 47 | GND | F.Cu | 0.15 | 0.9000 | (110.9500, 89.0000) | (111.8500, 89.0000) | In1.Cu | 0.000/0.000 |
| 48 | GND | F.Cu | 0.25 | 0.8750 | (89.9500, 101.0000) | (89.9500, 101.8750) | In1.Cu | 0.000/0.000 |
| 49 | GND | F.Cu | 0.25 | 1.2125 | (108.8625, 79.0000) | (107.6500, 79.0000) | In1.Cu | 0.000/0.000 |
| 50 | GND | F.Cu | 0.25 | 1.1500 | (122.5500, 131.4000) | (123.7000, 131.4000) | In1.Cu | 0.000/0.000 |
| 51 | GND | F.Cu | 0.25 | 0.5000 | (104.0000, 115.1400) | (104.4157, 115.4178) | In1.Cu | 0.000/0.000 |
| 52 | GND | F.Cu | 0.25 | 1.3500 | (115.6000, 139.0875) | (114.2500, 139.0875) | In1.Cu | 0.000/0.000 |
| 53 | GND | F.Cu | 0.15 | 1.6812 | (99.7500, 94.3375) | (99.5000, 96.0000) | In1.Cu | 0.000/0.000 |
| 54 | GND | F.Cu | 0.15 | 0.9000 | (98.1500, 109.7500) | (98.1500, 110.6500) | In1.Cu | 0.000/0.000 |
| 55 | GND | F.Cu | 0.25 | 1.3750 | (103.6000, 60.5500) | (104.9750, 60.5500) | In1.Cu | 0.000/0.000 |
| 56 | GND | F.Cu | 0.25 | 1.3875 | (126.8625, 127.0000) | (125.4750, 127.0000) | In1.Cu | 0.000/0.000 |
| 57 | GND | F.Cu | 0.25 | 1.2875 | (82.5625, 112.0500) | (81.2750, 112.0500) | In1.Cu | 0.000/0.000 |
| 58 | GND | F.Cu | 0.25 | 1.3750 | (124.0000, 77.0500) | (122.6250, 77.0500) | In1.Cu | 0.000/0.000 |
| 59 | GND | F.Cu | 0.25 | 1.1625 | (131.9125, 116.0000) | (133.0750, 116.0000) | In1.Cu | 0.000/0.000 |
| 60 | GND | F.Cu | 0.15 | 0.9000 | (104.5000, 88.1500) | (105.4000, 88.1500) | In1.Cu | 0.000/0.000 |
| 61 | GND | F.Cu | 0.25 | 1.3875 | (126.8625, 109.0500) | (125.4750, 109.0500) | In1.Cu | 0.000/0.000 |
| 62 | GND | F.Cu | 0.15 | 1.1125 | (97.7500, 105.6625) | (97.7500, 104.5500) | In1.Cu | 0.000/0.000 |
| 63 | GND | F.Cu | 0.15 | 0.9000 | (104.0000, 114.2400) | (104.0000, 115.1400) | In1.Cu | 0.000/0.000 |
| 64 | GND | F.Cu | 0.15 | 0.8994 | (99.0500, 88.8000) | (98.4140, 88.1640) | In1.Cu | 0.000/0.000 |
| 65 | GND | F.Cu | 0.25 | 1.2500 | (116.5000, 83.1125) | (115.2500, 83.1125) | In1.Cu | 0.000/0.000 |
| 66 | GND | F.Cu | 0.25 | 1.3125 | (103.8625, 131.0000) | (102.5500, 131.0000) | In1.Cu | 0.000/0.000 |
| 67 | GND | F.Cu | 0.25 | 1.0607 | (90.7000, 100.2500) | (89.9500, 101.0000) | In1.Cu | 0.000/0.000 |
| 68 | GND | F.Cu | 0.25 | 1.3125 | (111.1625, 135.8000) | (109.8500, 135.8000) | In1.Cu | 0.000/0.000 |
| 69 | GND | F.Cu | 0.25 | 1.0500 | (89.9500, 137.6000) | (91.0000, 137.6000) | In1.Cu | 0.000/0.000 |
| 70 | GND | F.Cu | 0.25 | 1.2750 | (106.0000, 77.0500) | (104.7250, 77.0500) | In1.Cu | 0.000/0.000 |
| 71 | GND | F.Cu | 0.25 | 1.0500 | (89.9500, 135.0000) | (91.0000, 135.0000) | In1.Cu | 0.000/0.000 |
| 72 | GND | F.Cu | 0.15 | 1.6812 | (103.7500, 105.6625) | (103.5000, 104.0000) | In1.Cu | 0.000/0.000 |
| 73 | GND | F.Cu | 0.25 | 1.1500 | (105.9500, 127.6000) | (107.1000, 127.6000) | In1.Cu | 0.000/0.000 |
| 74 | GND | F.Cu | 0.25 | 1.0500 | (89.9500, 93.0000) | (91.0000, 93.0000) | In1.Cu | 0.000/0.000 |
| 75 | GND | F.Cu | 0.25 | 1.3875 | (84.5625, 62.0500) | (83.1750, 62.0500) | In1.Cu | 0.000/0.000 |
| 76 | GND | F.Cu | 0.25 | 1.3125 | (126.8625, 79.0000) | (125.5500, 79.0000) | In1.Cu | 0.000/0.000 |
| 77 | GND | F.Cu | 0.25 | 1.1500 | (122.5500, 100.0000) | (123.7000, 100.0000) | In1.Cu | 0.000/0.000 |
| 78 | GND | F.Cu | 0.15 | 0.7778 | (97.7500, 104.5500) | (98.3000, 104.0000) | In1.Cu | 0.000/0.000 |
| 79 | GND | F.Cu | 0.25 | 1.3500 | (108.4000, 139.0875) | (107.0500, 139.0875) | In1.Cu | 0.000/0.000 |
| 80 | GND | F.Cu | 0.25 | 1.2125 | (111.1375, 79.9500) | (112.3500, 79.9500) | In1.Cu | 0.000/0.000 |
| 81 | GND | F.Cu | 0.25 | 0.7000 | (94.9140, 90.1360) | (95.4090, 90.6310) | In1.Cu | 0.000/0.000 |
| 82 | GND | F.Cu | 0.25 | 1.2500 | (116.5000, 77.0875) | (115.2500, 77.0875) | In1.Cu | 0.000/0.000 |
| 83 | GND | F.Cu | 0.25 | 1.3750 | (129.0000, 97.0500) | (130.3750, 97.0500) | In1.Cu | 0.000/0.000 |
| 84 | GND | F.Cu | 0.25 | 0.6718 | (89.9500, 101.8750) | (89.4750, 102.3500) | In1.Cu | 0.000/0.000 |
| 85 | GND | F.Cu | 0.25 | 1.3500 | (106.0000, 139.0875) | (104.6500, 139.0875) | In1.Cu | 0.000/0.000 |
| 86 | GND | F.Cu | 0.25 | 1.3750 | (129.0000, 128.0500) | (130.3750, 128.0500) | In1.Cu | 0.000/0.000 |
| 87 | GND | F.Cu | 0.25 | 0.4243 | (104.7500, 92.0000) | (104.4500, 91.7000) | In1.Cu | 0.000/0.000 |
| 88 | GND | F.Cu | 0.15 | 1.6625 | (102.7500, 94.3375) | (102.7500, 96.0000) | In1.Cu | 0.000/0.000 |
| 89 | GND | F.Cu | 0.25 | 1.1625 | (113.9125, 123.6000) | (115.0750, 123.6000) | In1.Cu | 0.000/0.000 |
| 90 | GND | F.Cu | 0.25 | 0.5000 | (105.4000, 88.1500) | (105.3025, 88.6404) | In1.Cu | 0.000/0.000 |
| 91 | GND | F.Cu | 0.25 | 1.2500 | (107.0000, 89.0875) | (105.7500, 89.0875) | In1.Cu | 0.000/0.000 |
| 92 | GND | F.Cu | 0.25 | 1.2750 | (96.1000, 112.9500) | (94.8250, 112.9500) | In1.Cu | 0.000/0.000 |
| 93 | GND | F.Cu | 0.25 | 1.3750 | (132.0000, 79.0500) | (130.6250, 79.0500) | In1.Cu | 0.000/0.000 |
| 94 | GND | F.Cu | 0.15 | 1.0735 | (97.2500, 95.3000) | (98.2000, 95.8000) | In1.Cu | 0.000/0.000 |
| 95 | GND | F.Cu | 0.15 | 1.6625 | (103.7500, 94.3375) | (103.7500, 96.0000) | In1.Cu | 0.000/0.000 |
| 96 | GND | F.Cu | 0.25 | 1.4000 | (128.2700, 137.7000) | (129.6700, 137.7000) | In1.Cu | 0.000/0.000 |
| 97 | GND | F.Cu | 0.15 | 0.9000 | (99.0500, 91.0000) | (99.0500, 90.1000) | In1.Cu | 0.000/0.000 |
| 98 | GND | F.Cu | 0.25 | 1.2875 | (82.5625, 100.0500) | (81.2750, 100.0500) | In1.Cu | 0.000/0.000 |
| 99 | GND | F.Cu | 0.25 | 1.3750 | (123.0000, 134.4500) | (121.6250, 134.4500) | In1.Cu | 0.000/0.000 |
| 100 | GND | F.Cu | 0.15 | 1.6812 | (99.2500, 94.3375) | (99.5000, 96.0000) | In1.Cu | 0.000/0.000 |
| 101 | GND | F.Cu | 0.25 | 1.3875 | (126.8625, 125.0500) | (125.4750, 125.0500) | In1.Cu | 0.000/0.000 |
| 102 | GND | F.Cu | 0.15 | 0.8994 | (95.5500, 89.5000) | (94.9140, 90.1360) | In1.Cu | 0.000/0.000 |
| 103 | GND | F.Cu | 0.25 | 1.1625 | (132.8125, 137.5000) | (133.9750, 137.5000) | In1.Cu | 0.000/0.000 |
| 104 | GND | F.Cu | 0.25 | 1.2875 | (82.5625, 92.0500) | (81.2750, 92.0500) | In1.Cu | 0.000/0.000 |
| 105 | GND | F.Cu | 0.15 | 0.9000 | (102.9750, 108.4000) | (103.8750, 108.4000) | In1.Cu | 0.000/0.000 |
| 106 | GND | F.Cu | 0.15 | 1.6812 | (103.2500, 105.6625) | (103.5000, 104.0000) | In1.Cu | 0.000/0.000 |
| 107 | GND | F.Cu | 0.25 | 1.3125 | (99.3625, 62.4500) | (98.0500, 62.4500) | In1.Cu | 0.000/0.000 |
| 108 | GND | F.Cu | 0.25 | 1.3875 | (126.8625, 94.0500) | (125.4750, 94.0500) | In1.Cu | 0.000/0.000 |
| 204 | DVDD_3V3 | F.Cu | 0.25 | 8.5115 | (93.9977, 58.7978) | (85.4862, 58.7978) | In1.Cu | 0.000/0.000 |
| 205 | DVDD_3V3 | F.Cu | 0.25 | 1.5274 | (124.6500, 136.1800) | (125.7300, 135.1000) | In1.Cu | 0.000/0.000 |
| 206 | DVDD_3V3 | F.Cu | 0.25 | 3.6741 | (118.0520, 102.5980) | (120.6500, 100.0000) | In1.Cu | 0.000/0.000 |
| 207 | DVDD_3V3 | F.Cu | 0.25 | 0.0500 | (104.6000, 89.8500) | (104.6000, 89.9000) | In1.Cu | 0.000/0.000 |
| 208 | DVDD_3V3 | F.Cu | 0.25 | 6.9733 | (128.1160, 80.9500) | (123.1850, 85.8808) | In1.Cu | 0.000/0.000 |
| 209 | DVDD_3V3 | F.Cu | 0.25 | 0.4710 | (106.1380, 132.4210) | (106.1380, 131.9500) | In1.Cu | 0.000/0.000 |
| 210 | DVDD_3V3 | F.Cu | 0.25 | 1.1000 | (104.0500, 127.6000) | (104.0500, 128.7000) | In1.Cu | 0.000/0.000 |
| 211 | DVDD_3V3 | F.Cu | 0.15 | 0.7375 | (103.2500, 94.3375) | (103.2500, 93.6000) | In1.Cu | 0.000/0.000 |
| 212 | DVDD_3V3 | F.Cu | 0.25 | 1.8753 | (123.1850, 96.6239) | (121.8590, 97.9500) | In1.Cu | 0.000/0.000 |
| 213 | DVDD_3V3 | F.Cu | 0.25 | 7.6020 | (108.3980, 130.0900) | (108.4000, 122.4880) | In1.Cu | 0.000/0.000 |
| 214 | DVDD_3V3 | F.Cu | 0.25 | 1.6500 | (123.0000, 136.1800) | (124.6500, 136.1800) | In1.Cu | 0.000/0.000 |
| 215 | DVDD_3V3 | F.Cu | 0.25 | 16.6890 | (118.0520, 133.5500) | (118.0520, 116.8610) | In1.Cu | 0.000/0.000 |
| 216 | DVDD_3V3 | F.Cu | 0.25 | 4.1012 | (128.6300, 132.2000) | (125.7300, 135.1000) | In1.Cu | 0.000/0.000 |
| 217 | DVDD_3V3 | F.Cu | 0.25 | 2.5520 | (115.5000, 133.5500) | (118.0520, 133.5500) | In1.Cu | 0.000/0.000 |
| 218 | DVDD_3V3 | F.Cu | 0.25 | 0.9750 | (106.6220, 129.1970) | (105.6470, 129.1970) | In1.Cu | 0.000/0.000 |
| 219 | DVDD_3V3 | F.Cu | 0.25 | 4.8625 | (108.0638, 86.6513) | (108.0638, 91.5138) | In1.Cu | 1.046/1.046 |
| 220 | DVDD_3V3 | F.Cu | 0.25 | 1.3380 | (119.8380, 132.2120) | (119.8380, 133.5500) | In1.Cu | 0.000/0.000 |
| 221 | DVDD_3V3 | F.Cu | 0.25 | 1.5625 | (120.6500, 98.4375) | (120.6500, 100.0000) | In1.Cu | 0.000/0.000 |
| 222 | DVDD_3V3 | F.Cu | 0.20 | 1.7678 | (107.6500, 96.1000) | (108.9000, 94.8500) | In1.Cu | 0.000/0.000 |
| 223 | DVDD_3V3 | F.Cu | 0.20 | 1.9875 | (105.6625, 96.2500) | (107.6500, 96.2500) | In1.Cu | 0.000/0.000 |
| 224 | DVDD_3V3 | F.Cu | 0.25 | 0.5098 | (118.0520, 116.1390) | (118.4120, 116.5000) | In1.Cu | 0.000/0.000 |
| 225 | DVDD_3V3 | F.Cu | 0.25 | 1.2923 | (107.1500, 85.5875) | (108.0638, 86.5013) | In1.Cu | 0.000/0.000 |
| 226 | DVDD_3V3 | F.Cu | 0.25 | 0.4069 | (122.7123, 138.7997) | (123.0000, 138.5120) | In1.Cu | 0.000/0.000 |
| 227 | DVDD_3V3 | F.Cu | 0.25 | 0.0534 | (132.0380, 80.9125) | (132.0000, 80.9500) | In1.Cu | 0.000/0.000 |
| 228 | DVDD_3V3 | F.Cu | 0.25 | 0.4598 | (105.6625, 96.2500) | (105.9876, 95.9249) | In1.Cu | 0.000/0.000 |
| 229 | DVDD_3V3 | F.Cu | 0.25 | 1.3947 | (108.0638, 91.5138) | (109.0500, 92.5000) | In1.Cu | 0.000/0.000 |
| 230 | DVDD_3V3 | F.Cu | 0.25 | 0.3953 | (93.9977, 58.7978) | (94.2772, 59.0773) | In1.Cu | 0.000/0.000 |
| 231 | DVDD_3V3 | F.Cu | 0.25 | 2.1213 | (119.1500, 116.5000) | (120.6500, 115.0000) | In1.Cu | 0.000/0.000 |
| 232 | DVDD_3V3 | F.Cu | 0.25 | 0.5374 | (122.6200, 135.8000) | (123.0000, 136.1800) | In1.Cu | 0.000/0.000 |
| 233 | DVDD_3V3 | F.Cu | 0.25 | 0.2464 | (108.2380, 87.4684) | (108.0640, 87.2939) | In1.Cu | 0.246/0.246 |
| 234 | DVDD_3V3 | F.Cu | 0.25 | 1.3000 | (119.8380, 133.5500) | (119.8380, 134.8500) | In1.Cu | 0.000/0.000 |
| 235 | DVDD_3V3 | F.Cu | 0.20 | 2.3500 | (109.0500, 94.8500) | (109.0500, 92.5000) | In1.Cu | 0.000/0.000 |
| 236 | DVDD_3V3 | F.Cu | 0.25 | 0.2828 | (128.4300, 132.0000) | (128.6300, 132.2000) | In1.Cu | 0.000/0.000 |
| 237 | DVDD_3V3 | F.Cu | 0.25 | 0.7375 | (118.4125, 116.5000) | (119.1500, 116.5000) | In1.Cu | 0.000/0.000 |
| 238 | DVDD_3V3 | F.Cu | 0.25 | 0.0620 | (101.6380, 60.5500) | (101.7000, 60.5500) | In1.Cu | 0.000/0.000 |
| 239 | DVDD_3V3 | F.Cu | 0.15 | 0.3536 | (103.2500, 93.6000) | (103.5000, 93.3500) | In1.Cu | 0.000/0.000 |
| 240 | DVDD_3V3 | F.Cu | 0.25 | 0.6898 | (121.1380, 97.9500) | (120.6500, 98.4375) | In1.Cu | 0.000/0.000 |
| 241 | DVDD_3V3 | F.Cu | 0.25 | 1.2869 | (106.6050, 131.0000) | (107.5150, 130.0900) | In1.Cu | 0.000/0.000 |
| 242 | DVDD_3V3 | F.Cu | 0.25 | 1.8780 | (128.1160, 79.0720) | (128.1160, 80.9500) | In1.Cu | 0.000/0.000 |
| 243 | DVDD_3V3 | F.Cu | 0.25 | 1.8385 | (113.4380, 134.8500) | (114.7380, 133.5500) | In1.Cu | 0.000/0.000 |
| 244 | DVDD_3V3 | F.Cu | 0.15 | 1.1413 | (103.5000, 90.6000) | (104.5000, 90.0500) | In1.Cu | 0.000/0.000 |
| 245 | DVDD_3V3 | F.Cu | 0.25 | 0.8830 | (107.5150, 130.0900) | (108.3980, 130.0900) | In1.Cu | 0.000/0.000 |
| 246 | DVDD_3V3 | F.Cu | 0.25 | 3.8840 | (128.1160, 80.9500) | (132.0000, 80.9500) | In1.Cu | 0.000/0.000 |
| 247 | DVDD_3V3 | F.Cu | 0.25 | 0.5098 | (118.0520, 116.8610) | (118.4120, 116.5000) | In1.Cu | 0.000/0.000 |
| 248 | DVDD_3V3 | F.Cu | 0.25 | 0.8120 | (118.0520, 115.3270) | (118.0520, 116.1390) | In1.Cu | 0.000/0.000 |
| 249 | DVDD_3V3 | F.Cu | 0.15 | 2.7500 | (103.5000, 93.3500) | (103.5000, 90.6000) | In1.Cu | 0.000/0.000 |
| 250 | DVDD_3V3 | F.Cu | 0.25 | 4.1236 | (111.9660, 96.7207) | (109.0500, 93.8051) | In1.Cu | 0.000/0.000 |
| 251 | DVDD_3V3 | F.Cu | 0.20 | 0.1500 | (108.9000, 94.8500) | (109.0500, 94.8500) | In1.Cu | 0.000/0.000 |
| 252 | DVDD_3V3 | F.Cu | 0.25 | 13.3700 | (142.0000, 132.2000) | (128.6300, 132.2000) | In1.Cu | 0.000/0.000 |
| 253 | DVDD_3V3 | F.Cu | 0.25 | 0.1500 | (108.0638, 86.5013) | (108.0638, 86.6513) | In1.Cu | 0.000/0.000 |
| 254 | DVDD_3V3 | F.Cu | 0.25 | 0.1700 | (123.0000, 136.1800) | (123.0000, 136.3500) | In1.Cu | 0.000/0.000 |
| 255 | DVDD_3V3 | F.Cu | 0.15 | 0.0500 | (104.5000, 90.0000) | (104.5000, 90.0500) | In1.Cu | 0.000/0.000 |
| 256 | DVDD_3V3 | F.Cu | 0.25 | 0.1500 | (103.6000, 62.4500) | (103.4500, 62.4500) | In1.Cu | 0.000/0.000 |
| 257 | DVDD_3V3 | F.Cu | 0.25 | 2.4622 | (103.6000, 62.4500) | (105.3410, 64.1911) | In1.Cu | 0.000/0.000 |
| 258 | DVDD_3V3 | F.Cu | 0.25 | 12.7290 | (118.0520, 115.3270) | (118.0520, 102.5980) | In1.Cu | 0.000/0.000 |
| 259 | DVDD_3V3 | F.Cu | 0.25 | 0.1725 | (111.9660, 109.8000) | (112.0880, 109.9220) | In1.Cu | 0.000/0.000 |
| 260 | DVDD_3V3 | F.Cu | 0.25 | 1.6497 | (107.3040, 133.5880) | (106.1380, 132.4210) | In1.Cu | 0.550/0.550 |
| 261 | DVDD_3V3 | F.Cu | 0.25 | 1.1483 | (120.6500, 131.4000) | (119.8380, 132.2120) | In1.Cu | 0.000/0.000 |
| 262 | DVDD_3V3 | F.Cu | 0.25 | 10.7431 | (123.1850, 85.8808) | (123.1850, 96.6239) | In1.Cu | 0.000/0.000 |
| 263 | DVDD_3V3 | F.Cu | 0.25 | 2.2616 | (82.5294, 62.3508) | (84.1286, 63.9500) | In1.Cu | 0.000/0.000 |
| 264 | DVDD_3V3 | F.Cu | 0.25 | 0.4339 | (84.1286, 63.9500) | (84.5625, 63.9500) | In1.Cu | 0.000/0.000 |
| 265 | DVDD_3V3 | F.Cu | 0.25 | 1.3200 | (127.1100, 132.0000) | (128.4300, 132.0000) | In1.Cu | 0.000/0.000 |
| 266 | DVDD_3V3 | F.Cu | 0.25 | 4.1815 | (85.4862, 58.7978) | (82.5294, 61.7546) | In1.Cu | 0.000/0.000 |
| 267 | DVDD_3V3 | F.Cu | 0.25 | 3.5180 | (105.9876, 95.0243) | (103.5000, 92.5367) | In1.Cu | 0.000/0.000 |
| 268 | DVDD_3V3 | F.Cu | 0.25 | 1.4450 | (129.1378, 78.0502) | (128.1160, 79.0720) | In1.Cu | 0.000/0.000 |
| 269 | DVDD_3V3 | F.Cu | 0.25 | 1.2629 | (107.5150, 130.0900) | (106.6220, 129.1970) | In1.Cu | 0.000/0.000 |
| 270 | DVDD_3V3 | F.Cu | 0.25 | 0.7210 | (121.8590, 97.9500) | (121.1380, 97.9500) | In1.Cu | 0.000/0.000 |
| 271 | DVDD_3V3 | F.Cu | 0.25 | 1.1000 | (104.5470, 129.1970) | (105.6470, 129.1970) | In1.Cu | 0.000/0.000 |
| 272 | DVDD_3V3 | F.Cu | 0.25 | 13.0793 | (111.9660, 109.8000) | (111.9660, 96.7207) | In1.Cu | 0.000/0.000 |
| 273 | DVDD_3V3 | F.Cu | 0.25 | 0.9500 | (119.8380, 134.8500) | (119.8380, 135.8000) | In1.Cu | 0.000/0.000 |
| 274 | DVDD_3V3 | F.Cu | 0.25 | 4.0780 | (112.0880, 109.9220) | (112.0880, 114.0000) | In1.Cu | 0.000/0.000 |
| 275 | DVDD_3V3 | F.Cu | 0.25 | 0.1414 | (104.5000, 89.7500) | (104.6000, 89.8500) | In1.Cu | 0.000/0.000 |
| 276 | DVDD_3V3 | F.Cu | 0.25 | 1.5059 | (95.0625, 56.5500) | (93.9977, 57.6148) | In1.Cu | 0.000/0.000 |
| 277 | DVDD_3V3 | F.Cu | 0.20 | 0.1500 | (107.6500, 96.2500) | (107.6500, 96.1000) | In1.Cu | 0.000/0.000 |
| 278 | DVDD_3V3 | F.Cu | 0.25 | 0.9500 | (106.1380, 131.9500) | (106.1380, 131.0000) | In1.Cu | 0.000/0.000 |
| 279 | DVDD_3V3 | F.Cu | 0.25 | 0.6901 | (121.1380, 130.9120) | (120.6500, 131.4000) | In1.Cu | 0.000/0.000 |
| 280 | DVDD_3V3 | F.Cu | 0.25 | 2.1620 | (123.0000, 138.5120) | (123.0000, 136.3500) | In1.Cu | 0.000/0.000 |
| 281 | DVDD_3V3 | F.Cu | 0.25 | 0.7029 | (104.0500, 128.7000) | (104.5470, 129.1970) | In1.Cu | 0.000/0.000 |
| 282 | DVDD_3V3 | F.Cu | 0.25 | 2.4749 | (103.4500, 62.4500) | (101.7000, 60.7000) | In1.Cu | 0.000/0.000 |
| 283 | DVDD_3V3 | F.Cu | 0.25 | 0.7620 | (114.7380, 133.5500) | (115.5000, 133.5500) | In1.Cu | 0.000/0.000 |
| 284 | DVDD_3V3 | F.Cu | 0.25 | 1.7860 | (118.0520, 133.5500) | (119.8380, 133.5500) | In1.Cu | 0.000/0.000 |
| 285 | DVDD_3V3 | F.Cu | 0.25 | 0.1500 | (107.0000, 85.5875) | (107.1500, 85.5875) | In1.Cu | 0.000/0.000 |
| 286 | DVDD_3V3 | F.Cu | 0.25 | 0.6899 | (121.1378, 112.9502) | (120.6500, 113.4380) | In1.Cu | 0.000/0.000 |
| 287 | DVDD_3V3 | F.Cu | 0.25 | 2.7820 | (119.8380, 135.8000) | (122.6200, 135.8000) | In1.Cu | 0.000/0.000 |
| 288 | DVDD_3V3 | F.Cu | 0.25 | 0.5962 | (82.5294, 61.7546) | (82.5294, 62.3508) | In1.Cu | 0.000/0.000 |
| 289 | DVDD_3V3 | F.Cu | 0.25 | 2.6170 | (112.9430, 115.3270) | (112.9430, 117.9440) | In1.Cu | 0.000/0.000 |
| 290 | DVDD_3V3 | F.Cu | 0.25 | 1.9620 | (121.1380, 128.9500) | (121.1380, 130.9120) | In1.Cu | 0.000/0.000 |
| 291 | DVDD_3V3 | F.Cu | 0.25 | 1.1830 | (93.9977, 57.6148) | (93.9977, 58.7978) | In1.Cu | 0.000/0.000 |
| 292 | DVDD_3V3 | F.Cu | 0.25 | 1.5620 | (120.6500, 113.4380) | (120.6500, 115.0000) | In1.Cu | 0.000/0.000 |
| 293 | DVDD_3V3 | F.Cu | 0.25 | 0.9006 | (105.9876, 95.9249) | (105.9876, 95.0243) | In1.Cu | 0.000/0.000 |
| 294 | DVDD_3V3 | F.Cu | 0.25 | 0.8540 | (111.1120, 109.8000) | (111.9660, 109.8000) | In1.Cu | 0.000/0.000 |
| 295 | DVDD_3V3 | F.Cu | 0.25 | 0.1500 | (101.7000, 60.7000) | (101.7000, 60.5500) | In1.Cu | 0.000/0.000 |
| 296 | DVDD_3V3 | F.Cu | 0.25 | 1.2099 | (112.0880, 114.0000) | (112.9430, 114.8560) | In1.Cu | 0.000/0.000 |
| 297 | DVDD_3V3 | F.Cu | 0.25 | 1.7009 | (105.3410, 64.1911) | (105.3410, 65.8920) | In1.Cu | 0.550/0.550 |
| 298 | DVDD_3V3 | F.Cu | 0.25 | 5.8878 | (94.2772, 59.0773) | (100.1650, 59.0773) | In1.Cu | 0.000/0.000 |
| 299 | DVDD_3V3 | F.Cu | 0.15 | 0.1414 | (104.6000, 89.9000) | (104.5000, 90.0000) | In1.Cu | 0.000/0.000 |
| 300 | DVDD_3V3 | F.Cu | 0.25 | 2.0829 | (100.1650, 59.0773) | (101.6380, 60.5500) | In1.Cu | 0.000/0.000 |
| 301 | DVDD_3V3 | F.Cu | 0.25 | 2.4620 | (134.5000, 80.9125) | (132.0380, 80.9125) | In1.Cu | 0.000/0.000 |
| 302 | DVDD_3V3 | F.Cu | 0.25 | 5.1090 | (112.9430, 115.3270) | (118.0520, 115.3270) | In1.Cu | 0.000/0.000 |
| 303 | DVDD_3V3 | F.Cu | 0.25 | 0.4670 | (106.1380, 131.0000) | (106.6050, 131.0000) | In1.Cu | 0.000/0.000 |
| 304 | DVDD_3V3 | F.Cu | 0.25 | 1.2099 | (112.9430, 117.9440) | (112.0880, 118.8000) | In1.Cu | 0.000/0.000 |
| 305 | DVDD_3V3 | F.Cu | 0.25 | 5.2156 | (108.4000, 122.4880) | (112.0880, 118.8000) | In1.Cu | 0.000/0.000 |
| 306 | DVDD_3V3 | F.Cu | 0.25 | 0.4710 | (112.9430, 114.8560) | (112.9430, 115.3270) | In1.Cu | 0.000/0.000 |
| 310 | DVDD_3V3 | In2.Cu | 0.25 | 2.0464 | (106.7910, 83.2500) | (108.2380, 84.6970) | In1.Cu | 0.000/0.000 |
| 311 | DVDD_3V3 | In2.Cu | 0.25 | 2.7714 | (108.2380, 84.6970) | (108.2380, 87.4684) | In1.Cu | 0.550/0.550 |
| 312 | DVDD_3V3 | In2.Cu | 0.25 | 15.9079 | (106.7910, 67.3421) | (106.7910, 83.2500) | In1.Cu | 0.000/0.000 |
| 313 | DVDD_3V3 | In2.Cu | 0.25 | 2.5400 | (107.5800, 146.0400) | (107.5800, 143.5000) | In1.Cu | 2.201/1.101 |
| 314 | DVDD_3V3 | In2.Cu | 0.25 | 2.0507 | (105.3410, 65.8920) | (106.7910, 67.3421) | In1.Cu | 0.550/0.550 |
| 315 | DVDD_3V3 | In2.Cu | 0.25 | 7.8180 | (106.3950, 142.3150) | (106.3950, 134.4970) | In1.Cu | 0.000/0.000 |
| 316 | DVDD_3V3 | In2.Cu | 0.25 | 1.2855 | (106.3950, 134.4970) | (107.3040, 133.5880) | In1.Cu | 0.550/0.550 |
| 317 | DVDD_3V3 | In2.Cu | 0.25 | 1.6758 | (107.5800, 143.5000) | (106.3950, 142.3150) | In1.Cu | 1.100/1.100 |
| 318 | MARK_SCHMITT | F.Cu | 0.20 | 0.6882 | (99.3625, 61.5000) | (98.6743, 61.5000) | In1.Cu | 0.000/0.000 |
| 319 | MARK_SCHMITT | F.Cu | 0.20 | 1.6227 | (98.6743, 61.5000) | (97.5269, 60.3526) | In1.Cu | 0.000/0.000 |
| 320 | MARK_SCHMITT | F.Cu | 0.20 | 0.1500 | (90.0010, 64.0615) | (89.8510, 64.0615) | In1.Cu | 0.000/0.000 |
| 321 | MARK_SCHMITT | F.Cu | 0.20 | 0.1500 | (90.9125, 63.0000) | (90.9125, 63.1500) | In1.Cu | 0.000/0.000 |
| 322 | MARK_SCHMITT | F.Cu | 0.20 | 3.9670 | (97.5269, 60.3526) | (93.5599, 60.3526) | In1.Cu | 0.000/0.000 |
| 323 | MARK_SCHMITT | F.Cu | 0.20 | 1.5012 | (86.4375, 63.0000) | (87.4990, 64.0615) | In1.Cu | 0.000/0.000 |
| 324 | MARK_SCHMITT | F.Cu | 0.20 | 2.3520 | (87.4990, 64.0615) | (89.8510, 64.0615) | In1.Cu | 0.000/0.000 |
| 325 | MARK_SCHMITT | F.Cu | 0.20 | 1.2891 | (90.9125, 63.1500) | (90.0010, 64.0615) | In1.Cu | 0.000/0.000 |
| 326 | MARK_SCHMITT | F.Cu | 0.20 | 3.7440 | (93.5599, 60.3526) | (90.9125, 63.0000) | In1.Cu | 0.000/0.000 |
| 327 | REF_MOD | F.Cu | 0.15 | 2.0625 | (94.3375, 98.2500) | (96.4000, 98.2500) | In1.Cu | 0.000/0.000 |
| 328 | REF_MOD | F.Cu | 0.15 | 2.0625 | (94.3375, 99.2500) | (96.4000, 99.2500) | In1.Cu | 0.000/0.000 |
| 329 | REF_MOD | F.Cu | 0.20 | 1.0000 | (96.4000, 100.2500) | (96.4000, 101.2500) | In1.Cu | 0.000/0.000 |
| 330 | REF_MOD | F.Cu | 0.20 | 1.0000 | (96.4000, 103.2500) | (96.4000, 102.2500) | In1.Cu | 0.000/0.000 |
| 331 | REF_MOD | F.Cu | 0.15 | 1.0995 | (94.3375, 103.2500) | (93.2380, 103.2500) | In1.Cu | 0.000/0.000 |
| 332 | REF_MOD | F.Cu | 0.20 | 1.0000 | (96.4000, 98.2500) | (96.4000, 99.2500) | In1.Cu | 0.000/0.000 |
| 333 | REF_MOD | F.Cu | 0.20 | 1.0000 | (96.4000, 101.2500) | (96.4000, 102.2500) | In1.Cu | 0.000/0.000 |
| 334 | REF_MOD | F.Cu | 0.15 | 2.0625 | (94.3375, 100.2500) | (96.4000, 100.2500) | In1.Cu | 0.000/0.000 |
| 335 | REF_MOD | F.Cu | 0.15 | 2.0625 | (94.3375, 101.2500) | (96.4000, 101.2500) | In1.Cu | 0.000/0.000 |
| 336 | REF_MOD | F.Cu | 0.15 | 2.0625 | (94.3375, 102.2500) | (96.4000, 102.2500) | In1.Cu | 0.000/0.000 |
| 337 | REF_MOD | F.Cu | 0.15 | 0.8000 | (92.6000, 103.8880) | (91.8000, 103.8880) | In1.Cu | 0.000/0.000 |
| 338 | REF_MOD | F.Cu | 0.15 | 0.9023 | (93.2380, 103.2500) | (92.6000, 103.8880) | In1.Cu | 0.000/0.000 |
| 339 | REF_MOD | F.Cu | 0.15 | 2.0625 | (94.3375, 103.2500) | (96.4000, 103.2500) | In1.Cu | 0.000/0.000 |
| 340 | REF_MOD | F.Cu | 0.20 | 1.7380 | (91.8000, 103.8880) | (91.8000, 102.1500) | In1.Cu | 0.000/0.000 |
| 341 | REF_MOD | F.Cu | 0.20 | 1.0000 | (96.4000, 99.2500) | (96.4000, 100.2500) | In1.Cu | 0.000/0.000 |
| 342 | CONTACT_5 | F.Cu | 0.20 | 3.0615 | (67.0260, 85.0000) | (70.0875, 85.0000) | In1.Cu | 1.974/1.974 |
| 343 | GPIO4_SLOT | F.Cu | 0.20 | 1.3903 | (105.6625, 97.2500) | (107.0528, 97.2500) | In1.Cu | 0.000/0.000 |
| 344 | GPIO4_SLOT | F.Cu | 0.20 | 0.0301 | (112.8060, 120.0000) | (112.7759, 120.0000) | In1.Cu | 0.030/0.030 |
| 345 | GPIO4_SLOT | F.Cu | 0.20 | 1.3718 | (107.1539, 97.3511) | (108.5257, 97.3511) | In1.Cu | 0.550/0.550 |
| 346 | GPIO4_SLOT | F.Cu | 0.20 | 0.1430 | (107.0528, 97.2500) | (107.1539, 97.3511) | In1.Cu | 0.000/0.000 |
| 347 | GPIO4_SLOT | F.Cu | 0.20 | 1.0497 | (113.6731, 120.0893) | (112.6234, 120.0893) | In1.Cu | 0.729/0.729 |
| 348 | GPIO4_SLOT | F.Cu | 0.20 | 0.3385 | (113.9125, 119.8500) | (113.6731, 120.0893) | In1.Cu | 0.000/0.000 |
| 349 | GPIO4_SLOT | F.Cu | 0.20 | 0.7574 | (112.6234, 120.0893) | (112.0880, 120.6250) | In1.Cu | 0.358/0.358 |
| 350 | GPIO4_SLOT | F.Cu | 0.20 | 1.0500 | (113.9125, 118.8000) | (113.9125, 119.8500) | In1.Cu | 0.000/0.000 |
| 351 | GPIO4_SLOT | F.Cu | 0.20 | 0.1264 | (112.7759, 120.0000) | (112.6865, 120.0894) | In1.Cu | 0.126/0.126 |
| 352 | GPIO4_SLOT | F.Cu | 0.20 | 0.5750 | (112.0880, 120.6250) | (112.0880, 121.2000) | In1.Cu | 0.000/0.000 |
| 356 | GPIO4_SLOT | B.Cu | 0.20 | 1.1944 | (107.3041, 119.1554) | (108.1487, 120.0000) | In2.Cu | 1.194/1.194 |
| 357 | GPIO4_SLOT | B.Cu | 0.20 | 4.6573 | (108.1487, 120.0000) | (112.8060, 120.0000) | In2.Cu | 3.898/3.663 |
| 358 | GPIO4_SLOT | In2.Cu | 0.20 | 0.1580 | (107.1924, 119.0437) | (107.3041, 119.1554) | In1.Cu | 0.158/0.158 |
| 359 | GPIO4_SLOT | In2.Cu | 0.20 | 1.8856 | (108.5257, 98.9991) | (107.1924, 100.3324) | In1.Cu | 0.000/0.000 |
| 360 | GPIO4_SLOT | In2.Cu | 0.20 | 18.7113 | (107.1924, 100.3324) | (107.1924, 119.0437) | In1.Cu | 0.428/0.428 |
| 361 | GPIO4_SLOT | In2.Cu | 0.20 | 1.6480 | (108.5257, 97.3511) | (108.5257, 98.9991) | In1.Cu | 0.550/0.550 |
| 362 | INPUT_RMID_1 | F.Cu | 0.20 | 2.1750 | (74.0875, 125.0000) | (71.9125, 125.0000) | In1.Cu | 0.000/0.000 |
| 363 | EEG1 | F.Cu | 0.20 | 0.1500 | (94.1875, 106.7125) | (94.3375, 106.7125) | In1.Cu | 0.000/0.000 |
| 364 | EEG1 | F.Cu | 0.20 | 5.7884 | (75.9125, 125.0000) | (75.9125, 119.2116) | In1.Cu | 0.000/0.000 |
| 365 | EEG1 | F.Cu | 0.20 | 8.7845 | (75.9125, 119.2116) | (82.1241, 113.0000) | In1.Cu | 0.000/0.000 |
| 366 | EEG1 | F.Cu | 0.20 | 2.3134 | (82.1241, 113.0000) | (84.4375, 113.0000) | In1.Cu | 0.000/0.000 |
| 367 | EEG1 | F.Cu | 0.20 | 8.6797 | (88.0500, 112.8500) | (94.1875, 106.7125) | In1.Cu | 0.000/0.000 |
| 368 | EEG1 | F.Cu | 0.20 | 2.9625 | (94.3375, 103.7500) | (94.3375, 106.7125) | In1.Cu | 0.000/0.000 |
| 369 | EEG1 | F.Cu | 0.20 | 3.6125 | (88.0500, 113.0000) | (84.4375, 113.0000) | In1.Cu | 0.000/0.000 |
| 370 | EEG1 | F.Cu | 0.20 | 0.1500 | (88.0500, 113.0000) | (88.0500, 112.8500) | In1.Cu | 0.000/0.000 |
| 371 | BUF_HOST_ADS_DRDY_N | F.Cu | 0.20 | 2.9260 | (126.8620, 110.3500) | (129.7880, 110.3500) | In1.Cu | 0.000/0.000 |
| 372 | HOST_ADS_DRDY_N | F.Cu | 0.20 | 1.2490 | (132.1000, 108.6140) | (132.1000, 109.8630) | In1.Cu | 0.550/0.550 |
| 373 | HOST_ADS_DRDY_N | F.Cu | 0.20 | 0.6891 | (132.1000, 109.8630) | (131.6123, 110.3498) | In1.Cu | 0.000/0.000 |
| 375 | HOST_ADS_DRDY_N | In2.Cu | 0.20 | 6.9296 | (137.0000, 103.6200) | (132.1000, 108.5200) | In1.Cu | 1.585/1.100 |
| 376 | HOST_ADS_DRDY_N | In2.Cu | 0.20 | 0.0940 | (132.1000, 108.5200) | (132.1000, 108.6140) | In1.Cu | 0.094/0.094 |
| 377 | HOST_SPI_SCLK | F.Cu | 0.20 | 1.6850 | (131.1180, 94.3433) | (132.8030, 94.3433) | In1.Cu | 0.000/0.000 |
| 378 | HOST_SPI_SCLK | F.Cu | 0.20 | 0.8570 | (130.4080, 97.8713) | (131.0140, 97.2653) | In1.Cu | 0.000/0.000 |
| 379 | HOST_SPI_SCLK | F.Cu | 0.20 | 0.5760 | (131.0140, 97.2653) | (131.0140, 96.6893) | In1.Cu | 0.000/0.000 |
| 380 | HOST_SPI_SCLK | F.Cu | 0.20 | 0.8235 | (126.8625, 97.3000) | (127.6860, 97.3000) | In1.Cu | 0.000/0.000 |
| 381 | HOST_SPI_SCLK | F.Cu | 0.20 | 5.9352 | (132.8030, 94.3433) | (137.0000, 98.5400) | In1.Cu | 1.100/1.100 |
| 382 | HOST_SPI_SCLK | F.Cu | 0.20 | 0.4795 | (130.7790, 94.6824) | (131.1180, 94.3433) | In1.Cu | 0.000/0.000 |
| 383 | HOST_SPI_SCLK | F.Cu | 0.20 | 1.7710 | (130.7790, 96.4534) | (130.7790, 94.6824) | In1.Cu | 0.000/0.000 |
| 384 | HOST_SPI_SCLK | F.Cu | 0.20 | 2.1510 | (128.2570, 97.8713) | (130.4080, 97.8713) | In1.Cu | 0.000/0.000 |
| 385 | HOST_SPI_SCLK | F.Cu | 0.20 | 0.8077 | (127.6860, 97.3000) | (128.2570, 97.8713) | In1.Cu | 0.000/0.000 |
| 386 | HOST_SPI_SCLK | F.Cu | 0.20 | 0.3330 | (131.0140, 96.6893) | (130.7790, 96.4534) | In1.Cu | 0.000/0.000 |
| 387 | HOST_SPI_MOSI | F.Cu | 0.20 | 0.7000 | (126.8625, 96.6500) | (127.5625, 96.6500) | In1.Cu | 0.000/0.000 |
| 388 | HOST_SPI_MOSI | F.Cu | 0.20 | 0.8485 | (127.5625, 96.6500) | (128.1625, 96.0500) | In1.Cu | 0.550/0.550 |
| 390 | HOST_SPI_MOSI | B.Cu | 0.20 | 1.8385 | (134.8625, 96.0500) | (136.1625, 97.3500) | In2.Cu | 0.725/0.725 |
| 391 | HOST_SPI_MOSI | B.Cu | 0.20 | 0.1188 | (139.4625, 98.4500) | (139.5400, 98.5400) | In2.Cu | 0.119/0.119 |
| 392 | HOST_SPI_MOSI | B.Cu | 0.20 | 2.2000 | (136.1625, 97.3500) | (138.3625, 97.3500) | In2.Cu | 1.002/1.002 |
| 393 | HOST_SPI_MOSI | B.Cu | 0.20 | 1.5556 | (138.3625, 97.3500) | (139.4625, 98.4500) | In2.Cu | 0.982/0.982 |
| 394 | HOST_SPI_MOSI | B.Cu | 0.20 | 6.7000 | (128.1625, 96.0500) | (134.8625, 96.0500) | In2.Cu | 0.550/0.550 |
| 395 | HOST_SPI_MISO | F.Cu | 0.20 | 7.6194 | (131.6120, 95.6925) | (137.0000, 101.0800) | In1.Cu | 1.100/1.100 |
| 396 | HOST_SPI_MISO | F.Cu | 0.20 | 0.0592 | (131.6120, 95.3500) | (131.6120, 95.4092) | In1.Cu | 0.000/0.000 |
| 397 | HOST_SPI_MISO | F.Cu | 0.20 | 0.2833 | (131.6120, 95.4092) | (131.6120, 95.6925) | In1.Cu | 0.000/0.000 |
| 398 | HOST_ADS_CS1_N | F.Cu | 0.20 | 1.7197 | (140.7560, 102.2960) | (139.5400, 101.0800) | In1.Cu | 1.100/1.100 |
| 399 | HOST_ADS_CS1_N | F.Cu | 0.20 | 0.4970 | (126.1740, 96.0000) | (125.8226, 96.3514) | In1.Cu | 0.000/0.000 |
| 400 | HOST_ADS_CS1_N | F.Cu | 0.20 | 12.0350 | (140.7560, 114.3310) | (140.7560, 102.2960) | In1.Cu | 0.000/0.000 |
| 401 | HOST_ADS_CS1_N | F.Cu | 0.20 | 0.6908 | (125.8226, 98.4367) | (126.3111, 98.9252) | In1.Cu | 0.550/0.550 |
| 402 | HOST_ADS_CS1_N | F.Cu | 0.20 | 2.0853 | (125.8226, 96.3514) | (125.8226, 98.4367) | In1.Cu | 0.000/0.000 |
| 403 | HOST_ADS_CS1_N | F.Cu | 0.20 | 0.1490 | (140.6070, 114.3310) | (140.7560, 114.3310) | In1.Cu | 0.000/0.000 |
| 404 | HOST_ADS_CS1_N | F.Cu | 0.20 | 0.6885 | (126.8625, 96.0000) | (126.1740, 96.0000) | In1.Cu | 0.000/0.000 |
| 405 | HOST_ADS_CS1_N | F.Cu | 0.20 | 0.1500 | (131.5880, 123.5000) | (131.5880, 123.3500) | In1.Cu | 0.000/0.000 |
| 406 | HOST_ADS_CS1_N | F.Cu | 0.20 | 12.7548 | (131.5880, 123.3500) | (140.6070, 114.3310) | In1.Cu | 0.000/0.000 |
| 408 | HOST_ADS_CS1_N | B.Cu | 0.20 | 1.2315 | (126.3111, 98.9252) | (127.1819, 99.7960) | In2.Cu | 0.550/0.550 |
| 409 | HOST_ADS_CS1_N | B.Cu | 0.20 | 11.0741 | (127.1819, 99.7960) | (138.2560, 99.7960) | In2.Cu | 0.000/0.000 |
| 410 | HOST_ADS_CS1_N | B.Cu | 0.20 | 1.8159 | (138.2560, 99.7960) | (139.5400, 101.0800) | In2.Cu | 1.100/1.100 |
| 411 | HOST_ADS_RESET_N | F.Cu | 0.20 | 1.7961 | (139.5400, 103.6200) | (138.2700, 104.8900) | In1.Cu | 1.100/1.100 |
| 412 | HOST_ADS_RESET_N | F.Cu | 0.20 | 0.7814 | (128.2960, 112.8530) | (127.7440, 112.3000) | In1.Cu | 0.000/0.000 |
| 413 | HOST_ADS_RESET_N | F.Cu | 0.20 | 0.8815 | (127.7440, 112.3000) | (126.8625, 112.3000) | In1.Cu | 0.000/0.000 |
| 414 | HOST_ADS_RESET_N | F.Cu | 0.20 | 0.5940 | (130.9770, 111.7050) | (130.9770, 112.2990) | In1.Cu | 0.000/0.000 |
| 415 | HOST_ADS_RESET_N | F.Cu | 0.20 | 2.1270 | (130.4230, 112.8530) | (128.2960, 112.8530) | In1.Cu | 0.000/0.000 |
| 416 | HOST_ADS_RESET_N | F.Cu | 0.20 | 2.4230 | (130.7780, 109.0840) | (130.7780, 111.5070) | In1.Cu | 0.000/0.000 |
| 417 | HOST_ADS_RESET_N | F.Cu | 0.20 | 0.2807 | (130.7780, 111.5070) | (130.9770, 111.7050) | In1.Cu | 0.000/0.000 |
| 418 | HOST_ADS_RESET_N | F.Cu | 0.20 | 5.9319 | (134.9730, 104.8900) | (130.7780, 109.0840) | In1.Cu | 0.000/0.000 |
| 419 | HOST_ADS_RESET_N | F.Cu | 0.20 | 0.7835 | (130.9770, 112.2990) | (130.4230, 112.8530) | In1.Cu | 0.000/0.000 |
| 420 | HOST_ADS_RESET_N | F.Cu | 0.20 | 3.2970 | (138.2700, 104.8900) | (134.9730, 104.8900) | In1.Cu | 0.000/0.000 |
| 421 | HOST_ADS_START | F.Cu | 0.20 | 0.6612 | (126.1940, 111.6500) | (125.5328, 111.6500) | In1.Cu | 0.550/0.550 |
| 422 | HOST_ADS_START | F.Cu | 0.20 | 0.6685 | (126.1940, 111.6500) | (126.8625, 111.6500) | In1.Cu | 0.000/0.000 |
| 424 | HOST_ADS_START | B.Cu | 0.20 | 3.2672 | (125.5328, 111.6500) | (128.8000, 111.6500) | In2.Cu | 0.550/0.550 |
| 425 | HOST_ADS_START | B.Cu | 0.20 | 1.2667 | (128.8000, 111.6500) | (129.6957, 110.7543) | In2.Cu | 0.000/0.000 |
| 426 | HOST_ADS_START | B.Cu | 0.20 | 6.4973 | (137.0000, 106.1600) | (132.4057, 110.7543) | In2.Cu | 1.802/1.100 |
| 427 | HOST_ADS_START | B.Cu | 0.20 | 2.7100 | (129.6957, 110.7543) | (132.4057, 110.7543) | In2.Cu | 0.000/0.000 |
| 428 | HOST_ADS_PWDN_N | F.Cu | 0.20 | 1.0840 | (126.8625, 111.0000) | (125.7785, 111.0000) | In1.Cu | 0.248/0.248 |
| 429 | HOST_ADS_PWDN_N | F.Cu | 0.20 | 0.3475 | (125.7785, 111.0000) | (125.5328, 110.7543) | In1.Cu | 0.347/0.347 |
| 431 | HOST_ADS_PWDN_N | B.Cu | 0.20 | 1.5556 | (138.3328, 104.9543) | (139.4328, 106.0543) | In2.Cu | 0.950/0.950 |
| 432 | HOST_ADS_PWDN_N | B.Cu | 0.20 | 8.2024 | (125.5328, 110.7543) | (131.3328, 104.9543) | In2.Cu | 1.251/0.701 |
| 433 | HOST_ADS_PWDN_N | B.Cu | 0.20 | 0.1505 | (139.4328, 106.0543) | (139.5400, 106.1600) | In2.Cu | 0.151/0.151 |
| 434 | HOST_ADS_PWDN_N | B.Cu | 0.20 | 7.0000 | (131.3328, 104.9543) | (138.3328, 104.9543) | In2.Cu | 0.991/0.991 |
| 435 | HOST_3V3 | F.Cu | 0.25 | 1.4142 | (126.8620, 128.9500) | (127.8620, 129.9500) | In1.Cu | 0.000/0.000 |
| 436 | HOST_3V3 | F.Cu | 0.25 | 1.0750 | (133.4120, 124.5750) | (133.4120, 123.5000) | In1.Cu | 0.000/0.000 |
| 437 | HOST_3V3 | F.Cu | 0.25 | 1.1380 | (127.8620, 113.9500) | (129.0000, 113.9500) | In1.Cu | 0.000/0.000 |
| 438 | HOST_3V3 | F.Cu | 0.25 | 0.2830 | (130.9330, 122.4670) | (130.6500, 122.4670) | In1.Cu | 0.000/0.000 |
| 439 | HOST_3V3 | F.Cu | 0.25 | 0.4570 | (130.6500, 124.5750) | (131.1070, 124.5750) | In1.Cu | 0.000/0.000 |
| 440 | HOST_3V3 | F.Cu | 0.25 | 7.4246 | (131.7500, 113.9500) | (137.0000, 108.7000) | In1.Cu | 1.100/1.100 |
| 441 | HOST_3V3 | F.Cu | 0.25 | 0.5400 | (125.5660, 112.9500) | (126.1060, 112.9500) | In1.Cu | 0.000/0.000 |
| 442 | HOST_3V3 | F.Cu | 0.25 | 8.5170 | (130.9330, 122.4670) | (130.9330, 113.9500) | In1.Cu | 0.000/0.000 |
| 443 | HOST_3V3 | F.Cu | 0.25 | 1.9330 | (129.0000, 113.9500) | (130.9330, 113.9500) | In1.Cu | 0.000/0.000 |
| 444 | HOST_3V3 | F.Cu | 0.25 | 4.3077 | (127.8620, 98.9500) | (124.8160, 101.9960) | In1.Cu | 0.000/0.000 |
| 445 | HOST_3V3 | F.Cu | 0.25 | 0.1500 | (131.9120, 129.9500) | (131.7620, 129.9500) | In1.Cu | 0.000/0.000 |
| 446 | HOST_3V3 | F.Cu | 0.25 | 1.1380 | (129.0000, 98.9500) | (127.8620, 98.9500) | In1.Cu | 0.000/0.000 |
| 447 | HOST_3V3 | F.Cu | 0.25 | 1.4142 | (126.8620, 112.9500) | (127.8620, 113.9500) | In1.Cu | 0.000/0.000 |
| 448 | HOST_3V3 | F.Cu | 0.25 | 0.7071 | (127.3620, 98.4500) | (126.8620, 97.9500) | In1.Cu | 0.000/0.000 |
| 449 | HOST_3V3 | F.Cu | 0.25 | 0.8170 | (130.9330, 113.9500) | (131.7500, 113.9500) | In1.Cu | 0.000/0.000 |
| 450 | HOST_3V3 | F.Cu | 0.25 | 2.7620 | (129.0000, 129.9500) | (131.7620, 129.9500) | In1.Cu | 0.000/0.000 |
| 451 | HOST_3V3 | F.Cu | 0.25 | 10.2040 | (124.8160, 101.9960) | (124.8160, 112.2000) | In1.Cu | 0.000/0.000 |
| 452 | HOST_3V3 | F.Cu | 0.25 | 2.3050 | (133.4120, 124.5750) | (131.1070, 124.5750) | In1.Cu | 0.000/0.000 |
| 453 | HOST_3V3 | F.Cu | 0.25 | 0.7071 | (127.8620, 98.9500) | (127.3620, 98.4500) | In1.Cu | 0.000/0.000 |
| 454 | HOST_3V3 | F.Cu | 0.25 | 0.1500 | (133.4120, 128.3000) | (133.4120, 128.4500) | In1.Cu | 0.000/0.000 |
| 455 | HOST_3V3 | F.Cu | 0.25 | 1.1380 | (127.8620, 129.9500) | (129.0000, 129.9500) | In1.Cu | 0.000/0.000 |
| 456 | HOST_3V3 | F.Cu | 0.25 | 2.1080 | (130.6500, 122.4670) | (130.6500, 124.5750) | In1.Cu | 0.000/0.000 |
| 457 | HOST_3V3 | F.Cu | 0.25 | 2.1213 | (133.4120, 128.4500) | (131.9120, 129.9500) | In1.Cu | 0.000/0.000 |
| 458 | HOST_3V3 | F.Cu | 0.25 | 1.0020 | (133.4120, 125.5770) | (133.4120, 124.5750) | In1.Cu | 0.000/0.000 |
| 459 | HOST_3V3 | F.Cu | 0.25 | 2.7230 | (133.4120, 125.5770) | (133.4120, 128.3000) | In1.Cu | 0.000/0.000 |
| 460 | HOST_3V3 | F.Cu | 0.25 | 1.0607 | (124.8160, 112.2000) | (125.5660, 112.9500) | In1.Cu | 0.000/0.000 |
| 461 | HOST_3V3 | F.Cu | 0.25 | 0.7560 | (126.1060, 112.9500) | (126.8620, 112.9500) | In1.Cu | 0.000/0.000 |
| 462 | IF_EN | F.Cu | 0.20 | 2.3441 | (121.8320, 109.0500) | (123.4900, 110.7070) | In1.Cu | 0.000/0.000 |
| 463 | IF_EN | F.Cu | 0.20 | 2.7610 | (121.1380, 122.2890) | (121.1380, 125.0500) | In1.Cu | 0.000/0.000 |
| 464 | IF_EN | F.Cu | 0.20 | 0.0612 | (121.1808, 94.0067) | (121.1375, 94.0500) | In1.Cu | 0.000/0.000 |
| 465 | IF_EN | F.Cu | 0.20 | 0.0110 | (130.0953, 116.0078) | (130.0875, 116.0000) | In1.Cu | 0.000/0.000 |
| 466 | IF_EN | F.Cu | 0.20 | 2.6615 | (130.0875, 116.0000) | (127.4260, 116.0000) | In1.Cu | 0.000/0.000 |
| 467 | IF_EN | F.Cu | 0.20 | 8.8933 | (127.4260, 116.0000) | (121.1380, 122.2890) | In1.Cu | 0.000/0.000 |
| 468 | IF_EN | F.Cu | 0.20 | 3.1476 | (130.0953, 119.1554) | (130.0953, 116.0078) | In1.Cu | 0.550/0.550 |
| 469 | IF_EN | F.Cu | 0.20 | 1.3560 | (123.4900, 110.7070) | (123.4900, 112.0630) | In1.Cu | 0.000/0.000 |
| 470 | IF_EN | F.Cu | 0.20 | 5.5671 | (123.4900, 112.0630) | (127.4260, 116.0000) | In1.Cu | 0.000/0.000 |
| 471 | IF_EN | F.Cu | 0.20 | 0.6940 | (121.1380, 109.0500) | (121.8320, 109.0500) | In1.Cu | 0.000/0.000 |
| 472 | IF_EN | F.Cu | 0.20 | 1.2869 | (122.4677, 94.0067) | (121.1808, 94.0067) | In1.Cu | 0.550/0.550 |
| 475 | IF_EN | In2.Cu | 0.20 | 3.0339 | (136.7132, 109.8517) | (134.5679, 111.9970) | In1.Cu | 0.000/0.000 |
| 476 | IF_EN | In2.Cu | 0.20 | 3.4851 | (134.5679, 115.4821) | (134.5679, 111.9970) | In1.Cu | 0.000/0.000 |
| 477 | IF_EN | In2.Cu | 0.20 | 2.8047 | (130.0953, 117.1500) | (132.9000, 117.1500) | In1.Cu | 0.000/0.000 |
| 478 | IF_EN | In2.Cu | 0.20 | 2.0054 | (130.0953, 119.1554) | (130.0953, 117.1500) | In1.Cu | 0.550/0.550 |
| 479 | IF_EN | In2.Cu | 0.20 | 13.7832 | (134.5679, 111.9970) | (124.8217, 102.2508) | In1.Cu | 0.000/0.000 |
| 480 | IF_EN | In2.Cu | 0.20 | 1.6751 | (138.3883, 109.8517) | (136.7132, 109.8517) | In1.Cu | 0.000/0.000 |
| 481 | IF_EN | In2.Cu | 0.20 | 3.3291 | (124.8217, 96.3607) | (122.4677, 94.0067) | In1.Cu | 0.550/0.550 |
| 482 | IF_EN | In2.Cu | 0.20 | 1.6287 | (139.5400, 108.7000) | (138.3883, 109.8517) | In1.Cu | 1.100/1.100 |
| 483 | IF_EN | In2.Cu | 0.20 | 5.8901 | (124.8217, 102.2508) | (124.8217, 96.3607) | In1.Cu | 0.000/0.000 |
| 484 | IF_EN | In2.Cu | 0.20 | 2.3588 | (132.9000, 117.1500) | (134.5679, 115.4821) | In1.Cu | 0.000/0.000 |
| 485 | HOST_ADS_CS2_N | F.Cu | 0.20 | 2.3306 | (127.9370, 127.5480) | (129.5850, 125.9000) | In1.Cu | 0.000/0.000 |
| 486 | HOST_ADS_CS2_N | F.Cu | 0.20 | 0.1061 | (130.2283, 125.7177) | (130.2283, 125.6116) | In1.Cu | 0.106/0.106 |
| 487 | HOST_ADS_CS2_N | F.Cu | 0.20 | 0.3820 | (127.9370, 127.9300) | (127.9370, 127.5480) | In1.Cu | 0.000/0.000 |
| 488 | HOST_ADS_CS2_N | F.Cu | 0.20 | 0.2578 | (130.0460, 125.9000) | (130.2283, 125.7177) | In1.Cu | 0.258/0.258 |
| 489 | HOST_ADS_CS2_N | F.Cu | 0.20 | 0.7045 | (126.8625, 128.3000) | (127.5670, 128.3000) | In1.Cu | 0.000/0.000 |
| 490 | HOST_ADS_CS2_N | F.Cu | 0.20 | 0.4610 | (129.5850, 125.9000) | (130.0460, 125.9000) | In1.Cu | 0.287/0.287 |
| 491 | HOST_ADS_CS2_N | F.Cu | 0.20 | 1.5415 | (130.0460, 125.9000) | (131.5875, 125.9000) | In1.Cu | 0.651/0.651 |
| 492 | HOST_ADS_CS2_N | F.Cu | 0.20 | 0.5233 | (127.5670, 128.3000) | (127.9370, 127.9300) | In1.Cu | 0.000/0.000 |
| 494 | HOST_ADS_CS2_N | In2.Cu | 0.20 | 7.5999 | (137.0000, 111.2400) | (137.0000, 118.8399) | In1.Cu | 1.101/1.101 |
| 495 | HOST_ADS_CS2_N | In2.Cu | 0.20 | 8.9095 | (136.5283, 118.8399) | (130.2283, 125.1399) | In1.Cu | 0.110/0.110 |
| 496 | HOST_ADS_CS2_N | In2.Cu | 0.20 | 0.5000 | (137.0283, 118.8399) | (136.5283, 118.8399) | In1.Cu | 0.000/0.000 |
| 497 | HOST_ADS_CS2_N | In2.Cu | 0.20 | 0.4717 | (130.2283, 125.1399) | (130.2283, 125.6116) | In1.Cu | 0.472/0.472 |
| 498 | HOST_ADS_CS3_N | F.Cu | 0.20 | 1.2799 | (125.5826, 127.6500) | (126.8625, 127.6500) | In1.Cu | 0.000/0.000 |
| 499 | HOST_ADS_CS3_N | F.Cu | 0.20 | 0.9232 | (131.5875, 128.3000) | (130.9347, 128.9528) | In1.Cu | 0.000/0.000 |
| 500 | HOST_ADS_CS3_N | F.Cu | 0.20 | 1.4037 | (124.5900, 128.6426) | (125.5826, 127.6500) | In1.Cu | 0.550/0.550 |
| 501 | HOST_ADS_CS3_N | F.Cu | 0.20 | 0.7814 | (130.9347, 128.9528) | (130.1533, 128.9528) | In1.Cu | 0.550/0.550 |
| 504 | HOST_ADS_CS3_N | B.Cu | 0.20 | 5.2531 | (130.1533, 128.9528) | (124.9002, 128.9528) | In2.Cu | 0.697/0.550 |
| 505 | HOST_ADS_CS3_N | B.Cu | 0.20 | 0.4387 | (124.9002, 128.9528) | (124.5900, 128.6426) | In2.Cu | 0.439/0.439 |
| 506 | HOST_ADS_CS3_N | In2.Cu | 0.20 | 1.9000 | (139.5620, 119.7748) | (137.6620, 119.7748) | In1.Cu | 0.000/0.000 |
| 507 | HOST_ADS_CS3_N | In2.Cu | 0.20 | 0.1268 | (130.2620, 128.8748) | (130.3620, 128.9528) | In1.Cu | 0.127/0.127 |
| 508 | HOST_ADS_CS3_N | In2.Cu | 0.20 | 0.5000 | (129.6620, 127.7748) | (129.6620, 128.2748) | In1.Cu | 0.000/0.000 |
| 509 | HOST_ADS_CS3_N | In2.Cu | 0.20 | 11.3137 | (137.6620, 119.7748) | (129.6620, 127.7748) | In1.Cu | 0.000/0.000 |
| 510 | HOST_ADS_CS3_N | In2.Cu | 0.20 | 0.8485 | (129.6620, 128.2748) | (130.2620, 128.8748) | In1.Cu | 0.556/0.556 |
| 511 | HOST_ADS_CS3_N | In2.Cu | 0.20 | 8.5348 | (139.5400, 111.2400) | (139.5400, 119.7748) | In1.Cu | 1.101/1.101 |
| 512 | HOST_ADS_CS3_N | In2.Cu | 0.20 | 0.2087 | (130.3620, 128.9528) | (130.1533, 128.9528) | In1.Cu | 0.209/0.209 |
| 513 | MARK_OUT | F.Cu | 0.20 | 1.8000 | (101.6125, 64.4000) | (101.6125, 62.6000) | In1.Cu | 0.000/0.000 |
| 514 | MARK_OUT | F.Cu | 0.20 | 0.1521 | (101.6125, 62.6000) | (101.6375, 62.4500) | In1.Cu | 0.000/0.000 |
| 515 | MARK_OUT | F.Cu | 0.20 | 0.2828 | (101.4125, 64.6000) | (101.6125, 64.4000) | In1.Cu | 0.000/0.000 |
| 516 | ADS_CS3_N | F.Cu | 0.20 | 1.2570 | (109.2875, 107.2000) | (108.3987, 108.0888) | In1.Cu | 0.228/0.228 |
| 517 | ADS_CS3_N | F.Cu | 0.20 | 0.3655 | (108.3987, 108.0888) | (108.0332, 108.0888) | In1.Cu | 0.366/0.366 |
| 518 | ADS_CS3_N | F.Cu | 0.20 | 2.0771 | (115.6188, 127.9967) | (117.0875, 126.5280) | In1.Cu | 0.550/0.550 |
| 519 | ADS_CS3_N | F.Cu | 0.20 | 0.3075 | (118.0000, 141.2200) | (118.0000, 140.9125) | In1.Cu | 0.000/0.000 |
| 520 | ADS_CS3_N | F.Cu | 0.20 | 3.2244 | (120.2800, 143.5000) | (118.0000, 141.2200) | In1.Cu | 1.101/1.101 |
| 521 | ADS_CS3_N | F.Cu | 0.20 | 0.1280 | (117.0875, 126.5280) | (117.0875, 126.4000) | In1.Cu | 0.000/0.000 |
| 525 | ADS_CS3_N | B.Cu | 0.20 | 6.8280 | (107.7716, 126.9775) | (114.5996, 126.9775) | In2.Cu | 6.008/5.457 |
| 526 | ADS_CS3_N | B.Cu | 0.20 | 1.4414 | (114.5996, 126.9775) | (115.6188, 127.9967) | In2.Cu | 0.755/0.550 |
| 527 | ADS_CS3_N | In2.Cu | 0.20 | 0.9011 | (117.2255, 144.6517) | (116.5883, 144.0145) | In1.Cu | 0.000/0.000 |
| 528 | ADS_CS3_N | In2.Cu | 0.20 | 2.4880 | (115.6929, 130.5588) | (115.6929, 128.0708) | In1.Cu | 0.476/0.476 |
| 529 | ADS_CS3_N | In2.Cu | 0.20 | 1.6287 | (120.2800, 143.5000) | (119.1283, 144.6517) | In1.Cu | 1.100/1.100 |
| 530 | ADS_CS3_N | In2.Cu | 0.20 | 1.3711 | (116.5883, 140.6458) | (115.6188, 139.6763) | In1.Cu | 0.000/0.000 |
| 531 | ADS_CS3_N | In2.Cu | 0.20 | 3.3687 | (116.5883, 144.0145) | (116.5883, 140.6458) | In1.Cu | 0.000/0.000 |
| 532 | ADS_CS3_N | In2.Cu | 0.20 | 0.1048 | (115.6188, 130.6329) | (115.6929, 130.5588) | In1.Cu | 0.000/0.000 |
| 533 | ADS_CS3_N | In2.Cu | 0.20 | 9.0434 | (115.6188, 139.6763) | (115.6188, 130.6329) | In1.Cu | 0.000/0.000 |
| 534 | ADS_CS3_N | In2.Cu | 0.20 | 1.9028 | (119.1283, 144.6517) | (117.2255, 144.6517) | In1.Cu | 0.000/0.000 |
| 535 | ADS_CS3_N | In2.Cu | 0.20 | 0.3700 | (108.0332, 126.7159) | (107.7716, 126.9775) | In1.Cu | 0.370/0.370 |
| 536 | ADS_CS3_N | In2.Cu | 0.20 | 0.1048 | (115.6929, 128.0708) | (115.6188, 127.9967) | In1.Cu | 0.105/0.105 |
| 537 | ADS_CS3_N | In2.Cu | 0.20 | 18.6271 | (108.0332, 108.0888) | (108.0332, 126.7159) | In1.Cu | 0.774/0.550 |
| 538 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 1.4899 | (102.4490, 100.3983) | (101.3955, 101.4518) | In1.Cu | 0.779/0.779 |
| 539 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 4.0000 | (101.3955, 100.8491) | (101.3955, 96.8491) | In1.Cu | 1.101/0.551 |
| 540 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 1.1915 | (111.1125, 100.8085) | (111.1125, 102.0000) | In1.Cu | 0.368/0.368 |
| 541 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 1.9422 | (104.3912, 100.3983) | (102.4490, 100.3983) | In1.Cu | 0.000/0.000 |
| 542 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 0.4974 | (104.7429, 100.7500) | (104.3912, 100.3983) | In1.Cu | 0.000/0.000 |
| 543 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 1.1000 | (111.1125, 107.2000) | (111.1125, 108.3000) | In1.Cu | 0.000/0.000 |
| 544 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 0.2254 | (110.9531, 100.6491) | (111.1125, 100.8085) | In1.Cu | 0.225/0.225 |
| 545 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 0.7750 | (109.2880, 109.8000) | (109.2880, 109.0250) | In1.Cu | 0.000/0.000 |
| 546 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 2.6000 | (111.1125, 107.2000) | (111.1125, 104.6000) | In1.Cu | 0.000/0.000 |
| 547 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 0.9196 | (105.6625, 100.7500) | (104.7429, 100.7500) | In1.Cu | 0.000/0.000 |
| 548 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 2.6000 | (111.1125, 102.0000) | (111.1125, 104.6000) | In1.Cu | 0.000/0.000 |
| 549 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 0.5657 | (111.1125, 108.3000) | (110.7125, 108.7000) | In1.Cu | 0.000/0.000 |
| 550 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 0.4593 | (109.6125, 108.7000) | (109.2880, 109.0250) | In1.Cu | 0.000/0.000 |
| 551 | ADS_CS_LOCAL_N | F.Cu | 0.20 | 1.1000 | (110.7125, 108.7000) | (109.6125, 108.7000) | In1.Cu | 0.000/0.000 |
| 557 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 0.4243 | (112.0955, 94.0491) | (112.3955, 93.7491) | In2.Cu | 0.000/0.000 |
| 558 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 0.4243 | (101.3955, 96.8491) | (101.0955, 96.5491) | In2.Cu | 0.424/0.424 |
| 559 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 2.4042 | (101.0955, 95.7491) | (102.7955, 94.0491) | In2.Cu | 0.000/0.000 |
| 560 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 0.7071 | (115.3955, 93.7491) | (115.8955, 94.2491) | In2.Cu | 0.493/0.493 |
| 561 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 0.2828 | (115.8955, 96.7491) | (115.6955, 96.9491) | In2.Cu | 0.283/0.283 |
| 562 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 0.8000 | (101.0955, 96.5491) | (101.0955, 95.7491) | In2.Cu | 0.162/0.162 |
| 563 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 3.0000 | (112.3955, 93.7491) | (115.3955, 93.7491) | In2.Cu | 0.364/0.364 |
| 564 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 9.3000 | (102.7955, 94.0491) | (112.0955, 94.0491) | In2.Cu | 0.000/0.000 |
| 565 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 0.6027 | (101.3955, 101.4518) | (101.3955, 100.8491) | In2.Cu | 0.603/0.603 |
| 566 | ADS_CS_LOCAL_N | B.Cu | 0.20 | 2.5000 | (115.8955, 94.2491) | (115.8955, 96.7491) | In2.Cu | 0.316/0.316 |
| 567 | ADS_CS_LOCAL_N | In2.Cu | 0.20 | 1.0424 | (111.9955, 100.6491) | (110.9531, 100.6491) | In1.Cu | 0.550/0.550 |
| 568 | ADS_CS_LOCAL_N | In2.Cu | 0.20 | 5.2326 | (115.6955, 96.9491) | (111.9955, 100.6491) | In1.Cu | 0.550/0.550 |
| 569 | CONTACT_1 | F.Cu | 0.20 | 3.0615 | (70.0875, 125.0000) | (67.0260, 125.0000) | In1.Cu | 1.974/1.974 |
| 570 | CONTACT_2 | F.Cu | 0.20 | 3.0615 | (70.0875, 115.0000) | (67.0260, 115.0000) | In1.Cu | 1.974/1.974 |
| 571 | CONTACT_BIAS | F.Cu | 0.20 | 3.0615 | (67.0260, 65.0000) | (70.0875, 65.0000) | In1.Cu | 1.974/1.974 |
| 572 | REF_FILTERED | F.Cu | 0.20 | 4.0500 | (88.6000, 133.5500) | (92.6500, 133.5500) | In1.Cu | 0.000/0.000 |
| 573 | REF_FILTERED | F.Cu | 0.20 | 0.9000 | (88.0500, 135.0000) | (88.0500, 134.1000) | In1.Cu | 0.000/0.000 |
| 574 | REF_FILTERED | F.Cu | 0.20 | 0.9120 | (93.4500, 135.9500) | (94.3620, 135.9500) | In1.Cu | 0.000/0.000 |
| 575 | REF_FILTERED | F.Cu | 0.20 | 1.6000 | (93.0500, 133.9500) | (93.0500, 135.5500) | In1.Cu | 0.000/0.000 |
| 576 | REF_FILTERED | F.Cu | 0.20 | 0.7778 | (88.0500, 134.1000) | (88.6000, 133.5500) | In1.Cu | 0.000/0.000 |
| 577 | REF_FILTERED | F.Cu | 0.20 | 2.4604 | (94.3620, 135.9500) | (94.5880, 138.4000) | In1.Cu | 0.000/0.000 |
| 578 | REF_FILTERED | F.Cu | 0.20 | 0.5657 | (92.6500, 133.5500) | (93.0500, 133.9500) | In1.Cu | 0.000/0.000 |
| 579 | REF_FILTERED | F.Cu | 0.20 | 3.6120 | (84.4380, 135.0000) | (88.0500, 135.0000) | In1.Cu | 0.000/0.000 |
| 580 | REF_FILTERED | F.Cu | 0.20 | 8.5260 | (75.9120, 135.0000) | (84.4380, 135.0000) | In1.Cu | 0.000/0.000 |
| 581 | REF_FILTERED | F.Cu | 0.20 | 0.5657 | (93.0500, 135.5500) | (93.4500, 135.9500) | In1.Cu | 0.000/0.000 |
| 582 | REF_FILTERED | F.Cu | 0.20 | 2.6000 | (88.0500, 135.0000) | (88.0500, 137.6000) | In1.Cu | 0.000/0.000 |
| 583 | REF_BUF | F.Cu | 0.20 | 1.6971 | (95.1400, 137.1000) | (96.3400, 138.3000) | In1.Cu | 0.550/0.550 |
| 584 | REF_BUF | F.Cu | 0.20 | 1.1280 | (89.1416, 108.2880) | (89.1416, 109.4160) | In1.Cu | 0.000/0.000 |
| 585 | REF_BUF | F.Cu | 0.20 | 8.2000 | (98.5000, 147.0000) | (98.5000, 138.8000) | In1.Cu | 0.000/0.000 |
| 586 | REF_BUF | F.Cu | 0.20 | 2.5513 | (89.1416, 109.4160) | (87.3375, 111.2200) | In1.Cu | 0.000/0.000 |
| 587 | REF_BUF | F.Cu | 0.20 | 0.0414 | (91.7587, 105.7120) | (91.7173, 105.7120) | In1.Cu | 0.000/0.000 |
| 588 | REF_BUF | F.Cu | 0.20 | 3.6428 | (91.7173, 105.7120) | (89.1416, 108.2880) | In1.Cu | 0.000/0.000 |
| 589 | REF_BUF | F.Cu | 0.20 | 0.1700 | (98.2000, 138.5000) | (98.0625, 138.4000) | In1.Cu | 0.000/0.000 |
| 590 | REF_BUF | F.Cu | 0.20 | 1.6500 | (98.0625, 138.4000) | (96.4125, 138.4000) | In1.Cu | 0.000/0.000 |
| 591 | REF_BUF | F.Cu | 0.20 | 0.0413 | (91.8000, 105.7120) | (91.7587, 105.7120) | In1.Cu | 0.000/0.000 |
| 592 | REF_BUF | F.Cu | 0.20 | 4.8080 | (101.4620, 135.0000) | (98.0625, 138.4000) | In1.Cu | 0.000/0.000 |
| 593 | REF_BUF | F.Cu | 0.20 | 0.4243 | (98.5000, 138.8000) | (98.2000, 138.5000) | In1.Cu | 0.000/0.000 |
| 594 | REF_BUF | F.Cu | 0.20 | 3.0993 | (87.3375, 111.2200) | (84.2382, 111.2200) | In1.Cu | 0.550/0.550 |
| 595 | REF_BUF | F.Cu | 0.20 | 0.1235 | (96.3400, 138.3000) | (96.4125, 138.4000) | In1.Cu | 0.000/0.000 |
| 598 | REF_BUF | B.Cu | 0.20 | 1.8385 | (82.5400, 122.0000) | (83.8400, 123.3000) | In2.Cu | 1.100/1.100 |
| 599 | REF_BUF | B.Cu | 0.20 | 15.9806 | (83.8400, 125.8000) | (95.1400, 137.1000) | In2.Cu | 0.550/0.550 |
| 600 | REF_BUF | B.Cu | 0.20 | 2.5000 | (83.8400, 123.3000) | (83.8400, 125.8000) | In2.Cu | 1.217/1.217 |
| 601 | REF_BUF | In2.Cu | 0.20 | 9.0820 | (84.2382, 111.2200) | (84.2382, 120.3020) | In1.Cu | 0.550/0.550 |
| 602 | REF_BUF | In2.Cu | 0.20 | 2.4015 | (84.2382, 120.3020) | (82.5400, 122.0000) | In1.Cu | 1.100/1.100 |
| 603 | CONTACT_REF | F.Cu | 0.20 | 3.0615 | (67.0260, 135.0000) | (70.0875, 135.0000) | In1.Cu | 1.974/1.974 |
| 604 | INPUT_RMID_REF | F.Cu | 0.20 | 2.1750 | (74.0875, 135.0000) | (71.9125, 135.0000) | In1.Cu | 0.000/0.000 |
| 605 | BIASOUT | F.Cu | 0.20 | 0.5623 | (96.5169, 95.3925) | (95.9546, 95.3925) | In1.Cu | 0.000/0.000 |
| 606 | BIASOUT | F.Cu | 0.20 | 4.8625 | (75.9125, 65.0000) | (75.9125, 69.8625) | In1.Cu | 0.000/0.000 |
| 607 | BIASOUT | F.Cu | 0.20 | 0.6034 | (91.6608, 89.4267) | (92.0875, 89.0000) | In1.Cu | 0.000/0.000 |
| 608 | BIASOUT | F.Cu | 0.20 | 22.8219 | (75.9125, 69.8625) | (92.0500, 86.0000) | In1.Cu | 0.000/0.000 |
| 609 | BIASOUT | F.Cu | 0.20 | 2.3062 | (91.2341, 92.1596) | (91.2341, 89.8534) | In1.Cu | 0.550/0.550 |
| 610 | BIASOUT | F.Cu | 0.20 | 0.7095 | (95.4193, 94.8572) | (95.4193, 94.1477) | In1.Cu | 0.550/0.550 |
| 611 | BIASOUT | F.Cu | 0.20 | 0.3297 | (96.7500, 95.1594) | (96.5169, 95.3925) | In1.Cu | 0.000/0.000 |
| 612 | BIASOUT | F.Cu | 0.20 | 0.6034 | (91.2341, 89.8534) | (91.6608, 89.4267) | In1.Cu | 0.000/0.000 |
| 613 | BIASOUT | F.Cu | 0.20 | 0.7570 | (95.9546, 95.3925) | (95.4193, 94.8572) | In1.Cu | 0.000/0.000 |
| 614 | BIASOUT | F.Cu | 0.20 | 0.8219 | (96.7500, 94.3375) | (96.7500, 95.1594) | In1.Cu | 0.000/0.000 |
| 615 | BIASOUT | F.Cu | 0.20 | 3.0375 | (92.0500, 89.0375) | (92.0500, 86.0000) | In1.Cu | 0.000/0.000 |
| 618 | BIASOUT | B.Cu | 0.20 | 2.2451 | (92.8216, 93.7471) | (91.2341, 92.1596) | In2.Cu | 0.550/0.550 |
| 619 | BIASOUT | B.Cu | 0.20 | 0.5665 | (95.4193, 94.1477) | (95.0187, 93.7471) | In2.Cu | 0.567/0.567 |
| 620 | BIASOUT | B.Cu | 0.20 | 2.1971 | (95.0187, 93.7471) | (92.8216, 93.7471) | In2.Cu | 0.556/0.556 |
| 621 | BIAS_LIMIT_MID | F.Cu | 0.20 | 2.1750 | (71.9125, 65.0000) | (74.0875, 65.0000) | In1.Cu | 0.000/0.000 |
| 622 | EEG2 | F.Cu | 0.20 | 0.3825 | (87.7622, 108.9055) | (87.7622, 109.2880) | In1.Cu | 0.000/0.000 |
| 623 | EEG2 | F.Cu | 0.20 | 0.8831 | (76.7956, 115.0000) | (75.9125, 115.0000) | In1.Cu | 0.000/0.000 |
| 624 | EEG2 | F.Cu | 0.20 | 0.4243 | (93.3600, 102.7500) | (93.0600, 102.4500) | In1.Cu | 0.424/0.424 |
| 625 | EEG2 | F.Cu | 0.20 | 0.3302 | (81.7103, 110.5523) | (81.4768, 110.3188) | In1.Cu | 0.000/0.000 |
| 626 | EEG2 | F.Cu | 0.20 | 0.8748 | (81.4768, 109.6186) | (82.0954, 109.0000) | In1.Cu | 0.000/0.000 |
| 627 | EEG2 | F.Cu | 0.20 | 4.7874 | (86.4977, 110.5523) | (81.7103, 110.5523) | In1.Cu | 0.000/0.000 |
| 628 | EEG2 | F.Cu | 0.20 | 2.1953 | (88.0500, 109.0000) | (86.4977, 110.5523) | In1.Cu | 0.000/0.000 |
| 629 | EEG2 | F.Cu | 0.20 | 2.3421 | (82.0954, 109.0000) | (84.4375, 109.0000) | In1.Cu | 0.000/0.000 |
| 630 | EEG2 | F.Cu | 0.20 | 0.0180 | (87.7622, 108.9055) | (87.7495, 108.9182) | In1.Cu | 0.000/0.000 |
| 631 | EEG2 | F.Cu | 0.20 | 6.6202 | (81.4768, 110.3188) | (76.7956, 115.0000) | In1.Cu | 0.000/0.000 |
| 632 | EEG2 | F.Cu | 0.20 | 0.3822 | (87.7495, 108.9182) | (87.7495, 109.3004) | In1.Cu | 0.000/0.000 |
| 633 | EEG2 | F.Cu | 0.20 | 0.8539 | (93.4836, 102.7500) | (94.3375, 102.7500) | In1.Cu | 0.039/0.039 |
| 634 | EEG2 | F.Cu | 0.20 | 0.7002 | (81.4768, 110.3188) | (81.4768, 109.6186) | In1.Cu | 0.000/0.000 |
| 635 | EEG2 | F.Cu | 0.20 | 0.3825 | (87.7622, 108.5230) | (87.7622, 108.9055) | In1.Cu | 0.000/0.000 |
| 636 | EEG2 | F.Cu | 0.20 | 0.1236 | (93.4836, 102.7500) | (93.3600, 102.7500) | In1.Cu | 0.124/0.124 |
| 637 | EEG2 | F.Cu | 0.20 | 2.6474 | (89.6342, 106.6510) | (87.7622, 108.5230) | In1.Cu | 0.550/0.550 |
| 640 | EEG2 | In2.Cu | 0.20 | 0.7747 | (93.0600, 102.4500) | (93.0600, 103.2247) | In1.Cu | 0.550/0.550 |
| 641 | EEG2 | In2.Cu | 0.20 | 4.6510 | (89.6342, 106.6510) | (92.9227, 103.3620) | In1.Cu | 0.550/0.550 |
| 642 | EEG2 | In2.Cu | 0.20 | 0.1942 | (93.0600, 103.2247) | (92.9227, 103.3620) | In1.Cu | 0.000/0.000 |
| 643 | REF_BUF_DRV | F.Cu | 0.20 | 0.2008 | (96.8893, 135.0000) | (96.7473, 134.8580) | In1.Cu | 0.201/0.201 |
| 644 | REF_BUF_DRV | F.Cu | 0.20 | 1.6482 | (98.5375, 135.0000) | (96.8893, 135.0000) | In1.Cu | 0.390/0.390 |
| 645 | REF_BUF_DRV | F.Cu | 0.20 | 0.7692 | (94.3625, 134.0500) | (94.9063, 133.5060) | In1.Cu | 0.338/0.338 |
| 646 | REF_BUF_DRV | F.Cu | 0.20 | 0.1547 | (96.7473, 134.8580) | (96.6375, 134.9670) | In1.Cu | 0.155/0.155 |
| 647 | REF_BUF_DRV | F.Cu | 0.20 | 0.2590 | (94.9063, 133.5060) | (94.9063, 133.2470) | In1.Cu | 0.259/0.259 |
| 648 | REF_BUF_DRV | F.Cu | 0.20 | 0.9830 | (96.6375, 134.9670) | (96.6375, 135.9500) | In1.Cu | 0.431/0.431 |
| 651 | REF_BUF_DRV | In2.Cu | 0.20 | 2.2779 | (94.9063, 133.2470) | (96.5167, 134.8580) | In1.Cu | 0.914/0.550 |
| 652 | REF_BUF_DRV | In2.Cu | 0.20 | 0.2306 | (96.5167, 134.8580) | (96.7473, 134.8580) | In1.Cu | 0.231/0.231 |
| 653 | ADS_DRDY_N | F.Cu | 0.20 | 4.5000 | (142.0000, 125.6000) | (137.5000, 125.6000) | In1.Cu | 0.550/0.550 |
| 654 | ADS_DRDY_N | F.Cu | 0.20 | 1.0250 | (122.1625, 110.3500) | (121.1375, 110.3500) | In1.Cu | 0.443/0.443 |
| 655 | ADS_DRDY_N | F.Cu | 0.20 | 0.5000 | (116.5875, 116.5000) | (116.5875, 117.0000) | In1.Cu | 0.000/0.000 |
| 656 | ADS_DRDY_N | F.Cu | 0.20 | 0.0707 | (121.1875, 110.3000) | (121.1375, 110.3500) | In1.Cu | 0.000/0.000 |
| 657 | ADS_DRDY_N | F.Cu | 0.20 | 1.1000 | (105.6625, 96.7500) | (104.5625, 96.7500) | In1.Cu | 0.550/0.550 |
| 658 | ADS_DRDY_N | F.Cu | 0.20 | 0.1414 | (122.2625, 110.4500) | (122.1625, 110.3500) | In1.Cu | 0.141/0.141 |
| 659 | ADS_DRDY_N | F.Cu | 0.20 | 0.5000 | (122.3875, 111.4000) | (122.3875, 110.9000) | In1.Cu | 0.500/0.500 |
| 660 | ADS_DRDY_N | F.Cu | 0.20 | 0.8485 | (122.3875, 110.9000) | (121.7875, 110.3000) | In1.Cu | 0.849/0.849 |
| 661 | ADS_DRDY_N | F.Cu | 0.20 | 0.7071 | (116.5875, 117.0000) | (117.0875, 117.5000) | In1.Cu | 0.550/0.550 |
| 662 | ADS_DRDY_N | F.Cu | 0.20 | 0.6000 | (121.7875, 110.3000) | (121.1875, 110.3000) | In1.Cu | 0.055/0.055 |
| 668 | ADS_DRDY_N | B.Cu | 0.20 | 2.2627 | (106.9625, 96.7500) | (108.5625, 98.3500) | In2.Cu | 1.306/0.758 |
| 669 | ADS_DRDY_N | B.Cu | 0.20 | 8.9095 | (115.9625, 98.2500) | (122.2625, 104.5500) | In2.Cu | 0.991/0.991 |
| 670 | ADS_DRDY_N | B.Cu | 0.20 | 2.1625 | (117.1875, 117.6000) | (119.3500, 117.6000) | In2.Cu | 0.903/0.903 |
| 671 | ADS_DRDY_N | B.Cu | 0.20 | 20.0818 | (137.5000, 125.6000) | (123.3000, 111.4000) | In2.Cu | 2.944/0.991 |
| 672 | ADS_DRDY_N | B.Cu | 0.20 | 4.2957 | (119.3500, 117.6000) | (122.3875, 114.5625) | In2.Cu | 0.991/0.991 |
| 673 | ADS_DRDY_N | B.Cu | 0.20 | 0.9125 | (123.3000, 111.4000) | (122.3875, 111.4000) | In2.Cu | 0.550/0.550 |
| 674 | ADS_DRDY_N | B.Cu | 0.20 | 2.4000 | (104.5625, 96.7500) | (106.9625, 96.7500) | In2.Cu | 0.550/0.550 |
| 675 | ADS_DRDY_N | B.Cu | 0.20 | 0.1414 | (117.0875, 117.5000) | (117.1875, 117.6000) | In2.Cu | 0.141/0.141 |
| 676 | ADS_DRDY_N | B.Cu | 0.20 | 0.6000 | (115.3625, 98.2500) | (115.9625, 98.2500) | In2.Cu | 0.000/0.000 |
| 677 | ADS_DRDY_N | B.Cu | 0.20 | 5.9000 | (122.2625, 104.5500) | (122.2625, 110.4500) | In2.Cu | 0.550/0.550 |
| 678 | ADS_DRDY_N | B.Cu | 0.20 | 3.1625 | (122.3875, 114.5625) | (122.3875, 111.4000) | In2.Cu | 0.550/0.550 |
| 679 | ADS_DRDY_N | B.Cu | 0.20 | 0.1414 | (115.2625, 98.3500) | (115.3625, 98.2500) | In2.Cu | 0.000/0.000 |
| 680 | ADS_DRDY_N | B.Cu | 0.20 | 6.7000 | (108.5625, 98.3500) | (115.2625, 98.3500) | In2.Cu | 3.921/2.930 |
| 681 | MARK_PU | F.Cu | 0.20 | 3.7716 | (96.9375, 56.9861) | (94.2706, 54.3192) | In1.Cu | 0.000/0.000 |
| 682 | MARK_PU | F.Cu | 0.20 | 0.5139 | (96.9375, 57.5000) | (96.9375, 56.9861) | In1.Cu | 0.000/0.000 |
| 683 | MARK_PU | F.Cu | 0.20 | 0.4084 | (94.7987, 61.1112) | (95.0875, 61.4000) | In1.Cu | 0.000/0.000 |
| 684 | MARK_PU | F.Cu | 0.20 | 1.0109 | (93.7878, 61.1112) | (94.7987, 61.1112) | In1.Cu | 0.550/0.550 |
| 685 | MARK_PU | F.Cu | 0.20 | 1.6855 | (94.2706, 54.3192) | (92.5851, 54.3192) | In1.Cu | 0.550/0.550 |
| 688 | MARK_PU | In2.Cu | 0.20 | 1.7007 | (92.5851, 54.3192) | (93.7877, 55.5218) | In1.Cu | 0.550/0.550 |
| 689 | MARK_PU | In2.Cu | 0.20 | 5.5894 | (93.7878, 55.5218) | (93.7878, 61.1112) | In1.Cu | 0.550/0.550 |
| 690 | MARK_IN | F.Cu | 0.20 | 1.0500 | (96.9125, 61.4000) | (96.9125, 62.4500) | In1.Cu | 0.000/0.000 |
| 691 | MARK_IN | F.Cu | 0.20 | 1.0942 | (89.0875, 63.0000) | (88.3138, 62.2263) | In1.Cu | 0.000/0.000 |
| 692 | MARK_IN | F.Cu | 0.20 | 0.6744 | (88.3138, 62.2263) | (87.6394, 62.2263) | In1.Cu | 0.550/0.550 |
| 693 | MARK_IN | F.Cu | 0.20 | 1.1713 | (96.9125, 62.4500) | (96.0843, 63.2782) | In1.Cu | 0.000/0.000 |
| 694 | MARK_IN | F.Cu | 0.20 | 1.0500 | (96.0843, 63.2782) | (95.0343, 63.2782) | In1.Cu | 0.000/0.000 |
| 695 | MARK_IN | F.Cu | 0.20 | 2.1752 | (95.0343, 63.2782) | (92.8591, 63.2782) | In1.Cu | 0.550/0.550 |
| 698 | MARK_IN | B.Cu | 0.20 | 0.7221 | (88.1500, 64.1500) | (87.6394, 63.6394) | In2.Cu | 0.000/0.000 |
| 699 | MARK_IN | B.Cu | 0.20 | 1.4131 | (87.6394, 63.6394) | (87.6394, 62.2263) | In2.Cu | 0.550/0.550 |
| 700 | MARK_IN | B.Cu | 0.20 | 1.2329 | (92.8591, 63.2782) | (91.9873, 64.1500) | In2.Cu | 0.550/0.550 |
| 701 | MARK_IN | B.Cu | 0.20 | 3.8373 | (91.9873, 64.1500) | (88.1500, 64.1500) | In2.Cu | 0.000/0.000 |
| 702 | MARK_IN | In2.Cu | 0.20 | 4.8657 | (88.0000, 61.8657) | (88.0000, 57.0000) | In1.Cu | 1.308/1.250 |
| 703 | MARK_IN | In2.Cu | 0.20 | 0.5100 | (87.6394, 62.2263) | (88.0000, 61.8657) | In1.Cu | 0.510/0.510 |
| 704 | INPUT_RMID_5 | F.Cu | 0.20 | 2.1750 | (74.0875, 85.0000) | (71.9125, 85.0000) | In1.Cu | 0.000/0.000 |
| 705 | EEG5 | F.Cu | 0.20 | 0.4524 | (84.4375, 97.0000) | (84.4375, 96.5476) | In1.Cu | 0.000/0.000 |
| 706 | EEG5 | F.Cu | 0.20 | 0.3215 | (93.4934, 99.7500) | (93.2661, 99.5227) | In1.Cu | 0.000/0.000 |
| 707 | EEG5 | F.Cu | 0.20 | 0.1500 | (88.0500, 97.0000) | (88.0500, 97.1500) | In1.Cu | 0.000/0.000 |
| 708 | EEG5 | F.Cu | 0.20 | 0.1500 | (89.5948, 98.6948) | (89.7448, 98.6948) | In1.Cu | 0.000/0.000 |
| 709 | EEG5 | F.Cu | 0.20 | 0.8441 | (94.3375, 99.7500) | (93.4934, 99.7500) | In1.Cu | 0.000/0.000 |
| 710 | EEG5 | F.Cu | 0.20 | 2.7814 | (92.5262, 98.6948) | (89.7448, 98.6948) | In1.Cu | 0.000/0.000 |
| 711 | EEG5 | F.Cu | 0.20 | 2.7145 | (75.9125, 87.7145) | (75.9125, 85.0000) | In1.Cu | 0.000/0.000 |
| 712 | EEG5 | F.Cu | 0.20 | 0.0880 | (93.2661, 99.5227) | (93.2661, 99.4347) | In1.Cu | 0.000/0.000 |
| 713 | EEG5 | F.Cu | 0.20 | 5.2340 | (83.3239, 93.2990) | (87.0249, 97.0000) | In1.Cu | 0.000/0.000 |
| 714 | EEG5 | F.Cu | 0.20 | 2.1847 | (88.0500, 97.1500) | (89.5948, 98.6948) | In1.Cu | 0.000/0.000 |
| 715 | EEG5 | F.Cu | 0.20 | 0.6992 | (82.7410, 94.8511) | (82.0418, 94.8511) | In1.Cu | 0.000/0.000 |
| 716 | EEG5 | F.Cu | 0.20 | 1.8269 | (81.4970, 93.2990) | (83.3239, 93.2990) | In1.Cu | 0.000/0.000 |
| 717 | EEG5 | F.Cu | 0.20 | 7.8977 | (81.4970, 93.2990) | (75.9125, 87.7145) | In1.Cu | 0.000/0.000 |
| 718 | EEG5 | F.Cu | 0.20 | 1.0251 | (87.0249, 97.0000) | (88.0500, 97.0000) | In1.Cu | 0.000/0.000 |
| 719 | EEG5 | F.Cu | 0.20 | 0.7705 | (82.0418, 94.8511) | (81.4970, 94.3063) | In1.Cu | 0.000/0.000 |
| 720 | EEG5 | F.Cu | 0.20 | 1.0464 | (93.2661, 99.4347) | (92.5262, 98.6948) | In1.Cu | 0.000/0.000 |
| 721 | EEG5 | F.Cu | 0.20 | 2.3992 | (84.4375, 96.5476) | (82.7410, 94.8511) | In1.Cu | 0.000/0.000 |
| 722 | EEG5 | F.Cu | 0.20 | 1.0073 | (81.4970, 94.3063) | (81.4970, 93.2990) | In1.Cu | 0.000/0.000 |
| 723 | CLKSEL | F.Cu | 0.20 | 2.0392 | (105.5581, 93.3544) | (107.0000, 91.9125) | In1.Cu | 0.550/0.550 |
| 724 | CLKSEL | F.Cu | 0.20 | 1.0747 | (102.2500, 94.3375) | (102.2500, 93.2628) | In1.Cu | 0.253/0.253 |
| 725 | CLKSEL | F.Cu | 0.20 | 1.0000 | (107.0000, 91.9125) | (107.0000, 90.9125) | In1.Cu | 0.000/0.000 |
| 726 | CLKSEL | F.Cu | 0.20 | 1.2124 | (106.1427, 86.5552) | (107.0000, 87.4125) | In1.Cu | 0.412/0.412 |
| 727 | CLKSEL | F.Cu | 0.20 | 0.3435 | (102.2500, 93.2628) | (102.4929, 93.0199) | In1.Cu | 0.344/0.344 |
| 728 | CLKSEL | F.Cu | 0.20 | 0.1758 | (105.9669, 86.5552) | (106.1427, 86.5552) | In1.Cu | 0.176/0.176 |
| 732 | CLKSEL | B.Cu | 0.20 | 4.6000 | (104.6581, 92.4552) | (104.6581, 87.8552) | In2.Cu | 0.000/0.000 |
| 733 | CLKSEL | B.Cu | 0.20 | 0.4731 | (102.4929, 93.0199) | (102.8274, 93.3544) | In2.Cu | 0.473/0.473 |
| 734 | CLKSEL | B.Cu | 0.20 | 1.2728 | (105.5581, 93.3552) | (104.6581, 92.4552) | In2.Cu | 0.551/0.551 |
| 735 | CLKSEL | B.Cu | 0.20 | 0.0772 | (105.9081, 86.6052) | (105.9669, 86.5552) | In2.Cu | 0.077/0.077 |
| 736 | CLKSEL | B.Cu | 0.20 | 2.7307 | (102.8274, 93.3544) | (105.5581, 93.3544) | In2.Cu | 0.659/0.550 |
| 737 | CLKSEL | B.Cu | 0.20 | 1.7678 | (104.6581, 87.8552) | (105.9081, 86.6052) | In2.Cu | 0.474/0.474 |
| 738 | VCAP2 | F.Cu | 0.15 | 0.0283 | (105.2300, 106.7200) | (105.2500, 106.7000) | In1.Cu | 0.000/0.000 |
| 739 | VCAP2 | F.Cu | 0.15 | 2.4800 | (102.7500, 106.7200) | (105.2300, 106.7200) | In1.Cu | 0.000/0.000 |
| 740 | VCAP2 | F.Cu | 0.15 | 1.0575 | (102.7500, 105.6625) | (102.7500, 106.7200) | In1.Cu | 0.000/0.000 |
| 741 | BUF_ADS_PWDN_N | F.Cu | 0.20 | 2.0732 | (120.3780, 111.0000) | (118.9120, 109.5340) | In1.Cu | 0.000/0.000 |
| 742 | BUF_ADS_PWDN_N | F.Cu | 0.20 | 0.1340 | (118.9120, 109.5340) | (118.9120, 109.4000) | In1.Cu | 0.000/0.000 |
| 743 | BUF_ADS_PWDN_N | F.Cu | 0.20 | 0.7595 | (121.1375, 111.0000) | (120.3780, 111.0000) | In1.Cu | 0.000/0.000 |
| 744 | ADS_PWDN_N | F.Cu | 0.20 | 1.1490 | (102.5433, 140.1000) | (103.3558, 140.9125) | In1.Cu | 0.550/0.550 |
| 745 | ADS_PWDN_N | F.Cu | 0.20 | 1.4226 | (113.4537, 104.3436) | (113.4537, 105.7662) | In1.Cu | 0.550/0.550 |
| 746 | ADS_PWDN_N | F.Cu | 0.20 | 0.2442 | (103.3558, 140.9125) | (103.6000, 140.9125) | In1.Cu | 0.000/0.000 |
| 747 | ADS_PWDN_N | F.Cu | 0.20 | 1.2550 | (105.6625, 102.7500) | (104.4075, 102.7500) | In1.Cu | 0.000/0.000 |
| 748 | ADS_PWDN_N | F.Cu | 0.20 | 5.1390 | (113.4537, 105.7662) | (117.0875, 109.4000) | In1.Cu | 0.000/0.000 |
| 749 | ADS_PWDN_N | F.Cu | 0.20 | 0.7084 | (104.4075, 102.7500) | (103.9066, 102.2491) | In1.Cu | 0.550/0.550 |
| 753 | ADS_PWDN_N | B.Cu | 0.20 | 2.9621 | (103.9066, 102.2491) | (106.0011, 104.3436) | In2.Cu | 2.962/2.962 |
| 754 | ADS_PWDN_N | B.Cu | 0.20 | 0.2753 | (101.5197, 144.6517) | (101.3250, 144.4570) | In2.Cu | 0.000/0.000 |
| 755 | ADS_PWDN_N | B.Cu | 0.20 | 7.4526 | (106.0011, 104.3436) | (113.4537, 104.3436) | In2.Cu | 3.813/2.364 |
| 756 | ADS_PWDN_N | B.Cu | 0.20 | 1.6287 | (115.2000, 143.5000) | (114.0483, 144.6517) | In2.Cu | 1.529/1.529 |
| 757 | ADS_PWDN_N | B.Cu | 0.20 | 3.1387 | (101.3250, 144.4570) | (101.3250, 141.3183) | In2.Cu | 0.000/0.000 |
| 758 | ADS_PWDN_N | B.Cu | 0.20 | 12.5286 | (114.0483, 144.6517) | (101.5197, 144.6517) | In2.Cu | 4.298/1.423 |
| 759 | ADS_PWDN_N | B.Cu | 0.20 | 1.7229 | (101.3250, 141.3183) | (102.5433, 140.1000) | In2.Cu | 0.550/0.550 |
| 760 | ADS_PWDN_N | In2.Cu | 0.20 | 0.9899 | (101.5433, 139.3646) | (102.2433, 140.0646) | In1.Cu | 0.283/0.283 |
| 761 | ADS_PWDN_N | In2.Cu | 0.20 | 0.5000 | (101.5433, 138.8646) | (101.5433, 139.3646) | In1.Cu | 0.000/0.000 |
| 762 | ADS_PWDN_N | In2.Cu | 0.20 | 0.2000 | (102.2433, 140.0646) | (102.4433, 140.0646) | In1.Cu | 0.200/0.200 |
| 763 | ADS_PWDN_N | In2.Cu | 0.20 | 1.8385 | (102.8433, 137.5646) | (101.5433, 138.8646) | In1.Cu | 0.000/0.000 |
| 764 | ADS_PWDN_N | In2.Cu | 0.20 | 34.1434 | (105.0787, 103.4212) | (105.0787, 137.5646) | In1.Cu | 0.000/0.000 |
| 765 | ADS_PWDN_N | In2.Cu | 0.20 | 1.6576 | (103.9066, 102.2491) | (105.0787, 103.4212) | In1.Cu | 0.550/0.550 |
| 766 | ADS_PWDN_N | In2.Cu | 0.20 | 2.2354 | (105.0787, 137.5646) | (102.8433, 137.5646) | In1.Cu | 0.000/0.000 |
| 767 | ADS_PWDN_N | In2.Cu | 0.20 | 0.1061 | (102.4433, 140.0646) | (102.5433, 140.1000) | In1.Cu | 0.106/0.106 |
| 768 | MARK | F.Cu | 0.20 | 14.4174 | (99.5875, 79.0174) | (99.5875, 64.6000) | In1.Cu | 0.000/0.000 |
| 769 | MARK | F.Cu | 0.20 | 1.8385 | (116.2875, 136.9000) | (117.5875, 138.2000) | In1.Cu | 0.550/0.550 |
| 770 | MARK | F.Cu | 0.20 | 11.3187 | (112.5875, 95.6000) | (112.5875, 84.2813) | In1.Cu | 1.101/1.101 |
| 771 | MARK | F.Cu | 0.20 | 0.8485 | (118.6875, 138.2000) | (119.2875, 138.8000) | In1.Cu | 0.000/0.000 |
| 772 | MARK | F.Cu | 0.20 | 8.7000 | (114.1875, 96.9000) | (114.1875, 105.6000) | In1.Cu | 1.101/0.550 |
| 773 | MARK | F.Cu | 0.20 | 0.7747 | (112.5875, 84.2813) | (113.1353, 83.7335) | In1.Cu | 0.550/0.550 |
| 774 | MARK | F.Cu | 0.20 | 9.3000 | (115.7875, 117.6000) | (115.7875, 126.9000) | In1.Cu | 1.101/0.550 |
| 775 | MARK | F.Cu | 0.20 | 1.1000 | (117.5875, 138.2000) | (118.6875, 138.2000) | In1.Cu | 0.000/0.000 |
| 776 | MARK | F.Cu | 0.20 | 2.1000 | (119.2875, 138.8000) | (119.2875, 140.9000) | In1.Cu | 0.550/0.550 |
| 777 | MARK | F.Cu | 0.20 | 6.6634 | (104.2992, 83.7291) | (99.5875, 79.0174) | In1.Cu | 0.550/0.550 |
| 787 | MARK | B.Cu | 0.20 | 4.1000 | (115.5875, 132.1000) | (115.5875, 136.2000) | In2.Cu | 4.100/4.100 |
| 788 | MARK | B.Cu | 0.20 | 8.8317 | (113.1353, 83.7335) | (104.3036, 83.7335) | In2.Cu | 2.159/1.062 |
| 789 | MARK | B.Cu | 0.15 | 0.2404 | (115.4000, 96.0500) | (115.2300, 96.2200) | In2.Cu | 0.000/0.000 |
| 790 | MARK | B.Cu | 0.20 | 0.7000 | (119.2875, 140.9000) | (118.5875, 140.9000) | In2.Cu | 0.700/0.700 |
| 791 | MARK | B.Cu | 0.15 | 0.3800 | (115.2300, 96.2200) | (115.2300, 96.6000) | In2.Cu | 0.000/0.000 |
| 792 | MARK | B.Cu | 0.20 | 0.8485 | (114.1875, 105.6000) | (114.7875, 106.2000) | In2.Cu | 0.550/0.550 |
| 793 | MARK | B.Cu | 0.20 | 0.9899 | (115.5875, 136.2000) | (116.2875, 136.9000) | In2.Cu | 0.990/0.990 |
| 794 | MARK | B.Cu | 0.20 | 9.0000 | (114.7875, 106.2000) | (114.7875, 115.2000) | In2.Cu | 5.354/3.283 |
| 795 | MARK | B.Cu | 0.20 | 0.7071 | (115.7875, 126.9000) | (116.2875, 127.4000) | In2.Cu | 0.550/0.550 |
| 796 | MARK | B.Cu | 0.15 | 0.4243 | (115.2300, 96.6000) | (114.9300, 96.9000) | In2.Cu | 0.000/0.000 |
| 797 | MARK | B.Cu | 0.20 | 2.8125 | (112.5875, 94.4500) | (115.4000, 94.4500) | In2.Cu | 1.613/1.062 |
| 798 | MARK | B.Cu | 0.20 | 1.5556 | (116.3875, 144.8000) | (115.2875, 145.9000) | In2.Cu | 1.448/0.987 |
| 799 | MARK | B.Cu | 0.20 | 0.9899 | (116.2875, 131.4000) | (115.5875, 132.1000) | In2.Cu | 0.540/0.540 |
| 800 | MARK | B.Cu | 0.20 | 1.4000 | (115.7875, 116.2000) | (115.7875, 117.6000) | In2.Cu | 0.550/0.550 |
| 801 | MARK | B.Cu | 0.20 | 4.0000 | (116.2875, 127.4000) | (116.2875, 131.4000) | In2.Cu | 0.000/0.000 |
| 802 | MARK | B.Cu | 0.20 | 1.4142 | (114.7875, 115.2000) | (115.7875, 116.2000) | In2.Cu | 0.000/0.000 |
| 803 | MARK | B.Cu | 0.20 | 3.1113 | (118.5875, 140.9000) | (116.3875, 143.1000) | In2.Cu | 2.478/1.694 |
| 804 | MARK | B.Cu | 0.20 | 0.1651 | (115.2875, 145.9000) | (115.2000, 146.0400) | In2.Cu | 0.165/0.165 |
| 805 | MARK | B.Cu | 0.15 | 0.7425 | (114.9300, 96.9000) | (114.1875, 96.9000) | In2.Cu | 0.550/0.550 |
| 806 | MARK | B.Cu | 0.15 | 1.6000 | (115.4000, 94.4500) | (115.4000, 96.0500) | In2.Cu | 0.000/0.000 |
| 807 | MARK | B.Cu | 0.20 | 1.7000 | (116.3875, 143.1000) | (116.3875, 144.8000) | In2.Cu | 1.700/1.700 |
| 808 | CONTACT_6 | F.Cu | 0.20 | 3.0615 | (70.0875, 75.0000) | (67.0260, 75.0000) | In1.Cu | 1.974/1.974 |
| 809 | INPUT_RMID_6 | F.Cu | 0.20 | 2.1750 | (71.9125, 75.0000) | (74.0875, 75.0000) | In1.Cu | 0.000/0.000 |
| 810 | AVDD_5V | F.Cu | 0.25 | 2.3358 | (99.2327, 131.1080) | (100.8840, 132.7600) | In1.Cu | 0.000/0.000 |
| 811 | AVDD_5V | F.Cu | 0.15 | 1.5000 | (94.3375, 96.2500) | (94.3375, 97.7500) | In1.Cu | 0.000/0.000 |
| 812 | AVDD_5V | F.Cu | 0.25 | 1.1448 | (103.0530, 132.7600) | (103.8620, 131.9500) | In1.Cu | 0.000/0.000 |
| 813 | AVDD_5V | F.Cu | 0.25 | 1.2000 | (96.1000, 107.4500) | (94.9000, 107.4500) | In1.Cu | 0.550/0.550 |
| 814 | AVDD_5V | F.Cu | 0.25 | 1.5190 | (88.9199, 100.3260) | (88.9199, 101.8450) | In1.Cu | 0.000/0.000 |
| 815 | AVDD_5V | F.Cu | 0.15 | 1.5500 | (98.2500, 106.8500) | (96.7000, 106.8500) | In1.Cu | 0.000/0.000 |
| 816 | AVDD_5V | F.Cu | 0.25 | 6.4523 | (109.0500, 85.8500) | (113.6125, 81.2875) | In1.Cu | 0.000/0.000 |
| 817 | AVDD_5V | F.Cu | 0.15 | 1.1875 | (98.7500, 105.6625) | (98.7500, 106.8500) | In1.Cu | 0.000/0.000 |
| 818 | AVDD_5V | F.Cu | 0.15 | 1.5375 | (98.7500, 92.8000) | (98.7500, 94.3375) | In1.Cu | 0.000/0.000 |
| 819 | AVDD_5V | F.Cu | 0.25 | 0.2669 | (82.5625, 93.9500) | (82.8294, 93.9500) | In1.Cu | 0.000/0.000 |
| 820 | AVDD_5V | F.Cu | 0.25 | 0.1237 | (98.8375, 95.5511) | (98.7500, 95.4636) | In1.Cu | 0.000/0.000 |
| 821 | AVDD_5V | F.Cu | 0.25 | 2.2945 | (95.4499, 107.4500) | (95.4499, 105.1555) | In1.Cu | 0.075/0.075 |
| 822 | AVDD_5V | F.Cu | 0.25 | 2.7375 | (113.7625, 81.2875) | (116.5000, 81.2875) | In1.Cu | 1.101/1.101 |
| 823 | AVDD_5V | F.Cu | 0.25 | 0.1205 | (82.4420, 101.9500) | (82.5625, 101.9500) | In1.Cu | 0.000/0.000 |
| 824 | AVDD_5V | F.Cu | 0.25 | 2.6106 | (94.5500, 131.9500) | (96.3960, 133.7960) | In1.Cu | 0.000/0.000 |
| 825 | AVDD_5V | F.Cu | 0.25 | 2.0000 | (111.1375, 78.0500) | (113.1375, 78.0500) | In1.Cu | 0.000/0.000 |
| 826 | AVDD_5V | F.Cu | 0.15 | 2.6500 | (98.0000, 90.0500) | (98.0000, 92.7000) | In1.Cu | 0.000/0.000 |
| 827 | AVDD_5V | F.Cu | 0.25 | 2.1690 | (100.8840, 132.7600) | (103.0530, 132.7600) | In1.Cu | 0.000/0.000 |
| 828 | AVDD_5V | F.Cu | 0.15 | 2.2500 | (98.0000, 92.7000) | (100.2500, 92.7000) | In1.Cu | 0.000/0.000 |
| 829 | AVDD_5V | F.Cu | 0.25 | 0.1479 | (88.9199, 101.8450) | (88.8157, 101.9500) | In1.Cu | 0.000/0.000 |
| 830 | AVDD_5V | F.Cu | 0.25 | 0.1500 | (109.0500, 86.0000) | (109.0500, 85.8500) | In1.Cu | 0.000/0.000 |
| 831 | AVDD_5V | F.Cu | 0.25 | 1.3570 | (83.9195, 105.9500) | (82.5625, 105.9500) | In1.Cu | 0.000/0.000 |
| 832 | AVDD_5V | F.Cu | 0.25 | 7.1463 | (89.8468, 116.8898) | (94.9000, 111.8366) | In1.Cu | 0.000/0.000 |
| 833 | AVDD_5V | F.Cu | 0.25 | 0.1500 | (94.5500, 131.8000) | (94.5500, 131.9500) | In1.Cu | 0.000/0.000 |
| 834 | AVDD_5V | F.Cu | 0.25 | 1.1254 | (97.0378, 96.7500) | (98.1632, 96.7500) | In1.Cu | 0.000/0.000 |
| 835 | AVDD_5V | F.Cu | 0.25 | 0.1582 | (82.5625, 135.9500) | (82.4508, 136.0620) | In1.Cu | 0.000/0.000 |
| 836 | AVDD_5V | F.Cu | 0.15 | 1.8385 | (102.5500, 92.0000) | (101.2500, 93.3000) | In1.Cu | 0.000/0.000 |
| 837 | AVDD_5V | F.Cu | 0.25 | 0.1505 | (119.5620, 84.1995) | (119.5620, 84.3500) | In1.Cu | 0.000/0.000 |
| 838 | AVDD_5V | F.Cu | 0.25 | 1.2000 | (119.5620, 84.3500) | (119.5620, 85.5500) | In1.Cu | 0.000/0.000 |
| 839 | AVDD_5V | F.Cu | 0.25 | 0.1500 | (116.5000, 81.2875) | (116.6500, 81.2875) | In1.Cu | 0.000/0.000 |
| 840 | AVDD_5V | F.Cu | 0.25 | 1.7300 | (107.7820, 84.7320) | (106.0520, 84.7320) | In1.Cu | 0.000/0.000 |
| 841 | AVDD_5V | F.Cu | 0.15 | 1.0375 | (97.2500, 105.6625) | (97.2500, 106.7000) | In1.Cu | 0.000/0.000 |
| 842 | AVDD_5V | F.Cu | 0.25 | 2.5033 | (88.8923, 105.7630) | (87.1221, 107.5330) | In1.Cu | 0.000/0.000 |
| 843 | AVDD_5V | F.Cu | 0.25 | 6.3584 | (78.0663, 118.4460) | (82.5625, 113.9500) | In1.Cu | 0.000/0.000 |
| 844 | AVDD_5V | F.Cu | 0.15 | 0.7778 | (97.4500, 89.5000) | (98.0000, 90.0500) | In1.Cu | 0.000/0.000 |
| 845 | AVDD_5V | F.Cu | 0.25 | 0.8000 | (139.6860, 127.9970) | (139.1203, 128.5627) | In1.Cu | 0.800/0.800 |
| 846 | AVDD_5V | F.Cu | 0.25 | 2.3482 | (82.2771, 105.9500) | (80.6167, 104.2896) | In1.Cu | 0.000/0.000 |
| 847 | AVDD_5V | F.Cu | 0.25 | 4.3362 | (75.0000, 128.4360) | (78.0663, 125.3700) | In1.Cu | 0.000/0.000 |
| 848 | AVDD_5V | F.Cu | 0.25 | 0.6993 | (90.7721, 116.1188) | (90.2776, 116.6133) | In1.Cu | 0.000/0.000 |
| 849 | AVDD_5V | F.Cu | 0.15 | 1.2000 | (96.9500, 92.2000) | (98.1500, 92.2000) | In1.Cu | 0.000/0.000 |
| 850 | AVDD_5V | F.Cu | 0.25 | 3.0000 | (109.0500, 86.0000) | (109.0500, 89.0000) | In1.Cu | 0.000/0.000 |
| 851 | AVDD_5V | F.Cu | 0.15 | 0.8485 | (96.7000, 106.8500) | (96.1000, 107.4500) | In1.Cu | 0.000/0.000 |
| 852 | AVDD_5V | F.Cu | 0.25 | 0.1300 | (96.6375, 133.8880) | (96.5456, 133.7960) | In1.Cu | 0.000/0.000 |
| 853 | AVDD_5V | F.Cu | 0.25 | 0.8000 | (104.4380, 125.0500) | (104.4380, 125.8500) | In1.Cu | 0.800/0.800 |
| 854 | AVDD_5V | F.Cu | 0.25 | 0.8096 | (100.2500, 95.1471) | (100.2500, 94.3375) | In1.Cu | 0.000/0.000 |
| 855 | AVDD_5V | F.Cu | 0.15 | 1.0607 | (97.2500, 106.7000) | (96.5000, 107.4500) | In1.Cu | 0.000/0.000 |
| 856 | AVDD_5V | F.Cu | 0.25 | 0.1620 | (96.6375, 134.0500) | (96.6375, 133.8880) | In1.Cu | 0.000/0.000 |
| 857 | AVDD_5V | F.Cu | 0.25 | 0.0375 | (114.0000, 78.9125) | (114.0000, 78.9500) | In1.Cu | 0.000/0.000 |
| 858 | AVDD_5V | F.Cu | 0.25 | 3.7488 | (86.2690, 97.6753) | (88.9199, 100.3260) | In1.Cu | 0.000/0.000 |
| 859 | AVDD_5V | F.Cu | 0.25 | 1.1000 | (97.4500, 89.5000) | (97.4500, 90.6000) | In1.Cu | 0.000/0.000 |
| 860 | AVDD_5V | F.Cu | 0.25 | 1.1000 | (94.9000, 109.2500) | (93.8000, 109.2500) | In1.Cu | 0.000/0.000 |
| 861 | AVDD_5V | F.Cu | 0.25 | 0.8540 | (99.2327, 130.2540) | (99.2327, 131.1080) | In1.Cu | 0.000/0.000 |
| 862 | AVDD_5V | F.Cu | 0.25 | 3.7801 | (82.8294, 93.9500) | (85.5023, 96.6229) | In1.Cu | 0.000/0.000 |
| 863 | AVDD_5V | F.Cu | 0.25 | 1.1000 | (96.9500, 91.1000) | (96.9500, 92.2000) | In1.Cu | 0.000/0.000 |
| 864 | AVDD_5V | F.Cu | 0.25 | 0.5143 | (80.6167, 104.2896) | (80.6167, 103.7753) | In1.Cu | 0.000/0.000 |
| 865 | AVDD_5V | F.Cu | 0.25 | 1.4110 | (142.0000, 128.9000) | (140.5890, 128.9000) | In1.Cu | 0.000/0.000 |
| 866 | AVDD_5V | F.Cu | 0.25 | 0.4208 | (100.9794, 95.4557) | (100.5586, 95.4557) | In1.Cu | 0.000/0.000 |
| 867 | AVDD_5V | F.Cu | 0.25 | 2.3750 | (116.5000, 78.9125) | (116.5000, 81.2875) | In1.Cu | 0.000/0.000 |
| 868 | AVDD_5V | F.Cu | 0.25 | 0.1540 | (90.2776, 116.6133) | (90.1236, 116.6133) | In1.Cu | 0.000/0.000 |
| 869 | AVDD_5V | F.Cu | 0.25 | 4.3445 | (85.5023, 116.8898) | (89.8468, 116.8898) | In1.Cu | 0.000/0.000 |
| 870 | AVDD_5V | F.Cu | 0.25 | 0.5246 | (98.8375, 96.0757) | (98.8375, 95.5511) | In1.Cu | 0.000/0.000 |
| 871 | AVDD_5V | F.Cu | 0.25 | 6.8176 | (97.0378, 103.5676) | (97.0378, 96.7500) | In1.Cu | 0.000/0.000 |
| 872 | AVDD_5V | F.Cu | 0.25 | 2.5814 | (80.6167, 103.7753) | (82.4420, 101.9500) | In1.Cu | 0.000/0.000 |
| 873 | AVDD_5V | F.Cu | 0.25 | 0.8476 | (101.2500, 94.3375) | (101.2500, 95.1851) | In1.Cu | 0.000/0.000 |
| 874 | AVDD_5V | F.Cu | 0.15 | 0.5000 | (98.7500, 106.8500) | (98.2500, 106.8500) | In1.Cu | 0.000/0.000 |
| 875 | AVDD_5V | F.Cu | 0.25 | 2.2456 | (95.4499, 105.1555) | (97.0378, 103.5676) | In1.Cu | 0.000/0.000 |
| 876 | AVDD_5V | F.Cu | 0.25 | 2.2384 | (85.5023, 107.5328) | (83.9195, 105.9500) | In1.Cu | 0.550/0.550 |
| 877 | AVDD_5V | F.Cu | 0.25 | 2.1840 | (88.8923, 103.5790) | (88.8923, 105.7630) | In1.Cu | 0.000/0.000 |
| 878 | AVDD_5V | F.Cu | 0.25 | 0.5428 | (75.3837, 136.0620) | (75.0000, 135.6780) | In1.Cu | 0.000/0.000 |
| 879 | AVDD_5V | F.Cu | 0.25 | 4.1575 | (85.5023, 116.8898) | (82.5625, 113.9500) | In1.Cu | 0.000/0.000 |
| 880 | AVDD_5V | F.Cu | 0.15 | 0.8485 | (98.1500, 92.2000) | (98.7500, 92.8000) | In1.Cu | 0.000/0.000 |
| 881 | AVDD_5V | F.Cu | 0.25 | 2.3376 | (84.9001, 97.9500) | (82.5625, 97.9500) | In1.Cu | 0.000/0.000 |
| 882 | AVDD_5V | F.Cu | 0.25 | 0.1500 | (113.6125, 81.2875) | (113.7625, 81.2875) | In1.Cu | 0.000/0.000 |
| 883 | AVDD_5V | F.Cu | 0.25 | 0.1079 | (88.8157, 103.5030) | (88.8923, 103.5790) | In1.Cu | 0.000/0.000 |
| 884 | AVDD_5V | F.Cu | 0.25 | 1.2770 | (140.5890, 128.9000) | (139.6860, 127.9970) | In1.Cu | 0.550/0.550 |
| 885 | AVDD_5V | F.Cu | 0.25 | 0.9536 | (98.1632, 96.7500) | (98.8375, 96.0757) | In1.Cu | 0.000/0.000 |
| 886 | AVDD_5V | F.Cu | 0.25 | 1.0942 | (85.1748, 97.6753) | (86.2690, 97.6753) | In1.Cu | 0.000/0.000 |
| 887 | AVDD_5V | F.Cu | 0.25 | 0.8516 | (85.5023, 97.3478) | (84.9001, 97.9500) | In1.Cu | 0.000/0.000 |
| 888 | AVDD_5V | F.Cu | 0.25 | 1.5530 | (88.8157, 101.9500) | (88.8157, 103.5030) | In1.Cu | 0.000/0.000 |
| 889 | AVDD_5V | F.Cu | 0.25 | 2.5000 | (114.0000, 78.9125) | (116.5000, 78.9125) | In1.Cu | 1.101/1.101 |
| 890 | AVDD_5V | F.Cu | 0.25 | 7.3605 | (104.4380, 125.0500) | (99.2327, 130.2540) | In1.Cu | 0.605/0.605 |
| 891 | AVDD_5V | F.Cu | 0.25 | 0.1496 | (96.3960, 133.7960) | (96.5456, 133.7960) | In1.Cu | 0.000/0.000 |
| 892 | AVDD_5V | F.Cu | 0.25 | 5.3423 | (94.5500, 119.8960) | (90.7721, 116.1188) | In1.Cu | 0.000/0.000 |
| 893 | AVDD_5V | F.Cu | 0.25 | 0.7071 | (97.4500, 90.6000) | (96.9500, 91.1000) | In1.Cu | 0.000/0.000 |
| 894 | AVDD_5V | F.Cu | 0.25 | 0.3000 | (102.5500, 92.0000) | (102.5500, 91.7000) | In1.Cu | 0.000/0.000 |
| 895 | AVDD_5V | F.Cu | 0.15 | 0.4000 | (96.5000, 107.4500) | (96.1000, 107.4500) | In1.Cu | 0.000/0.000 |
| 896 | AVDD_5V | F.Cu | 0.25 | 0.2854 | (82.5625, 105.9500) | (82.2771, 105.9500) | In1.Cu | 0.000/0.000 |
| 897 | AVDD_5V | F.Cu | 0.25 | 11.9040 | (94.5500, 131.8000) | (94.5500, 119.8960) | In1.Cu | 0.000/0.000 |
| 898 | AVDD_5V | F.Cu | 0.15 | 1.0375 | (101.2500, 93.3000) | (101.2500, 94.3375) | In1.Cu | 0.000/0.000 |
| 899 | AVDD_5V | F.Cu | 0.25 | 1.2198 | (113.1375, 78.0500) | (114.0000, 78.9125) | In1.Cu | 0.000/0.000 |
| 900 | AVDD_5V | F.Cu | 0.25 | 0.3827 | (101.2500, 95.1851) | (100.9794, 95.4557) | In1.Cu | 0.000/0.000 |
| 901 | AVDD_5V | F.Cu | 0.25 | 3.4660 | (102.5500, 88.2340) | (102.5500, 91.7000) | In1.Cu | 0.000/0.000 |
| 902 | AVDD_5V | F.Cu | 0.25 | 3.8008 | (99.2327, 131.1080) | (96.5456, 133.7960) | In1.Cu | 0.000/0.000 |
| 903 | AVDD_5V | F.Cu | 0.25 | 5.4500 | (104.4380, 119.6000) | (104.4380, 125.0500) | In1.Cu | 0.550/0.550 |
| 904 | AVDD_5V | F.Cu | 0.25 | 1.1261 | (98.7500, 95.4636) | (98.7500, 94.3375) | In1.Cu | 0.000/0.000 |
| 905 | AVDD_5V | F.Cu | 0.25 | 6.9240 | (78.0663, 125.3700) | (78.0663, 118.4460) | In1.Cu | 0.000/0.000 |
| 906 | AVDD_5V | F.Cu | 0.25 | 0.1086 | (90.7721, 116.1188) | (90.6953, 116.0420) | In1.Cu | 0.000/0.000 |
| 907 | AVDD_5V | F.Cu | 0.25 | 0.7866 | (94.9000, 111.8366) | (94.9000, 111.0500) | In1.Cu | 0.000/0.000 |
| 908 | AVDD_5V | F.Cu | 0.25 | 2.3376 | (82.5625, 109.9500) | (84.9001, 109.9500) | In1.Cu | 0.000/0.000 |
| 909 | AVDD_5V | F.Cu | 0.25 | 2.7003 | (97.0378, 96.7500) | (94.3375, 96.7500) | In1.Cu | 0.000/0.000 |
| 910 | AVDD_5V | F.Cu | 0.25 | 1.6198 | (87.1221, 107.5330) | (85.5023, 107.5330) | In1.Cu | 1.350/1.350 |
| 911 | AVDD_5V | F.Cu | 0.25 | 0.8516 | (84.9001, 109.9500) | (85.5023, 109.3478) | In1.Cu | 0.000/0.000 |
| 912 | AVDD_5V | F.Cu | 0.15 | 1.6375 | (100.2500, 92.7000) | (100.2500, 94.3375) | In1.Cu | 0.000/0.000 |
| 913 | AVDD_5V | F.Cu | 0.25 | 7.2420 | (75.0000, 135.6780) | (75.0000, 128.4360) | In1.Cu | 0.000/0.000 |
| 914 | AVDD_5V | F.Cu | 0.25 | 1.7932 | (109.0500, 86.0000) | (107.7820, 84.7320) | In1.Cu | 0.000/0.000 |
| 915 | AVDD_5V | F.Cu | 0.25 | 4.9526 | (106.0520, 84.7320) | (102.5500, 88.2340) | In1.Cu | 0.000/0.000 |
| 916 | AVDD_5V | F.Cu | 0.25 | 0.7249 | (85.5023, 96.6229) | (85.5023, 97.3478) | In1.Cu | 0.000/0.000 |
| 917 | AVDD_5V | F.Cu | 0.25 | 1.8150 | (85.5023, 109.3478) | (85.5023, 107.5328) | In1.Cu | 0.550/0.550 |
| 918 | AVDD_5V | F.Cu | 0.25 | 0.4364 | (100.5586, 95.4557) | (100.2500, 95.1471) | In1.Cu | 0.000/0.000 |
| 919 | AVDD_5V | F.Cu | 0.25 | 1.2000 | (94.9000, 111.0500) | (96.1000, 111.0500) | In1.Cu | 0.000/0.000 |
| 920 | AVDD_5V | F.Cu | 0.25 | 3.6000 | (94.9000, 107.4500) | (94.9000, 111.0500) | In1.Cu | 1.350/1.350 |
| 921 | AVDD_5V | F.Cu | 0.25 | 7.0671 | (82.4508, 136.0620) | (75.3837, 136.0620) | In1.Cu | 0.000/0.000 |
| 922 | AVDD_5V | F.Cu | 0.25 | 4.1182 | (116.6500, 81.2875) | (119.5620, 84.1995) | In1.Cu | 0.000/0.000 |
| 923 | AVDD_5V | F.Cu | 0.15 | 1.1875 | (98.2500, 105.6625) | (98.2500, 106.8500) | In1.Cu | 0.000/0.000 |
| 934 | AVDD_5V | B.Cu | 0.25 | 0.3776 | (126.0770, 127.4230) | (125.8100, 127.6900) | In2.Cu | 0.000/0.000 |
| 935 | AVDD_5V | B.Cu | 0.25 | 2.3750 | (115.4000, 78.9125) | (115.4000, 81.2875) | In2.Cu | 1.101/0.550 |
| 936 | AVDD_5V | B.Cu | 0.25 | 3.1950 | (125.8100, 127.6900) | (122.6150, 127.6900) | In2.Cu | 0.000/0.000 |
| 937 | AVDD_5V | B.Cu | 0.25 | 0.8000 | (94.9000, 107.4500) | (94.9000, 108.2500) | In2.Cu | 0.800/0.800 |
| 938 | AVDD_5V | B.Cu | 0.25 | 0.8118 | (139.6860, 127.9970) | (139.1120, 127.4230) | In2.Cu | 0.550/0.550 |
| 939 | AVDD_5V | B.Cu | 0.25 | 0.8000 | (104.4380, 125.0500) | (104.4380, 125.8500) | In2.Cu | 0.800/0.800 |
| 940 | AVDD_5V | B.Cu | 0.25 | 13.0350 | (139.1120, 127.4230) | (126.0770, 127.4230) | In2.Cu | 0.991/0.991 |
| 941 | AVDD_5V | B.Cu | 0.25 | 0.1171 | (94.8172, 107.5328) | (94.9000, 107.4500) | In2.Cu | 0.117/0.117 |
| 942 | AVDD_5V | B.Cu | 0.25 | 9.3149 | (85.5023, 107.5328) | (94.8172, 107.5328) | In2.Cu | 2.516/1.350 |
| 943 | AVDD_5V | B.Cu | 0.25 | 15.5370 | (119.9750, 125.0500) | (104.4380, 125.0500) | In2.Cu | 8.765/5.602 |
| 944 | AVDD_5V | B.Cu | 0.25 | 3.7335 | (122.6150, 127.6900) | (119.9750, 125.0500) | In2.Cu | 0.991/0.991 |
| 945 | AVDD_5V | B.Cu | 0.25 | 0.8000 | (139.6860, 127.9970) | (139.1203, 128.5627) | In2.Cu | 0.800/0.800 |
| 946 | AVDD_5V | In2.Cu | 0.25 | 0.8000 | (94.9000, 107.4500) | (94.9000, 108.2500) | In1.Cu | 0.800/0.800 |
| 947 | PG_LOCAL | F.Cu | 0.20 | 1.6457 | (103.9891, 134.2224) | (105.1528, 133.0587) | In1.Cu | 0.000/0.000 |
| 948 | PG_LOCAL | F.Cu | 0.20 | 0.1008 | (141.9000, 135.5125) | (142.0000, 135.5000) | In1.Cu | 0.000/0.000 |
| 949 | PG_LOCAL | F.Cu | 0.20 | 1.5000 | (112.7000, 137.4125) | (114.2000, 137.4125) | In1.Cu | 0.000/0.000 |
| 950 | PG_LOCAL | F.Cu | 0.20 | 0.3000 | (105.7000, 130.0125) | (106.0000, 130.0125) | In1.Cu | 0.000/0.000 |
| 951 | PG_LOCAL | F.Cu | 0.20 | 1.7000 | (105.1000, 132.3125) | (105.1000, 130.6125) | In1.Cu | 0.000/0.000 |
| 952 | PG_LOCAL | F.Cu | 0.20 | 1.5000 | (108.4000, 131.9125) | (108.4000, 133.4125) | In1.Cu | 0.757/0.757 |
| 953 | PG_LOCAL | F.Cu | 0.20 | 0.4000 | (107.5000, 134.3125) | (107.1000, 134.3125) | In1.Cu | 0.000/0.000 |
| 954 | PG_LOCAL | F.Cu | 0.20 | 1.2728 | (108.4000, 133.4125) | (107.5000, 134.3125) | In1.Cu | 0.000/0.000 |
| 955 | PG_LOCAL | F.Cu | 0.20 | 8.0000 | (133.9000, 135.5125) | (141.9000, 135.5125) | In1.Cu | 0.550/0.550 |
| 956 | PG_LOCAL | F.Cu | 0.20 | 2.8284 | (107.1000, 134.3125) | (105.1000, 132.3125) | In1.Cu | 0.000/0.000 |
| 957 | PG_LOCAL | F.Cu | 0.20 | 1.4872 | (105.3492, 130.0500) | (103.8620, 130.0500) | In1.Cu | 0.000/0.000 |
| 958 | PG_LOCAL | F.Cu | 0.20 | 1.0000 | (103.8620, 130.0500) | (102.8620, 130.0500) | In1.Cu | 0.550/0.550 |
| 959 | PG_LOCAL | F.Cu | 0.20 | 2.8123 | (105.1528, 133.0587) | (105.1528, 130.2464) | In1.Cu | 0.000/0.000 |
| 960 | PG_LOCAL | F.Cu | 0.20 | 0.8485 | (115.6000, 135.5125) | (116.2000, 134.9125) | In1.Cu | 0.480/0.480 |
| 961 | PG_LOCAL | F.Cu | 0.20 | 0.7000 | (112.3000, 136.3125) | (112.3000, 137.0125) | In1.Cu | 0.550/0.550 |
| 962 | PG_LOCAL | F.Cu | 0.20 | 0.7888 | (106.1380, 130.0500) | (105.3492, 130.0500) | In1.Cu | 0.000/0.000 |
| 963 | PG_LOCAL | F.Cu | 0.20 | 0.1430 | (106.0000, 130.0125) | (106.1380, 130.0500) | In1.Cu | 0.000/0.000 |
| 964 | PG_LOCAL | F.Cu | 0.20 | 0.8359 | (104.5802, 135.8000) | (103.9891, 135.2089) | In1.Cu | 0.000/0.000 |
| 965 | PG_LOCAL | F.Cu | 0.20 | 0.2778 | (105.1528, 130.2464) | (105.3492, 130.0500) | In1.Cu | 0.000/0.000 |
| 966 | PG_LOCAL | F.Cu | 0.20 | 0.5657 | (112.3000, 137.0125) | (112.7000, 137.4125) | In1.Cu | 0.000/0.000 |
| 967 | PG_LOCAL | F.Cu | 0.20 | 0.5000 | (115.6000, 136.0125) | (115.6000, 135.5125) | In1.Cu | 0.000/0.000 |
| 968 | PG_LOCAL | F.Cu | 0.20 | 1.9799 | (114.2000, 137.4125) | (115.6000, 136.0125) | In1.Cu | 0.000/0.000 |
| 969 | PG_LOCAL | F.Cu | 0.20 | 1.0000 | (102.6620, 131.9500) | (101.6620, 131.9500) | In1.Cu | 0.550/0.550 |
| 970 | PG_LOCAL | F.Cu | 0.20 | 0.8485 | (105.1000, 130.6125) | (105.7000, 130.0125) | In1.Cu | 0.000/0.000 |
| 971 | PG_LOCAL | F.Cu | 0.20 | 0.1000 | (116.2000, 134.9125) | (116.3000, 134.9125) | In1.Cu | 0.100/0.100 |
| 972 | PG_LOCAL | F.Cu | 0.20 | 0.9865 | (103.9891, 135.2089) | (103.9891, 134.2224) | In1.Cu | 0.000/0.000 |
| 973 | PG_LOCAL | F.Cu | 0.20 | 0.0725 | (101.6620, 131.9500) | (101.6000, 131.9125) | In1.Cu | 0.000/0.000 |
| 974 | PG_LOCAL | F.Cu | 0.20 | 0.5657 | (108.4000, 133.4125) | (108.8000, 133.0125) | In1.Cu | 0.550/0.550 |
| 975 | PG_LOCAL | F.Cu | 0.20 | 2.3573 | (106.9375, 135.8000) | (104.5802, 135.8000) | In1.Cu | 0.000/0.000 |
| 982 | PG_LOCAL | B.Cu | 0.20 | 0.4243 | (113.8000, 133.0125) | (114.1000, 133.3125) | In2.Cu | 0.424/0.424 |
| 983 | PG_LOCAL | B.Cu | 0.20 | 5.0000 | (108.8000, 133.0125) | (113.8000, 133.0125) | In2.Cu | 4.408/2.451 |
| 984 | PG_LOCAL | B.Cu | 0.20 | 0.8485 | (103.2620, 131.3500) | (102.6620, 131.9500) | In2.Cu | 0.550/0.550 |
| 985 | PG_LOCAL | B.Cu | 0.20 | 0.9000 | (103.2620, 130.4500) | (103.2620, 131.3500) | In2.Cu | 0.000/0.000 |
| 986 | PG_LOCAL | B.Cu | 0.20 | 0.5657 | (102.8620, 130.0500) | (103.2620, 130.4500) | In2.Cu | 0.550/0.550 |
| 987 | PG_LOCAL | B.Cu | 0.20 | 1.2000 | (114.1000, 133.3125) | (114.1000, 134.5125) | In2.Cu | 1.200/1.200 |
| 988 | PG_LOCAL | B.Cu | 0.20 | 2.5456 | (114.1000, 134.5125) | (112.3000, 136.3125) | In2.Cu | 0.630/0.550 |
| 989 | PG_LOCAL | B.Cu | 0.20 | 0.8485 | (116.3000, 134.9125) | (116.9000, 135.5125) | In2.Cu | 0.550/0.550 |
| 990 | PG_LOCAL | B.Cu | 0.20 | 17.0000 | (116.9000, 135.5125) | (133.9000, 135.5125) | In2.Cu | 4.906/2.953 |
| 991 | Y1_OE | F.Cu | 0.15 | 0.2828 | (117.5625, 134.4500) | (117.3625, 134.2500) | In1.Cu | 0.000/0.000 |
| 992 | Y1_OE | F.Cu | 0.20 | 0.9875 | (124.3000, 132.0000) | (125.2875, 132.0000) | In1.Cu | 0.550/0.550 |
| 993 | Y1_OE | F.Cu | 0.20 | 1.1314 | (125.7300, 137.7000) | (124.9300, 136.9000) | In1.Cu | 0.301/0.301 |
| 994 | Y1_OE | F.Cu | 0.15 | 0.4000 | (117.5625, 134.8500) | (117.5625, 134.4500) | In1.Cu | 0.000/0.000 |
| 995 | Y1_OE | F.Cu | 0.20 | 0.3000 | (124.9300, 136.9000) | (124.6300, 136.9000) | In1.Cu | 0.300/0.300 |
| 996 | Y1_OE | F.Cu | 0.20 | 2.6700 | (124.3000, 134.6700) | (124.3000, 132.0000) | In1.Cu | 0.956/0.550 |
| 997 | Y1_OE | F.Cu | 0.20 | 0.1838 | (124.4300, 134.8000) | (124.3000, 134.6700) | In1.Cu | 0.184/0.184 |
| 998 | Y1_OE | F.Cu | 0.15 | 0.5625 | (117.3625, 134.2500) | (116.8000, 134.2500) | In1.Cu | 0.550/0.550 |
| 1003 | Y1_OE | B.Cu | 0.20 | 4.1719 | (120.2000, 134.9500) | (123.1500, 132.0000) | In2.Cu | 0.991/0.991 |
| 1004 | Y1_OE | B.Cu | 0.20 | 2.7000 | (117.5000, 134.9500) | (120.2000, 134.9500) | In2.Cu | 2.280/2.280 |
| 1005 | Y1_OE | B.Cu | 0.20 | 1.1500 | (123.1500, 132.0000) | (124.3000, 132.0000) | In2.Cu | 0.550/0.550 |
| 1006 | Y1_OE | B.Cu | 0.20 | 0.9899 | (116.8000, 134.2500) | (117.5000, 134.9500) | In2.Cu | 0.707/0.550 |
| 1007 | Y1_OE | In2.Cu | 0.20 | 0.2828 | (124.6300, 135.0000) | (124.4300, 134.8000) | In1.Cu | 0.283/0.283 |
| 1008 | Y1_OE | In2.Cu | 0.20 | 1.9000 | (124.6300, 136.9000) | (124.6300, 135.0000) | In1.Cu | 0.867/0.550 |
| 1009 | CONTACT_3 | F.Cu | 0.20 | 3.0615 | (67.0260, 105.0000) | (70.0875, 105.0000) | In1.Cu | 1.974/1.974 |
| 1010 | INPUT_RMID_3 | F.Cu | 0.20 | 2.1750 | (74.0875, 105.0000) | (71.9125, 105.0000) | In1.Cu | 0.000/0.000 |
| 1011 | BUF_SPI_SCLK | F.Cu | 0.20 | 0.4342 | (119.2190, 98.4930) | (118.9120, 98.8000) | In1.Cu | 0.000/0.000 |
| 1012 | BUF_SPI_SCLK | F.Cu | 0.20 | 1.6872 | (120.4120, 97.3000) | (119.2190, 98.4930) | In1.Cu | 0.000/0.000 |
| 1013 | BUF_SPI_SCLK | F.Cu | 0.20 | 0.7255 | (121.1375, 97.3000) | (120.4120, 97.3000) | In1.Cu | 0.000/0.000 |
| 1014 | SPI_SCLK | F.Cu | 0.20 | 2.7000 | (111.2900, 97.0000) | (111.2900, 99.7000) | In1.Cu | 1.101/0.550 |
| 1015 | SPI_SCLK | F.Cu | 0.20 | 1.1314 | (116.5000, 144.0125) | (117.3000, 144.8125) | In1.Cu | 0.000/0.000 |
| 1016 | SPI_SCLK | F.Cu | 0.20 | 0.9000 | (116.5000, 143.1125) | (116.5000, 144.0125) | In1.Cu | 0.000/0.000 |
| 1017 | SPI_SCLK | F.Cu | 0.20 | 1.1000 | (108.4000, 140.9125) | (109.5000, 140.9125) | In1.Cu | 0.550/0.550 |
| 1018 | SPI_SCLK | F.Cu | 0.20 | 1.5556 | (115.4000, 142.0125) | (116.5000, 143.1125) | In1.Cu | 0.550/0.550 |
| 1019 | SPI_SCLK | F.Cu | 0.20 | 0.2975 | (116.7900, 98.8000) | (117.0875, 98.8000) | In1.Cu | 0.000/0.000 |
| 1020 | SPI_SCLK | F.Cu | 0.20 | 1.5556 | (115.6900, 99.9000) | (116.7900, 98.8000) | In1.Cu | 0.550/0.550 |
| 1021 | SPI_SCLK | F.Cu | 0.15 | 0.7778 | (107.1000, 100.8500) | (107.6500, 101.4000) | In1.Cu | 0.000/0.000 |
| 1022 | SPI_SCLK | F.Cu | 0.15 | 1.9000 | (108.4900, 101.4000) | (108.4900, 103.3000) | In1.Cu | 0.550/0.550 |
| 1023 | SPI_SCLK | F.Cu | 0.20 | 6.9000 | (117.3000, 144.8125) | (124.2000, 144.8125) | In1.Cu | 1.129/1.129 |
| 1024 | SPI_SCLK | F.Cu | 0.20 | 0.1409 | (125.3000, 145.9125) | (125.3600, 146.0400) | In1.Cu | 0.141/0.141 |
| 1025 | SPI_SCLK | F.Cu | 0.20 | 1.5556 | (124.2000, 144.8125) | (125.3000, 145.9125) | In1.Cu | 0.968/0.968 |
| 1026 | SPI_SCLK | F.Cu | 0.15 | 0.4243 | (106.8000, 100.2500) | (107.1000, 100.5500) | In1.Cu | 0.000/0.000 |
| 1027 | SPI_SCLK | F.Cu | 0.15 | 1.1375 | (105.6625, 100.2500) | (106.8000, 100.2500) | In1.Cu | 0.000/0.000 |
| 1028 | SPI_SCLK | F.Cu | 0.15 | 0.8400 | (107.6500, 101.4000) | (108.4900, 101.4000) | In1.Cu | 0.000/0.000 |
| 1029 | SPI_SCLK | F.Cu | 0.20 | 1.1000 | (106.3000, 138.2000) | (105.2000, 138.2000) | In1.Cu | 0.000/0.000 |
| 1030 | SPI_SCLK | F.Cu | 0.20 | 2.8284 | (105.1000, 138.2125) | (103.1000, 136.2125) | In1.Cu | 0.550/0.550 |
| 1031 | SPI_SCLK | F.Cu | 0.20 | 2.5456 | (108.1000, 136.4000) | (106.3000, 138.2000) | In1.Cu | 0.550/0.550 |
| 1032 | SPI_SCLK | F.Cu | 0.15 | 0.3000 | (107.1000, 100.5500) | (107.1000, 100.8500) | In1.Cu | 0.000/0.000 |
| 1033 | SPI_SCLK | F.Cu | 0.20 | 0.1008 | (105.2000, 138.2000) | (105.1000, 138.2125) | In1.Cu | 0.000/0.000 |
| 1043 | SPI_SCLK | B.Cu | 0.20 | 6.6468 | (97.6000, 101.8125) | (102.3000, 97.1125) | In2.Cu | 0.000/0.000 |
| 1044 | SPI_SCLK | B.Cu | 0.20 | 1.5000 | (102.3000, 97.1125) | (103.8000, 97.1125) | In2.Cu | 0.550/0.550 |
| 1045 | SPI_SCLK | B.Cu | 0.20 | 0.2828 | (111.2900, 99.7000) | (111.4900, 99.9000) | In2.Cu | 0.283/0.283 |
| 1046 | SPI_SCLK | B.Cu | 0.20 | 1.5556 | (114.3000, 140.9125) | (115.4000, 142.0125) | In2.Cu | 0.690/0.550 |
| 1047 | SPI_SCLK | B.Cu | 0.20 | 2.4000 | (97.6000, 104.2125) | (97.6000, 101.8125) | In2.Cu | 0.000/0.000 |
| 1048 | SPI_SCLK | B.Cu | 0.20 | 26.5000 | (98.8000, 131.9125) | (98.8000, 105.4125) | In2.Cu | 0.000/0.000 |
| 1049 | SPI_SCLK | B.Cu | 0.20 | 1.6971 | (98.8000, 105.4125) | (97.6000, 104.2125) | In2.Cu | 0.000/0.000 |
| 1050 | SPI_SCLK | B.Cu | 0.20 | 6.0811 | (103.1000, 136.2125) | (98.8000, 131.9125) | In2.Cu | 0.550/0.550 |
| 1051 | SPI_SCLK | B.Cu | 0.20 | 4.2000 | (111.4900, 99.9000) | (115.6900, 99.9000) | In2.Cu | 1.858/0.991 |
| 1052 | SPI_SCLK | B.Cu | 0.20 | 4.8000 | (109.5000, 140.9125) | (114.3000, 140.9125) | In2.Cu | 2.541/1.990 |
| 1053 | SPI_SCLK | In2.Cu | 0.20 | 0.7071 | (108.4900, 103.3000) | (108.9900, 102.8000) | In1.Cu | 0.550/0.550 |
| 1054 | SPI_SCLK | In2.Cu | 0.20 | 0.8000 | (109.9000, 138.0000) | (109.9000, 137.2000) | In1.Cu | 0.000/0.000 |
| 1055 | SPI_SCLK | In2.Cu | 0.20 | 0.9899 | (109.5000, 96.7125) | (110.2000, 97.4125) | In1.Cu | 0.000/0.000 |
| 1056 | SPI_SCLK | In2.Cu | 0.20 | 3.2527 | (108.9900, 99.3000) | (111.2900, 97.0000) | In1.Cu | 0.550/0.550 |
| 1057 | SPI_SCLK | In2.Cu | 0.20 | 0.1406 | (108.6000, 103.2125) | (108.4900, 103.3000) | In1.Cu | 0.141/0.141 |
| 1058 | SPI_SCLK | In2.Cu | 0.20 | 0.4000 | (109.0000, 132.3000) | (108.6000, 132.3000) | In1.Cu | 0.000/0.000 |
| 1059 | SPI_SCLK | In2.Cu | 0.20 | 2.1000 | (110.1000, 140.3000) | (110.1000, 138.2000) | In1.Cu | 0.000/0.000 |
| 1060 | SPI_SCLK | In2.Cu | 0.20 | 0.0125 | (109.5000, 140.9125) | (109.5000, 140.9000) | In1.Cu | 0.012/0.012 |
| 1061 | SPI_SCLK | In2.Cu | 0.20 | 0.9899 | (107.5000, 97.4125) | (108.2000, 96.7125) | In1.Cu | 0.000/0.000 |
| 1062 | SPI_SCLK | In2.Cu | 0.20 | 0.4243 | (103.8000, 97.1125) | (104.1000, 97.4125) | In1.Cu | 0.424/0.424 |
| 1063 | SPI_SCLK | In2.Cu | 0.20 | 1.3000 | (108.2000, 96.7125) | (109.5000, 96.7125) | In1.Cu | 0.000/0.000 |
| 1064 | SPI_SCLK | In2.Cu | 0.20 | 0.8485 | (109.5000, 140.9000) | (110.1000, 140.3000) | In1.Cu | 0.542/0.542 |
| 1065 | SPI_SCLK | In2.Cu | 0.20 | 0.2828 | (110.1000, 138.2000) | (109.9000, 138.0000) | In1.Cu | 0.000/0.000 |
| 1066 | SPI_SCLK | In2.Cu | 0.20 | 0.7071 | (108.6000, 132.3000) | (108.1000, 132.8000) | In1.Cu | 0.000/0.000 |
| 1067 | SPI_SCLK | In2.Cu | 0.20 | 2.8000 | (110.5000, 136.6000) | (110.5000, 133.8000) | In1.Cu | 0.000/0.000 |
| 1068 | SPI_SCLK | In2.Cu | 0.20 | 3.4000 | (104.1000, 97.4125) | (107.5000, 97.4125) | In1.Cu | 0.162/0.162 |
| 1069 | SPI_SCLK | In2.Cu | 0.20 | 3.2000 | (108.6000, 100.0125) | (108.6000, 103.2125) | In1.Cu | 0.453/0.453 |
| 1070 | SPI_SCLK | In2.Cu | 0.20 | 1.0000 | (110.2000, 97.4125) | (110.2000, 98.4125) | In1.Cu | 0.000/0.000 |
| 1071 | SPI_SCLK | In2.Cu | 0.20 | 0.8485 | (109.9000, 137.2000) | (110.5000, 136.6000) | In1.Cu | 0.000/0.000 |
| 1072 | SPI_SCLK | In2.Cu | 0.20 | 2.1213 | (110.5000, 133.8000) | (109.0000, 132.3000) | In1.Cu | 0.000/0.000 |
| 1073 | SPI_SCLK | In2.Cu | 0.20 | 2.2627 | (110.2000, 98.4125) | (108.6000, 100.0125) | In1.Cu | 0.000/0.000 |
| 1074 | SPI_SCLK | In2.Cu | 0.20 | 3.5000 | (108.9900, 102.8000) | (108.9900, 99.3000) | In1.Cu | 0.000/0.000 |
| 1075 | SPI_SCLK | In2.Cu | 0.20 | 3.6000 | (108.1000, 132.8000) | (108.1000, 136.4000) | In1.Cu | 0.550/0.550 |
| 1076 | VBAT | F.Cu | 0.25 | 2.5400 | (102.5000, 146.0400) | (102.5000, 143.5000) | In1.Cu | 2.201/1.101 |
| 1077 | VBAT | F.Cu | 0.25 | 1.3010 | (126.8620, 79.9500) | (125.5610, 79.9500) | In1.Cu | 0.000/0.000 |
| 1078 | VBAT | F.Cu | 0.25 | 5.5880 | (117.1660, 76.2223) | (111.5780, 76.2223) | In1.Cu | 0.000/0.000 |
| 1079 | VBAT | F.Cu | 0.25 | 0.6377 | (121.4380, 87.1377) | (121.4380, 86.5000) | In1.Cu | 0.043/0.043 |
| 1080 | VBAT | F.Cu | 0.25 | 2.8281 | (122.0000, 80.9495) | (124.0000, 78.9500) | In1.Cu | 0.000/0.000 |
| 1081 | VBAT | F.Cu | 0.25 | 1.7887 | (108.8625, 78.0500) | (107.0738, 78.0500) | In1.Cu | 0.000/0.000 |
| 1082 | VBAT | F.Cu | 0.25 | 1.2640 | (126.8620, 78.0500) | (125.5980, 78.0500) | In1.Cu | 0.000/0.000 |
| 1083 | VBAT | F.Cu | 0.25 | 0.5610 | (124.6290, 79.0182) | (124.0680, 79.0182) | In1.Cu | 0.000/0.000 |
| 1084 | VBAT | F.Cu | 0.25 | 5.0946 | (121.8930, 86.0441) | (121.8930, 80.9495) | In1.Cu | 0.000/0.000 |
| 1085 | VBAT | F.Cu | 0.25 | 1.0200 | (109.8825, 78.0500) | (108.8625, 78.0500) | In1.Cu | 0.000/0.000 |
| 1086 | VBAT | F.Cu | 0.25 | 0.6441 | (121.4380, 86.5000) | (121.8930, 86.0441) | In1.Cu | 0.000/0.000 |
| 1087 | VBAT | F.Cu | 0.25 | 6.6851 | (121.8930, 80.9495) | (117.1660, 76.2223) | In1.Cu | 0.000/0.000 |
| 1088 | VBAT | F.Cu | 0.25 | 0.3884 | (108.8625, 79.9500) | (109.2509, 79.9500) | In1.Cu | 0.000/0.000 |
| 1089 | VBAT | F.Cu | 0.25 | 0.1070 | (121.8930, 80.9495) | (122.0000, 80.9495) | In1.Cu | 0.000/0.000 |
| 1090 | VBAT | F.Cu | 0.25 | 4.4362 | (107.0738, 73.6138) | (107.0738, 78.0500) | In1.Cu | 0.000/0.000 |
| 1091 | VBAT | F.Cu | 0.25 | 1.3698 | (125.5980, 78.0500) | (124.6290, 79.0182) | In1.Cu | 0.000/0.000 |
| 1092 | VBAT | F.Cu | 0.25 | 2.3984 | (111.5780, 76.2223) | (109.8820, 77.9182) | In1.Cu | 0.000/0.000 |
| 1093 | VBAT | F.Cu | 0.25 | 0.0963 | (124.0680, 79.0182) | (124.0000, 78.9500) | In1.Cu | 0.000/0.000 |
| 1094 | VBAT | F.Cu | 0.25 | 1.3179 | (125.5610, 79.9500) | (124.6290, 79.0182) | In1.Cu | 0.000/0.000 |
| 1095 | VBAT | F.Cu | 0.25 | 0.1738 | (107.0738, 78.0500) | (106.9000, 78.0500) | In1.Cu | 0.000/0.000 |
| 1096 | VBAT | F.Cu | 0.25 | 1.2728 | (106.9000, 78.0500) | (106.0000, 78.9500) | In1.Cu | 0.000/0.000 |
| 1097 | VBAT | F.Cu | 0.25 | 0.8932 | (109.2509, 79.9500) | (109.8825, 79.3184) | In1.Cu | 0.000/0.000 |
| 1098 | VBAT | F.Cu | 0.25 | 0.0887 | (113.4003, 132.5122) | (113.4630, 132.5750) | In1.Cu | 0.000/0.000 |
| 1099 | VBAT | F.Cu | 0.25 | 4.3470 | (104.0000, 70.5400) | (107.0738, 73.6138) | In1.Cu | 1.100/1.100 |
| 1100 | VBAT | F.Cu | 0.25 | 1.2684 | (109.8825, 79.3184) | (109.8825, 78.0500) | In1.Cu | 0.000/0.000 |
| 1101 | VBAT | F.Cu | 0.25 | 0.5204 | (121.8060, 87.5057) | (121.4380, 87.1377) | In1.Cu | 0.520/0.520 |
| 1102 | VBAT | F.Cu | 0.25 | 1.0750 | (113.4630, 132.5750) | (113.4630, 133.6500) | In1.Cu | 0.550/0.550 |
| 1103 | VBAT | F.Cu | 0.25 | 0.1318 | (109.8820, 77.9182) | (109.8820, 78.0500) | In1.Cu | 0.000/0.000 |
| 1106 | VBAT | B.Cu | 0.25 | 1.1770 | (103.6770, 143.5000) | (102.5000, 143.5000) | In2.Cu | 1.177/1.177 |
| 1107 | VBAT | B.Cu | 0.25 | 0.2780 | (104.7890, 142.3230) | (104.5110, 142.3230) | In2.Cu | 0.278/0.278 |
| 1108 | VBAT | B.Cu | 0.25 | 1.1802 | (104.5110, 142.3230) | (103.6770, 143.1580) | In2.Cu | 0.680/0.472 |
| 1109 | VBAT | B.Cu | 0.25 | 12.2662 | (113.4630, 133.6500) | (104.7890, 142.3230) | In2.Cu | 6.628/2.967 |
| 1110 | VBAT | B.Cu | 0.25 | 0.3420 | (103.6770, 143.1580) | (103.6770, 143.5000) | In2.Cu | 0.342/0.342 |
| 1111 | VBAT | In2.Cu | 0.25 | 1.0000 | (112.2180, 132.4050) | (112.2180, 133.4050) | In1.Cu | 0.000/0.000 |
| 1112 | VBAT | In2.Cu | 0.25 | 0.9000 | (112.4180, 133.6050) | (113.3180, 133.6050) | In1.Cu | 0.406/0.406 |
| 1113 | VBAT | In2.Cu | 0.25 | 3.8184 | (109.5180, 129.7050) | (112.2180, 132.4050) | In1.Cu | 0.000/0.000 |
| 1114 | VBAT | In2.Cu | 0.25 | 29.9119 | (109.5180, 99.7931) | (109.5180, 129.7050) | In1.Cu | 0.000/0.000 |
| 1115 | VBAT | In2.Cu | 0.25 | 17.3774 | (121.8060, 87.5057) | (109.5180, 99.7931) | In1.Cu | 0.550/0.550 |
| 1116 | VBAT | In2.Cu | 0.25 | 0.2828 | (112.2180, 133.4050) | (112.4180, 133.6050) | In1.Cu | 0.000/0.000 |
| 1117 | VBAT | In2.Cu | 0.25 | 0.1518 | (113.3180, 133.6050) | (113.4630, 133.6500) | In1.Cu | 0.152/0.152 |
| 1118 | STACK_PG | F.Cu | 0.20 | 1.2000 | (117.5600, 136.7500) | (118.7600, 136.7500) | In1.Cu | 0.000/0.000 |
| 1119 | STACK_PG | F.Cu | 0.20 | 0.0638 | (127.0019, 138.9719) | (127.0470, 139.0170) | In1.Cu | 0.000/0.000 |
| 1120 | STACK_PG | F.Cu | 0.20 | 0.1500 | (120.8875, 138.8000) | (120.8875, 138.9500) | In1.Cu | 0.000/0.000 |
| 1121 | STACK_PG | F.Cu | 0.20 | 1.2083 | (120.8875, 138.9500) | (121.7419, 139.8044) | In1.Cu | 0.000/0.000 |
| 1122 | STACK_PG | F.Cu | 0.20 | 6.1000 | (105.0620, 134.8500) | (111.1620, 134.8500) | In1.Cu | 0.000/0.000 |
| 1123 | STACK_PG | F.Cu | 0.20 | 1.4142 | (118.7625, 137.3500) | (119.7625, 138.3500) | In1.Cu | 0.550/0.550 |
| 1124 | STACK_PG | F.Cu | 0.20 | 4.2775 | (126.1694, 139.8044) | (121.8919, 139.8044) | In1.Cu | 0.000/0.000 |
| 1125 | STACK_PG | F.Cu | 0.20 | 0.0600 | (118.7600, 136.7500) | (118.8200, 136.7500) | In1.Cu | 0.000/0.000 |
| 1126 | STACK_PG | F.Cu | 0.20 | 1.1773 | (127.0019, 138.9719) | (126.1694, 139.8044) | In1.Cu | 0.000/0.000 |
| 1127 | STACK_PG | F.Cu | 0.20 | 0.6000 | (118.7600, 136.7500) | (118.7625, 137.3500) | In1.Cu | 0.000/0.000 |
| 1128 | STACK_PG | F.Cu | 0.20 | 0.2951 | (118.8200, 136.7500) | (118.8212, 137.0451) | In1.Cu | 0.000/0.000 |
| 1129 | STACK_PG | F.Cu | 0.20 | 1.4000 | (108.7625, 137.3500) | (108.7625, 135.9500) | In1.Cu | 0.550/0.550 |
| 1130 | STACK_PG | F.Cu | 0.20 | 2.4818 | (118.8212, 137.0451) | (120.5761, 138.8000) | In1.Cu | 0.974/0.974 |
| 1131 | STACK_PG | F.Cu | 0.20 | 14.7360 | (127.0470, 139.0170) | (141.7830, 139.0170) | In1.Cu | 0.000/0.000 |
| 1132 | STACK_PG | F.Cu | 0.20 | 2.5000 | (119.9200, 142.1400) | (119.9200, 139.6400) | In1.Cu | 1.101/0.550 |
| 1133 | STACK_PG | F.Cu | 0.20 | 1.5556 | (108.7625, 135.9500) | (109.8625, 134.8500) | In1.Cu | 0.000/0.000 |
| 1134 | STACK_PG | F.Cu | 0.20 | 0.1500 | (121.7419, 139.8044) | (121.8919, 139.8044) | In1.Cu | 0.000/0.000 |
| 1135 | STACK_PG | F.Cu | 0.20 | 0.3069 | (141.7830, 139.0170) | (142.0000, 138.8000) | In1.Cu | 0.000/0.000 |
| 1136 | STACK_PG | F.Cu | 0.20 | 0.3114 | (120.5761, 138.8000) | (120.8875, 138.8000) | In1.Cu | 0.000/0.000 |
| 1142 | STACK_PG | B.Cu | 0.20 | 0.9000 | (116.5200, 146.4400) | (116.5200, 145.5400) | In2.Cu | 0.000/0.000 |
| 1143 | STACK_PG | B.Cu | 0.20 | 1.6971 | (119.9200, 139.6400) | (118.7200, 138.4400) | In2.Cu | 1.697/1.697 |
| 1144 | STACK_PG | B.Cu | 0.20 | 1.1314 | (116.5200, 145.5400) | (117.3200, 144.7400) | In2.Cu | 0.973/0.973 |
| 1145 | STACK_PG | B.Cu | 0.20 | 0.1241 | (109.6200, 139.8400) | (109.5625, 139.9500) | In2.Cu | 0.124/0.124 |
| 1146 | STACK_PG | B.Cu | 0.20 | 1.9799 | (111.0200, 138.4400) | (109.6200, 139.8400) | In2.Cu | 1.175/1.175 |
| 1147 | STACK_PG | B.Cu | 0.20 | 1.1314 | (118.2200, 144.7400) | (119.0200, 143.9400) | In2.Cu | 1.131/1.131 |
| 1148 | STACK_PG | B.Cu | 0.20 | 8.6000 | (119.7625, 138.3500) | (111.1625, 138.3500) | In2.Cu | 5.268/2.373 |
| 1149 | STACK_PG | B.Cu | 0.20 | 0.9000 | (119.0200, 143.9400) | (119.0200, 143.0400) | In2.Cu | 0.900/0.900 |
| 1150 | STACK_PG | B.Cu | 0.20 | 4.4000 | (111.3200, 147.2400) | (115.7200, 147.2400) | In2.Cu | 0.000/0.000 |
| 1151 | STACK_PG | B.Cu | 0.20 | 7.7000 | (118.7200, 138.4400) | (111.0200, 138.4400) | In2.Cu | 4.136/2.104 |
| 1152 | STACK_PG | B.Cu | 0.20 | 1.6971 | (110.1200, 146.0400) | (111.3200, 147.2400) | In2.Cu | 1.100/1.100 |
| 1153 | STACK_PG | B.Cu | 0.20 | 2.2627 | (111.1625, 138.3500) | (109.5625, 139.9500) | In2.Cu | 1.256/1.256 |
| 1154 | STACK_PG | B.Cu | 0.20 | 1.2728 | (119.0200, 143.0400) | (119.9200, 142.1400) | In2.Cu | 1.273/1.273 |
| 1155 | STACK_PG | B.Cu | 0.20 | 0.2000 | (109.5625, 139.9500) | (109.3625, 139.9500) | In2.Cu | 0.200/0.200 |
| 1156 | STACK_PG | B.Cu | 0.20 | 1.1314 | (115.7200, 147.2400) | (116.5200, 146.4400) | In2.Cu | 0.000/0.000 |
| 1157 | STACK_PG | B.Cu | 0.20 | 0.9000 | (117.3200, 144.7400) | (118.2200, 144.7400) | In2.Cu | 0.900/0.900 |
| 1158 | STACK_PG | In2.Cu | 0.20 | 2.0000 | (108.7625, 139.3500) | (108.7625, 137.3500) | In1.Cu | 0.550/0.550 |
| 1159 | STACK_PG | In2.Cu | 0.20 | 0.8485 | (109.3625, 139.9500) | (108.7625, 139.3500) | In1.Cu | 0.550/0.550 |
| 1160 | ADS_START | F.Cu | 0.20 | 0.7962 | (106.5630, 141.4750) | (106.0000, 140.9120) | In1.Cu | 0.000/0.000 |
| 1161 | ADS_START | F.Cu | 0.20 | 1.6971 | (115.1000, 110.6500) | (113.9000, 109.4500) | In1.Cu | 0.783/0.712 |
| 1162 | ADS_START | F.Cu | 0.20 | 0.1000 | (107.8000, 102.2500) | (107.9000, 102.2500) | In1.Cu | 0.100/0.100 |
| 1163 | ADS_START | F.Cu | 0.20 | 2.9698 | (116.1875, 111.6000) | (114.0875, 109.5000) | In1.Cu | 1.526/0.975 |
| 1164 | ADS_START | F.Cu | 0.20 | 0.5000 | (115.6000, 110.6500) | (115.1000, 110.6500) | In1.Cu | 0.500/0.500 |
| 1165 | ADS_START | F.Cu | 0.20 | 0.9000 | (117.0875, 111.6000) | (116.1875, 111.6000) | In1.Cu | 0.000/0.000 |
| 1166 | ADS_START | F.Cu | 0.20 | 0.4000 | (113.9000, 109.4500) | (113.5000, 109.4500) | In1.Cu | 0.400/0.400 |
| 1167 | ADS_START | F.Cu | 0.20 | 0.7962 | (107.1260, 142.0380) | (106.5630, 141.4750) | In1.Cu | 0.534/0.534 |
| 1168 | ADS_START | F.Cu | 0.15 | 1.1375 | (105.6625, 101.2500) | (106.8000, 101.2500) | In1.Cu | 0.000/0.000 |
| 1169 | ADS_START | F.Cu | 0.20 | 1.1850 | (108.3110, 142.0380) | (107.1260, 142.0380) | In1.Cu | 1.185/1.185 |
| 1170 | ADS_START | F.Cu | 0.20 | 1.4142 | (106.8000, 101.2500) | (107.8000, 102.2500) | In1.Cu | 0.480/0.480 |
| 1180 | ADS_START | B.Cu | 0.20 | 10.6066 | (111.2875, 109.5000) | (103.7875, 117.0000) | In2.Cu | 8.206/5.172 |
| 1181 | ADS_START | B.Cu | 0.20 | 2.1213 | (110.7000, 102.2500) | (112.2000, 100.7500) | In2.Cu | 1.054/0.701 |
| 1182 | ADS_START | B.Cu | 0.20 | 2.8000 | (107.9000, 102.2500) | (110.7000, 102.2500) | In2.Cu | 1.993/1.993 |
| 1183 | ADS_START | B.Cu | 0.20 | 0.1169 | (111.0875, 142.0000) | (111.1980, 142.0380) | In2.Cu | 0.000/0.000 |
| 1184 | ADS_START | B.Cu | 0.20 | 1.3000 | (112.2000, 100.7500) | (113.5000, 100.7500) | In2.Cu | 0.741/0.550 |
| 1185 | ADS_START | B.Cu | 0.20 | 2.0676 | (112.6600, 143.5000) | (111.1980, 142.0380) | In2.Cu | 1.568/1.568 |
| 1186 | ADS_START | B.Cu | 0.20 | 6.6000 | (116.2000, 103.4500) | (116.2000, 110.0500) | In2.Cu | 1.542/0.991 |
| 1187 | ADS_START | B.Cu | 0.20 | 2.8000 | (114.0875, 109.5000) | (111.2875, 109.5000) | In2.Cu | 2.800/2.800 |
| 1188 | ADS_START | B.Cu | 0.20 | 2.8870 | (111.1980, 142.0380) | (108.3110, 142.0380) | In2.Cu | 0.550/0.550 |
| 1189 | ADS_START | B.Cu | 0.20 | 3.9000 | (107.1875, 142.0000) | (111.0875, 142.0000) | In2.Cu | 1.674/1.674 |
| 1190 | ADS_START | B.Cu | 0.20 | 0.9899 | (107.2875, 137.3000) | (107.9875, 138.0000) | In2.Cu | 0.550/0.550 |
| 1191 | ADS_START | B.Cu | 0.20 | 3.5000 | (103.7875, 137.3000) | (107.2875, 137.3000) | In2.Cu | 2.393/1.642 |
| 1192 | ADS_START | B.Cu | 0.20 | 0.1231 | (111.4000, 109.4500) | (111.2875, 109.5000) | In2.Cu | 0.123/0.123 |
| 1193 | ADS_START | B.Cu | 0.20 | 20.3000 | (103.7875, 117.0000) | (103.7875, 137.3000) | In2.Cu | 0.086/0.086 |
| 1194 | ADS_START | B.Cu | 0.20 | 2.1000 | (113.5000, 109.4500) | (111.4000, 109.4500) | In2.Cu | 2.100/2.100 |
| 1195 | ADS_START | B.Cu | 0.20 | 0.8485 | (116.2000, 110.0500) | (115.6000, 110.6500) | In2.Cu | 0.551/0.551 |
| 1196 | ADS_START | In2.Cu | 0.20 | 2.8000 | (108.1875, 138.2000) | (108.1875, 141.0000) | In1.Cu | 0.316/0.316 |
| 1197 | ADS_START | In2.Cu | 0.20 | 3.8184 | (113.5000, 100.7500) | (116.2000, 103.4500) | In1.Cu | 1.101/0.550 |
| 1198 | ADS_START | In2.Cu | 0.20 | 0.2828 | (107.9875, 138.0000) | (108.1875, 138.2000) | In1.Cu | 0.283/0.283 |
| 1199 | ADS_START | In2.Cu | 0.20 | 1.4142 | (108.1875, 141.0000) | (107.1875, 142.0000) | In1.Cu | 0.550/0.550 |
| 1200 | ADS_RESET_N | F.Cu | 0.20 | 2.4000 | (107.2000, 102.6500) | (107.2000, 105.0500) | In1.Cu | 0.000/0.000 |
| 1201 | ADS_RESET_N | F.Cu | 0.20 | 1.6645 | (106.1920, 143.0230) | (105.0150, 141.8460) | In1.Cu | 0.689/0.461 |
| 1202 | ADS_RESET_N | F.Cu | 0.20 | 0.5657 | (106.8000, 102.2500) | (107.2000, 102.6500) | In1.Cu | 0.000/0.000 |
| 1203 | ADS_RESET_N | F.Cu | 0.20 | 0.6604 | (102.1340, 141.8460) | (101.6670, 141.3790) | In1.Cu | 0.000/0.000 |
| 1204 | ADS_RESET_N | F.Cu | 0.20 | 0.6604 | (101.6670, 141.3790) | (101.2000, 140.9120) | In1.Cu | 0.000/0.000 |
| 1205 | ADS_RESET_N | F.Cu | 0.20 | 3.5355 | (106.3000, 109.4500) | (108.8000, 111.9500) | In1.Cu | 0.000/0.000 |
| 1206 | ADS_RESET_N | F.Cu | 0.20 | 1.2728 | (107.2000, 105.0500) | (106.3000, 105.9500) | In1.Cu | 0.000/0.000 |
| 1207 | ADS_RESET_N | F.Cu | 0.20 | 1.9204 | (117.0875, 113.8000) | (115.7296, 112.4421) | In1.Cu | 0.291/0.291 |
| 1208 | ADS_RESET_N | F.Cu | 0.20 | 3.5000 | (106.3000, 105.9500) | (106.3000, 109.4500) | In1.Cu | 0.000/0.000 |
| 1209 | ADS_RESET_N | F.Cu | 0.15 | 1.1375 | (105.6625, 102.2500) | (106.8000, 102.2500) | In1.Cu | 0.000/0.000 |
| 1210 | ADS_RESET_N | F.Cu | 0.20 | 1.9629 | (112.6600, 146.0400) | (111.2720, 144.6520) | In1.Cu | 1.100/1.100 |
| 1211 | ADS_RESET_N | F.Cu | 0.20 | 4.2660 | (111.2720, 144.6520) | (107.0060, 144.6520) | In1.Cu | 1.422/1.422 |
| 1212 | ADS_RESET_N | F.Cu | 0.20 | 0.8140 | (106.1920, 143.8370) | (106.1920, 143.0230) | In1.Cu | 0.814/0.814 |
| 1213 | ADS_RESET_N | F.Cu | 0.20 | 2.8810 | (105.0150, 141.8460) | (102.1340, 141.8460) | In1.Cu | 0.000/0.000 |
| 1214 | ADS_RESET_N | F.Cu | 0.20 | 1.0000 | (108.8000, 111.9500) | (108.8000, 112.9500) | In1.Cu | 0.550/0.550 |
| 1215 | ADS_RESET_N | F.Cu | 0.20 | 1.1519 | (107.0060, 144.6520) | (106.1920, 143.8370) | In1.Cu | 0.169/0.169 |
| 1216 | ADS_RESET_N | F.Cu | 0.20 | 0.3093 | (115.7296, 112.4421) | (115.4203, 112.4421) | In1.Cu | 0.309/0.309 |
| 1220 | ADS_RESET_N | B.Cu | 0.20 | 1.5556 | (108.8000, 112.9500) | (109.9000, 111.8500) | In2.Cu | 1.556/1.556 |
| 1221 | ADS_RESET_N | B.Cu | 0.20 | 1.5000 | (109.9000, 111.8500) | (111.4000, 111.8500) | In2.Cu | 1.500/1.500 |
| 1222 | ADS_RESET_N | In2.Cu | 0.20 | 1.6314 | (111.5064, 142.9325) | (112.6600, 141.7789) | In1.Cu | 0.000/0.000 |
| 1223 | ADS_RESET_N | In2.Cu | 0.20 | 0.7071 | (114.8000, 111.8500) | (115.3000, 112.3500) | In1.Cu | 0.400/0.400 |
| 1224 | ADS_RESET_N | In2.Cu | 0.20 | 1.6314 | (112.6600, 146.0400) | (111.5064, 144.8864) | In1.Cu | 1.100/1.100 |
| 1225 | ADS_RESET_N | In2.Cu | 0.20 | 4.8017 | (112.6600, 141.7789) | (112.6600, 136.9772) | In1.Cu | 0.000/0.000 |
| 1226 | ADS_RESET_N | In2.Cu | 0.20 | 2.4522 | (112.6600, 136.9772) | (114.3940, 135.2432) | In1.Cu | 0.000/0.000 |
| 1227 | ADS_RESET_N | In2.Cu | 0.20 | 0.1515 | (115.3000, 112.3500) | (115.4203, 112.4421) | In1.Cu | 0.152/0.152 |
| 1228 | ADS_RESET_N | In2.Cu | 0.20 | 1.4514 | (114.3940, 113.4684) | (115.4203, 112.4421) | In1.Cu | 0.550/0.550 |
| 1229 | ADS_RESET_N | In2.Cu | 0.20 | 21.7748 | (114.3940, 135.2432) | (114.3940, 113.4684) | In1.Cu | 0.000/0.000 |
| 1230 | ADS_RESET_N | In2.Cu | 0.20 | 3.4000 | (111.4000, 111.8500) | (114.8000, 111.8500) | In1.Cu | 0.550/0.550 |
| 1231 | ADS_RESET_N | In2.Cu | 0.20 | 1.9539 | (111.5064, 144.8864) | (111.5064, 142.9325) | In1.Cu | 0.565/0.565 |
| 1232 | ADS_CS1_N | F.Cu | 0.20 | 1.1787 | (114.0340, 140.0790) | (113.2000, 140.9120) | In1.Cu | 0.000/0.000 |
| 1233 | ADS_CS1_N | F.Cu | 0.20 | 2.2380 | (116.2720, 140.0790) | (114.0340, 140.0790) | In1.Cu | 0.000/0.000 |
| 1234 | ADS_CS1_N | F.Cu | 0.20 | 2.9984 | (117.0875, 94.5882) | (114.9673, 96.7084) | In1.Cu | 0.000/0.000 |
| 1235 | ADS_CS1_N | F.Cu | 0.20 | 1.6521 | (114.9673, 100.3046) | (116.1355, 101.4728) | In1.Cu | 0.550/0.550 |
| 1236 | ADS_CS1_N | F.Cu | 0.20 | 1.2120 | (110.1450, 102.8570) | (109.2880, 102.0000) | In1.Cu | 0.000/0.000 |
| 1237 | ADS_CS1_N | F.Cu | 0.20 | 0.6210 | (110.1450, 103.4780) | (110.1450, 102.8570) | In1.Cu | 0.550/0.550 |
| 1238 | ADS_CS1_N | F.Cu | 0.20 | 1.9540 | (116.8450, 142.6050) | (116.8450, 140.6510) | In1.Cu | 0.000/0.000 |
| 1239 | ADS_CS1_N | F.Cu | 0.20 | 3.5962 | (114.9673, 96.7084) | (114.9673, 100.3046) | In1.Cu | 0.000/0.000 |
| 1240 | ADS_CS1_N | F.Cu | 0.20 | 0.1882 | (117.0875, 94.4000) | (117.0875, 94.5882) | In1.Cu | 0.000/0.000 |
| 1241 | ADS_CS1_N | F.Cu | 0.20 | 1.2657 | (117.7400, 143.5000) | (116.8450, 142.6050) | In1.Cu | 1.100/1.100 |
| 1242 | ADS_CS1_N | F.Cu | 0.20 | 0.8096 | (116.8450, 140.6510) | (116.2720, 140.0790) | In1.Cu | 0.000/0.000 |
| 1245 | ADS_CS1_N | B.Cu | 0.20 | 1.5000 | (111.7450, 103.4728) | (110.2450, 103.4728) | In2.Cu | 0.450/0.450 |
| 1246 | ADS_CS1_N | B.Cu | 0.20 | 1.6000 | (112.1502, 101.4728) | (112.1450, 103.0728) | In2.Cu | 0.821/0.821 |
| 1247 | ADS_CS1_N | B.Cu | 0.20 | 0.1001 | (110.2450, 103.4728) | (110.1450, 103.4780) | In2.Cu | 0.100/0.100 |
| 1248 | ADS_CS1_N | B.Cu | 0.20 | 0.5657 | (112.1450, 103.0728) | (111.7450, 103.4728) | In2.Cu | 0.119/0.119 |
| 1249 | ADS_CS1_N | B.Cu | 0.20 | 3.9853 | (116.1355, 101.4728) | (112.1502, 101.4728) | In2.Cu | 1.542/0.991 |
| 1250 | ADS_CS1_N | In2.Cu | 0.20 | 10.7410 | (117.7400, 111.0730) | (110.1450, 103.4780) | In1.Cu | 0.550/0.550 |
| 1251 | ADS_CS1_N | In2.Cu | 0.20 | 32.4270 | (117.7400, 143.5000) | (117.7400, 111.0730) | In1.Cu | 1.101/1.101 |
| 1252 | ADS_CS2_N | F.Cu | 0.20 | 1.1894 | (113.8820, 146.3510) | (114.7230, 147.1920) | In1.Cu | 0.000/0.000 |
| 1253 | ADS_CS2_N | F.Cu | 0.20 | 2.4177 | (115.3779, 130.3096) | (117.0875, 128.6000) | In1.Cu | 0.313/0.313 |
| 1254 | ADS_CS2_N | F.Cu | 0.20 | 0.8485 | (108.6875, 105.6000) | (109.2875, 105.0000) | In1.Cu | 0.550/0.550 |
| 1255 | ADS_CS2_N | F.Cu | 0.20 | 0.8030 | (113.8820, 145.5480) | (113.8820, 146.3510) | In1.Cu | 0.000/0.000 |
| 1256 | ADS_CS2_N | F.Cu | 0.20 | 0.2867 | (115.0912, 130.3096) | (115.3779, 130.3096) | In1.Cu | 0.287/0.287 |
| 1257 | ADS_CS2_N | F.Cu | 0.20 | 1.2678 | (112.9850, 144.6520) | (113.8820, 145.5480) | In1.Cu | 0.000/0.000 |
| 1258 | ADS_CS2_N | F.Cu | 0.20 | 9.2000 | (106.4875, 119.8000) | (106.4875, 110.6000) | In1.Cu | 1.101/0.550 |
| 1259 | ADS_CS2_N | F.Cu | 0.20 | 0.4342 | (115.6000, 140.9120) | (115.2930, 141.2190) | In1.Cu | 0.000/0.000 |
| 1260 | ADS_CS2_N | F.Cu | 0.20 | 1.9810 | (114.1640, 142.3480) | (112.1830, 142.3480) | In1.Cu | 0.000/0.000 |
| 1261 | ADS_CS2_N | F.Cu | 0.20 | 1.6292 | (116.5880, 147.1920) | (117.7400, 146.0400) | In1.Cu | 1.100/1.100 |
| 1262 | ADS_CS2_N | F.Cu | 0.20 | 0.9546 | (111.5080, 143.9770) | (112.1830, 144.6520) | In1.Cu | 0.000/0.000 |
| 1263 | ADS_CS2_N | F.Cu | 0.20 | 0.8020 | (112.1830, 144.6520) | (112.9850, 144.6520) | In1.Cu | 0.000/0.000 |
| 1264 | ADS_CS2_N | F.Cu | 0.20 | 7.0711 | (115.3875, 128.7000) | (110.3875, 123.7000) | In1.Cu | 0.550/0.550 |
| 1265 | ADS_CS2_N | F.Cu | 0.20 | 0.9540 | (111.5080, 143.0230) | (111.5080, 143.9770) | In1.Cu | 0.564/0.564 |
| 1266 | ADS_CS2_N | F.Cu | 0.20 | 1.8650 | (114.7230, 147.1920) | (116.5880, 147.1920) | In1.Cu | 0.000/0.000 |
| 1267 | ADS_CS2_N | F.Cu | 0.20 | 0.4000 | (109.2875, 105.0000) | (109.2875, 104.6000) | In1.Cu | 0.000/0.000 |
| 1268 | ADS_CS2_N | F.Cu | 0.20 | 1.5966 | (115.2930, 141.2190) | (114.1640, 142.3480) | In1.Cu | 0.000/0.000 |
| 1269 | ADS_CS2_N | F.Cu | 0.20 | 0.9546 | (112.1830, 142.3480) | (111.5080, 143.0230) | In1.Cu | 0.000/0.000 |
| 1270 | ADS_CS2_N | F.Cu | 0.20 | 1.6000 | (116.9875, 128.7000) | (115.3875, 128.7000) | In1.Cu | 0.000/0.000 |
| 1276 | ADS_CS2_N | B.Cu | 0.20 | 2.8000 | (108.6875, 108.4000) | (108.6875, 105.6000) | In2.Cu | 0.550/0.550 |
| 1277 | ADS_CS2_N | B.Cu | 0.20 | 5.5154 | (110.3875, 123.7000) | (106.4875, 119.8000) | In2.Cu | 3.303/1.761 |
| 1278 | ADS_CS2_N | B.Cu | 0.20 | 3.1113 | (106.4875, 110.6000) | (108.6875, 108.4000) | In2.Cu | 2.682/2.682 |
| 1279 | ADS_CS2_N | In2.Cu | 0.20 | 0.1605 | (113.9483, 140.3096) | (114.0483, 140.4352) | In1.Cu | 0.000/0.000 |
| 1280 | ADS_CS2_N | In2.Cu | 0.20 | 1.1000 | (113.5483, 138.8096) | (113.5483, 139.9096) | In1.Cu | 0.000/0.000 |
| 1281 | ADS_CS2_N | In2.Cu | 0.20 | 0.0429 | (115.0912, 130.3096) | (115.0483, 130.3096) | In1.Cu | 0.043/0.043 |
| 1282 | ADS_CS2_N | In2.Cu | 0.20 | 0.5657 | (113.5483, 139.9096) | (113.9483, 140.3096) | In1.Cu | 0.000/0.000 |
| 1283 | ADS_CS2_N | In2.Cu | 0.20 | 2.1213 | (115.0483, 137.3096) | (113.5483, 138.8096) | In1.Cu | 0.000/0.000 |
| 1284 | ADS_CS2_N | In2.Cu | 0.20 | 1.0710 | (114.8056, 144.7718) | (114.0483, 144.0145) | In1.Cu | 0.000/0.000 |
| 1285 | ADS_CS2_N | In2.Cu | 0.20 | 7.0000 | (115.0483, 130.3096) | (115.0483, 137.3096) | In1.Cu | 0.551/0.551 |
| 1286 | ADS_CS2_N | In2.Cu | 0.20 | 3.5793 | (114.0483, 144.0145) | (114.0483, 140.4352) | In1.Cu | 0.000/0.000 |
| 1287 | ADS_CS2_N | In2.Cu | 0.20 | 1.7935 | (117.7400, 146.0400) | (116.4718, 144.7718) | In1.Cu | 1.100/1.100 |
| 1288 | ADS_CS2_N | In2.Cu | 0.20 | 1.6662 | (116.4718, 144.7718) | (114.8056, 144.7718) | In1.Cu | 0.000/0.000 |
| 1289 | SPI_MISO | F.Cu | 0.20 | 0.5445 | (109.5270, 97.6756) | (109.9120, 98.0607) | In1.Cu | 0.545/0.545 |
| 1290 | SPI_MISO | F.Cu | 0.20 | 0.5388 | (109.9120, 98.0607) | (109.9120, 98.5995) | In1.Cu | 0.008/0.008 |
| 1291 | SPI_MISO | F.Cu | 0.20 | 0.5626 | (122.0700, 95.3500) | (122.4680, 94.9523) | In1.Cu | 0.550/0.550 |
| 1292 | SPI_MISO | F.Cu | 0.20 | 0.9320 | (121.1380, 95.3500) | (122.0700, 95.3500) | In1.Cu | 0.000/0.000 |
| 1293 | SPI_MISO | F.Cu | 0.20 | 0.4005 | (109.9120, 98.5995) | (109.9120, 99.0000) | In1.Cu | 0.000/0.000 |
| 1296 | SPI_MISO | B.Cu | 0.20 | 3.8518 | (122.4680, 94.9523) | (119.7440, 97.6756) | In2.Cu | 2.603/2.603 |
| 1297 | SPI_MISO | B.Cu | 0.20 | 10.2170 | (119.7440, 97.6756) | (109.5270, 97.6756) | In2.Cu | 3.631/2.640 |
| 1298 | SPI_MISO | In2.Cu | 0.20 | 42.7812 | (120.9775, 96.4428) | (120.9775, 139.2240) | In1.Cu | 0.000/0.000 |
| 1299 | SPI_MISO | In2.Cu | 0.20 | 0.6966 | (120.9775, 139.2240) | (121.4701, 139.7166) | In1.Cu | 0.000/0.000 |
| 1300 | SPI_MISO | In2.Cu | 0.20 | 1.6831 | (121.4701, 144.8499) | (120.2800, 146.0400) | In1.Cu | 1.100/1.100 |
| 1301 | SPI_MISO | In2.Cu | 0.20 | 2.1079 | (122.4680, 94.9523) | (120.9775, 96.4428) | In1.Cu | 0.550/0.550 |
| 1302 | SPI_MISO | In2.Cu | 0.20 | 5.1333 | (121.4701, 139.7166) | (121.4701, 144.8499) | In1.Cu | 0.000/0.000 |
| 1303 | SPI_MOSI | F.Cu | 0.20 | 1.1314 | (112.7346, 129.8000) | (111.9346, 130.6000) | In1.Cu | 0.000/0.000 |
| 1304 | SPI_MOSI | F.Cu | 0.20 | 0.4243 | (109.4346, 133.9000) | (109.1346, 134.2000) | In1.Cu | 0.424/0.424 |
| 1305 | SPI_MOSI | F.Cu | 0.20 | 1.5000 | (109.4346, 132.4000) | (109.4346, 133.9000) | In1.Cu | 0.162/0.162 |
| 1306 | SPI_MOSI | F.Cu | 0.20 | 0.8187 | (115.6190, 98.8874) | (115.6190, 98.0687) | In1.Cu | 0.550/0.550 |
| 1307 | SPI_MOSI | F.Cu | 0.20 | 0.3221 | (111.1221, 140.9125) | (110.8000, 140.9125) | In1.Cu | 0.000/0.000 |
| 1308 | SPI_MOSI | F.Cu | 0.20 | 0.5000 | (106.7346, 104.0000) | (106.7346, 103.5000) | In1.Cu | 0.000/0.000 |
| 1309 | SPI_MOSI | F.Cu | 0.20 | 1.6971 | (105.5346, 108.8000) | (104.3346, 107.6000) | In1.Cu | 0.550/0.550 |
| 1310 | SPI_MOSI | F.Cu | 0.20 | 1.4000 | (114.1346, 129.8000) | (112.7346, 129.8000) | In1.Cu | 0.000/0.000 |
| 1311 | SPI_MOSI | F.Cu | 0.20 | 2.1000 | (116.8346, 132.5000) | (114.7346, 132.5000) | In1.Cu | 0.550/0.550 |
| 1312 | SPI_MOSI | F.Cu | 0.20 | 0.6000 | (111.9346, 130.6000) | (111.9346, 131.2000) | In1.Cu | 0.000/0.000 |
| 1313 | SPI_MOSI | F.Cu | 0.20 | 0.7785 | (105.6625, 103.2500) | (106.4410, 103.2500) | In1.Cu | 0.000/0.000 |
| 1314 | SPI_MOSI | F.Cu | 0.20 | 1.1490 | (111.9346, 140.1000) | (111.1221, 140.9125) | In1.Cu | 0.550/0.550 |
| 1315 | SPI_MOSI | F.Cu | 0.20 | 0.4243 | (114.7346, 132.5000) | (114.4346, 132.2000) | In1.Cu | 0.000/0.000 |
| 1316 | SPI_MOSI | F.Cu | 0.20 | 2.2627 | (105.1346, 105.6000) | (106.7346, 104.0000) | In1.Cu | 0.000/0.000 |
| 1317 | SPI_MOSI | F.Cu | 0.20 | 1.3000 | (111.5346, 131.6000) | (110.2346, 131.6000) | In1.Cu | 0.000/0.000 |
| 1318 | SPI_MOSI | F.Cu | 0.20 | 0.4243 | (114.4346, 130.1000) | (114.1346, 129.8000) | In1.Cu | 0.000/0.000 |
| 1319 | SPI_MOSI | F.Cu | 0.20 | 0.2828 | (106.7346, 103.5000) | (106.5346, 103.3000) | In1.Cu | 0.000/0.000 |
| 1320 | SPI_MOSI | F.Cu | 0.20 | 1.4142 | (106.5346, 125.8000) | (105.5346, 124.8000) | In1.Cu | 0.550/0.550 |
| 1321 | SPI_MOSI | F.Cu | 0.20 | 0.7000 | (104.4346, 105.6000) | (105.1346, 105.6000) | In1.Cu | 0.550/0.550 |
| 1322 | SPI_MOSI | F.Cu | 0.20 | 0.5657 | (111.9346, 131.2000) | (111.5346, 131.6000) | In1.Cu | 0.000/0.000 |
| 1323 | SPI_MOSI | F.Cu | 0.20 | 0.1061 | (106.5346, 103.3000) | (106.4410, 103.2500) | In1.Cu | 0.000/0.000 |
| 1324 | SPI_MOSI | F.Cu | 0.20 | 1.1314 | (110.2346, 131.6000) | (109.4346, 132.4000) | In1.Cu | 0.000/0.000 |
| 1325 | SPI_MOSI | F.Cu | 0.20 | 16.0000 | (105.5346, 124.8000) | (105.5346, 108.8000) | In1.Cu | 0.000/0.000 |
| 1326 | SPI_MOSI | F.Cu | 0.20 | 2.1000 | (114.4346, 132.2000) | (114.4346, 130.1000) | In1.Cu | 0.000/0.000 |
| 1327 | SPI_MOSI | F.Cu | 0.20 | 2.0773 | (115.6190, 98.0687) | (117.0880, 96.6000) | In1.Cu | 0.000/0.000 |
| 1338 | SPI_MOSI | B.Cu | 0.20 | 4.8083 | (119.4200, 140.1000) | (122.8200, 143.5000) | In2.Cu | 4.495/3.395 |
| 1339 | SPI_MOSI | B.Cu | 0.20 | 0.1414 | (106.4346, 125.9000) | (106.5346, 125.8000) | In2.Cu | 0.141/0.141 |
| 1340 | SPI_MOSI | B.Cu | 0.20 | 7.5000 | (111.9346, 140.1000) | (119.4346, 140.1000) | In2.Cu | 5.334/2.297 |
| 1341 | SPI_MOSI | B.Cu | 0.20 | 0.1414 | (104.3346, 107.6000) | (104.4346, 107.5000) | In2.Cu | 0.141/0.141 |
| 1342 | SPI_MOSI | B.Cu | 0.20 | 0.0346 | (104.4346, 105.6000) | (104.4000, 105.6000) | In2.Cu | 0.035/0.035 |
| 1343 | SPI_MOSI | B.Cu | 0.20 | 4.3841 | (113.7000, 105.0000) | (116.8000, 101.9000) | In2.Cu | 1.402/0.701 |
| 1344 | SPI_MOSI | B.Cu | 0.20 | 0.1387 | (115.7000, 99.0000) | (115.6190, 98.8874) | In2.Cu | 0.139/0.139 |
| 1345 | SPI_MOSI | B.Cu | 0.20 | 1.8000 | (118.6346, 132.5000) | (116.8346, 132.5000) | In2.Cu | 1.256/1.256 |
| 1346 | SPI_MOSI | B.Cu | 0.20 | 1.1314 | (111.8000, 105.7000) | (112.6000, 104.9000) | In2.Cu | 0.751/0.751 |
| 1347 | SPI_MOSI | B.Cu | 0.20 | 5.7000 | (105.1000, 104.9000) | (110.8000, 104.9000) | In2.Cu | 3.458/1.657 |
| 1348 | SPI_MOSI | B.Cu | 0.20 | 0.5000 | (112.6000, 104.9000) | (113.1000, 104.9000) | In2.Cu | 0.000/0.000 |
| 1349 | SPI_MOSI | B.Cu | 0.20 | 1.1314 | (110.8000, 104.9000) | (111.6000, 105.7000) | In2.Cu | 1.131/1.131 |
| 1350 | SPI_MOSI | B.Cu | 0.20 | 0.2828 | (119.4346, 140.1000) | (119.6346, 140.3000) | In2.Cu | 0.283/0.283 |
| 1351 | SPI_MOSI | B.Cu | 0.20 | 0.5000 | (113.2000, 105.0000) | (113.7000, 105.0000) | In2.Cu | 0.000/0.000 |
| 1352 | SPI_MOSI | B.Cu | 0.20 | 0.9899 | (104.4000, 105.6000) | (105.1000, 104.9000) | In2.Cu | 0.990/0.990 |
| 1353 | SPI_MOSI | B.Cu | 0.20 | 0.2000 | (111.6000, 105.7000) | (111.8000, 105.7000) | In2.Cu | 0.200/0.200 |
| 1354 | SPI_MOSI | B.Cu | 0.20 | 0.8000 | (119.6346, 140.3000) | (120.4346, 140.3000) | In2.Cu | 0.800/0.800 |
| 1355 | SPI_MOSI | B.Cu | 0.20 | 0.2828 | (120.4346, 140.3000) | (120.6346, 140.1000) | In2.Cu | 0.283/0.283 |
| 1356 | SPI_MOSI | B.Cu | 0.20 | 4.2426 | (109.4346, 136.7000) | (106.4346, 133.7000) | In2.Cu | 3.134/2.383 |
| 1357 | SPI_MOSI | B.Cu | 0.20 | 1.8000 | (116.8000, 101.9000) | (116.8000, 100.1000) | In2.Cu | 0.000/0.000 |
| 1358 | SPI_MOSI | B.Cu | 0.20 | 0.1414 | (113.1000, 104.9000) | (113.2000, 105.0000) | In2.Cu | 0.000/0.000 |
| 1359 | SPI_MOSI | B.Cu | 0.20 | 1.9000 | (104.4346, 107.5000) | (104.4346, 105.6000) | In2.Cu | 0.994/0.550 |
| 1360 | SPI_MOSI | B.Cu | 0.20 | 7.8000 | (106.4346, 133.7000) | (106.4346, 125.9000) | In2.Cu | 1.434/0.991 |
| 1361 | SPI_MOSI | B.Cu | 0.20 | 1.5556 | (116.8000, 100.1000) | (115.7000, 99.0000) | In2.Cu | 0.414/0.414 |
| 1362 | SPI_MOSI | B.Cu | 0.20 | 1.8000 | (118.6346, 134.3000) | (118.6346, 132.5000) | In2.Cu | 0.550/0.550 |
| 1363 | SPI_MOSI | In2.Cu | 0.20 | 3.2000 | (120.5346, 139.4000) | (120.5346, 136.2000) | In1.Cu | 0.000/0.000 |
| 1364 | SPI_MOSI | In2.Cu | 0.20 | 2.2000 | (109.1346, 134.2000) | (109.1346, 136.4000) | In1.Cu | 0.713/0.550 |
| 1365 | SPI_MOSI | In2.Cu | 0.20 | 0.1414 | (120.6346, 139.5000) | (120.5346, 139.4000) | In1.Cu | 0.000/0.000 |
| 1366 | SPI_MOSI | In2.Cu | 0.20 | 0.4243 | (109.1346, 136.4000) | (109.4346, 136.7000) | In1.Cu | 0.424/0.424 |
| 1367 | SPI_MOSI | In2.Cu | 0.20 | 2.6870 | (120.5346, 136.2000) | (118.6346, 134.3000) | In1.Cu | 0.550/0.550 |
| 1368 | SPI_MOSI | In2.Cu | 0.20 | 0.6000 | (120.6346, 140.1000) | (120.6346, 139.5000) | In1.Cu | 0.550/0.550 |
| 1369 | ADS_CLK | F.Cu | 0.20 | 0.7000 | (134.0000, 134.6000) | (133.3000, 134.6000) | In1.Cu | 0.550/0.550 |
| 1370 | ADS_CLK | F.Cu | 0.20 | 0.5750 | (132.8125, 135.1000) | (132.8125, 135.6750) | In1.Cu | 0.000/0.000 |
| 1371 | ADS_CLK | F.Cu | 0.20 | 0.1500 | (130.9875, 137.5000) | (130.9875, 137.3500) | In1.Cu | 0.000/0.000 |
| 1372 | ADS_CLK | F.Cu | 0.20 | 0.7706 | (105.6625, 101.7500) | (104.8919, 101.7500) | In1.Cu | 0.000/0.000 |
| 1373 | ADS_CLK | F.Cu | 0.20 | 0.1500 | (132.6625, 135.6750) | (132.8125, 135.6750) | In1.Cu | 0.000/0.000 |
| 1374 | ADS_CLK | F.Cu | 0.20 | 0.9900 | (131.7400, 138.3000) | (131.0400, 137.6000) | In1.Cu | 0.550/0.550 |
| 1375 | ADS_CLK | F.Cu | 0.20 | 1.0605 | (104.8919, 101.7500) | (104.1420, 101.0001) | In1.Cu | 0.550/0.550 |
| 1376 | ADS_CLK | F.Cu | 0.20 | 2.3688 | (130.9875, 137.3500) | (132.6625, 135.6750) | In1.Cu | 0.000/0.000 |
| 1377 | ADS_CLK | F.Cu | 0.20 | 0.1129 | (131.0400, 137.6000) | (130.9875, 137.5000) | In1.Cu | 0.000/0.000 |
| 1378 | ADS_CLK | F.Cu | 0.20 | 0.1329 | (132.9000, 135.0000) | (132.8125, 135.1000) | In1.Cu | 0.000/0.000 |
| 1379 | ADS_CLK | F.Cu | 0.20 | 2.2627 | (142.0000, 122.3000) | (140.4000, 123.9000) | In1.Cu | 0.550/0.550 |
| 1380 | ADS_CLK | F.Cu | 0.20 | 0.5657 | (133.3000, 134.6000) | (132.9000, 135.0000) | In1.Cu | 0.000/0.000 |
| 1386 | ADS_CLK | B.Cu | 0.20 | 8.2604 | (124.5990, 137.6590) | (130.4400, 143.5000) | In2.Cu | 1.100/1.100 |
| 1387 | ADS_CLK | B.Cu | 0.20 | 14.0555 | (110.5435, 137.6590) | (124.5990, 137.6590) | In2.Cu | 8.149/3.939 |
| 1388 | ADS_CLK | B.Cu | 0.20 | 9.0510 | (140.4000, 128.2000) | (134.0000, 134.6000) | In2.Cu | 0.550/0.550 |
| 1389 | ADS_CLK | B.Cu | 0.20 | 1.8385 | (130.4400, 143.5000) | (131.7400, 142.2000) | In2.Cu | 1.100/1.100 |
| 1390 | ADS_CLK | B.Cu | 0.20 | 4.3000 | (140.4000, 123.9000) | (140.4000, 128.2000) | In2.Cu | 0.550/0.550 |
| 1391 | ADS_CLK | B.Cu | 0.20 | 3.9000 | (131.7400, 142.2000) | (131.7400, 138.3000) | In2.Cu | 0.550/0.550 |
| 1392 | ADS_CLK | In2.Cu | 0.20 | 2.4134 | (105.8485, 102.7065) | (104.1420, 101.0000) | In1.Cu | 0.550/0.550 |
| 1393 | ADS_CLK | In2.Cu | 0.20 | 7.7053 | (111.2970, 133.5545) | (105.8485, 128.1060) | In1.Cu | 0.000/0.000 |
| 1394 | ADS_CLK | In2.Cu | 0.20 | 1.0656 | (110.5435, 137.6590) | (111.2970, 136.9055) | In1.Cu | 0.550/0.550 |
| 1395 | ADS_CLK | In2.Cu | 0.20 | 3.3510 | (111.2970, 136.9055) | (111.2970, 133.5545) | In1.Cu | 0.000/0.000 |
| 1396 | ADS_CLK | In2.Cu | 0.20 | 25.3995 | (105.8485, 128.1060) | (105.8485, 102.7065) | In1.Cu | 0.000/0.000 |
| 1397 | BUF_SPI_MOSI | F.Cu | 0.20 | 2.1750 | (118.9125, 96.6000) | (121.0875, 96.6000) | In1.Cu | 0.000/0.000 |
| 1398 | BUF_SPI_MOSI | F.Cu | 0.20 | 0.0707 | (121.0875, 96.6000) | (121.1375, 96.6500) | In1.Cu | 0.000/0.000 |
| 1399 | BUF_ADS_RESET_N | F.Cu | 0.20 | 0.4342 | (119.2190, 113.4930) | (118.9120, 113.8000) | In1.Cu | 0.000/0.000 |
| 1400 | BUF_ADS_RESET_N | F.Cu | 0.20 | 1.6872 | (120.4120, 112.3000) | (119.2190, 113.4930) | In1.Cu | 0.000/0.000 |
| 1401 | BUF_ADS_RESET_N | F.Cu | 0.20 | 0.7255 | (121.1375, 112.3000) | (120.4120, 112.3000) | In1.Cu | 0.000/0.000 |
| 1402 | EEG6 | F.Cu | 0.20 | 0.7933 | (94.3375, 98.7500) | (93.5442, 98.7500) | In1.Cu | 0.000/0.000 |
| 1403 | EEG6 | F.Cu | 0.20 | 0.2558 | (93.2886, 98.4944) | (93.2886, 98.2386) | In1.Cu | 0.000/0.000 |
| 1404 | EEG6 | F.Cu | 0.20 | 0.3615 | (93.5442, 98.7500) | (93.2886, 98.4944) | In1.Cu | 0.000/0.000 |
| 1405 | EEG6 | F.Cu | 0.20 | 0.1500 | (93.1386, 98.2386) | (93.2886, 98.2386) | In1.Cu | 0.000/0.000 |
| 1406 | EEG6 | F.Cu | 0.20 | 7.1964 | (88.0500, 93.1500) | (93.1386, 98.2386) | In1.Cu | 0.000/0.000 |
| 1407 | EEG6 | F.Cu | 0.20 | 0.1500 | (88.0500, 93.0000) | (88.0500, 93.1500) | In1.Cu | 0.000/0.000 |
| 1408 | EEG6 | F.Cu | 0.20 | 3.6125 | (84.4375, 93.0000) | (88.0500, 93.0000) | In1.Cu | 0.000/0.000 |
| 1409 | EEG6 | F.Cu | 0.20 | 12.0562 | (75.9125, 75.0000) | (84.4375, 83.5250) | In1.Cu | 0.000/0.000 |
| 1410 | EEG6 | F.Cu | 0.20 | 9.4750 | (84.4375, 83.5250) | (84.4375, 93.0000) | In1.Cu | 0.000/0.000 |
| 1411 | BUF_ADS_START | F.Cu | 0.20 | 0.0707 | (118.9625, 111.6500) | (118.9125, 111.6000) | In1.Cu | 0.000/0.000 |
| 1412 | BUF_ADS_START | F.Cu | 0.20 | 2.1750 | (121.1375, 111.6500) | (118.9625, 111.6500) | In1.Cu | 0.000/0.000 |
| 1413 | EEG4 | F.Cu | 0.20 | 2.1086 | (82.9465, 99.0000) | (84.4375, 100.4910) | In1.Cu | 0.000/0.000 |
| 1414 | EEG4 | F.Cu | 0.20 | 1.2190 | (88.0500, 102.2190) | (88.0500, 101.0000) | In1.Cu | 0.421/0.421 |
| 1415 | EEG4 | F.Cu | 0.20 | 0.6068 | (93.0629, 100.3210) | (93.4920, 100.7500) | In1.Cu | 0.550/0.550 |
| 1416 | EEG4 | F.Cu | 0.20 | 0.1657 | (87.9328, 102.3362) | (88.0500, 102.2190) | In1.Cu | 0.166/0.166 |
| 1417 | EEG4 | F.Cu | 0.20 | 5.6569 | (75.9125, 95.0000) | (79.9125, 99.0000) | In1.Cu | 0.000/0.000 |
| 1418 | EEG4 | F.Cu | 0.20 | 3.6125 | (84.4375, 101.0000) | (88.0500, 101.0000) | In1.Cu | 0.000/0.000 |
| 1419 | EEG4 | F.Cu | 0.20 | 0.8455 | (93.4920, 100.7500) | (94.3375, 100.7500) | In1.Cu | 0.000/0.000 |
| 1420 | EEG4 | F.Cu | 0.20 | 0.5090 | (84.4375, 100.4910) | (84.4375, 101.0000) | In1.Cu | 0.000/0.000 |
| 1421 | EEG4 | F.Cu | 0.20 | 3.0340 | (79.9125, 99.0000) | (82.9465, 99.0000) | In1.Cu | 0.000/0.000 |
| 1425 | EEG4 | B.Cu | 0.20 | 1.8735 | (91.7382, 98.9962) | (93.0629, 100.3210) | In2.Cu | 0.550/0.550 |
| 1426 | EEG4 | B.Cu | 0.20 | 2.9354 | (88.8028, 98.9962) | (91.7382, 98.9962) | In2.Cu | 0.550/0.550 |
| 1427 | EEG4 | In2.Cu | 0.20 | 0.7000 | (87.8328, 99.7662) | (87.1328, 99.7662) | In1.Cu | 0.000/0.000 |
| 1428 | EEG4 | In2.Cu | 0.20 | 2.3000 | (87.0328, 99.8662) | (87.0328, 102.1662) | In1.Cu | 0.000/0.000 |
| 1429 | EEG4 | In2.Cu | 0.20 | 0.1414 | (87.1328, 99.7662) | (87.0328, 99.8662) | In1.Cu | 0.000/0.000 |
| 1430 | EEG4 | In2.Cu | 0.20 | 0.1414 | (87.9328, 99.8662) | (87.8328, 99.7662) | In1.Cu | 0.000/0.000 |
| 1431 | EEG4 | In2.Cu | 0.20 | 0.6000 | (87.2328, 102.3662) | (87.8328, 102.3662) | In1.Cu | 0.451/0.451 |
| 1432 | EEG4 | In2.Cu | 0.20 | 0.1044 | (87.8328, 102.3662) | (87.9328, 102.3362) | In1.Cu | 0.104/0.104 |
| 1433 | EEG4 | In2.Cu | 0.20 | 0.2828 | (87.0328, 102.1662) | (87.2328, 102.3662) | In1.Cu | 0.000/0.000 |
| 1434 | EEG4 | In2.Cu | 0.20 | 1.2304 | (88.8028, 98.9962) | (87.9328, 99.8662) | In1.Cu | 0.550/0.550 |
| 1435 | BUF_ADS_CS3_N | F.Cu | 0.20 | 1.7678 | (118.9125, 126.4000) | (120.1625, 127.6500) | In1.Cu | 0.000/0.000 |
| 1436 | BUF_ADS_CS3_N | F.Cu | 0.20 | 0.9750 | (120.1625, 127.6500) | (121.1375, 127.6500) | In1.Cu | 0.000/0.000 |
| 1437 | VBAT_DIODE | F.Cu | 0.25 | 6.0000 | (104.0000, 68.0000) | (110.0000, 68.0000) | In1.Cu | 1.100/1.100 |
| 1438 | BUF_ADS_CS1_N | F.Cu | 0.20 | 0.7657 | (120.3718, 96.0000) | (121.1375, 96.0000) | In1.Cu | 0.000/0.000 |
| 1439 | BUF_ADS_CS1_N | F.Cu | 0.20 | 2.0638 | (118.9125, 94.5407) | (120.3718, 96.0000) | In1.Cu | 0.000/0.000 |
| 1440 | BUF_ADS_CS1_N | F.Cu | 0.20 | 0.1407 | (118.9125, 94.4000) | (118.9125, 94.5407) | In1.Cu | 0.000/0.000 |
| 1441 | ADS_DOUT | F.Cu | 0.20 | 1.5829 | (104.0796, 98.7500) | (105.6625, 98.7500) | In1.Cu | 0.501/0.501 |
| 1442 | ADS_DOUT | F.Cu | 0.20 | 0.4149 | (108.0875, 99.0000) | (107.7941, 99.2934) | In1.Cu | 0.000/0.000 |
| 1443 | ADS_DOUT | F.Cu | 0.20 | 1.3932 | (107.7941, 99.2934) | (107.7941, 100.6866) | In1.Cu | 0.550/0.550 |
| 1444 | ADS_DOUT | F.Cu | 0.20 | 0.0694 | (104.0305, 98.7991) | (104.0796, 98.7500) | In1.Cu | 0.069/0.069 |
| 1447 | ADS_DOUT | B.Cu | 0.20 | 2.6693 | (107.7941, 100.6866) | (105.9066, 98.7991) | In2.Cu | 1.026/1.026 |
| 1448 | ADS_DOUT | B.Cu | 0.20 | 1.8761 | (105.9066, 98.7991) | (104.0305, 98.7991) | In2.Cu | 0.550/0.550 |
| 1449 | Y1_OUT | F.Cu | 0.20 | 2.7180 | (130.9880, 135.1000) | (128.2700, 135.1000) | In1.Cu | 0.000/0.000 |
| 1450 | GPIO1_MARK | F.Cu | 0.20 | 1.5000 | (112.8870, 98.8000) | (112.8870, 97.3000) | In1.Cu | 0.316/0.316 |
| 1451 | GPIO1_MARK | F.Cu | 0.20 | 0.9984 | (112.7935, 122.4000) | (112.0875, 123.1060) | In1.Cu | 0.550/0.550 |
| 1452 | GPIO1_MARK | F.Cu | 0.20 | 0.8422 | (112.8428, 111.9478) | (113.4383, 112.5433) | In1.Cu | 0.550/0.550 |
| 1453 | GPIO1_MARK | F.Cu | 0.20 | 0.1500 | (114.4125, 95.6000) | (114.4125, 95.7500) | In1.Cu | 0.000/0.000 |
| 1454 | GPIO1_MARK | F.Cu | 0.20 | 2.0078 | (114.4125, 95.7500) | (112.9928, 97.1697) | In1.Cu | 0.000/0.000 |
| 1455 | GPIO1_MARK | F.Cu | 0.15 | 0.7778 | (106.4370, 99.2500) | (106.9870, 98.7000) | In1.Cu | 0.550/0.550 |
| 1456 | GPIO1_MARK | F.Cu | 0.20 | 0.1500 | (112.9928, 97.1697) | (112.8428, 97.1697) | In1.Cu | 0.000/0.000 |
| 1457 | GPIO1_MARK | F.Cu | 0.20 | 0.1376 | (112.8870, 97.3000) | (112.8428, 97.1697) | In1.Cu | 0.000/0.000 |
| 1458 | GPIO1_MARK | F.Cu | 0.20 | 0.2828 | (112.6870, 99.0000) | (112.8870, 98.8000) | In1.Cu | 0.283/0.283 |
| 1459 | GPIO1_MARK | F.Cu | 0.20 | 14.7781 | (112.8428, 97.1697) | (112.8428, 111.9478) | In1.Cu | 1.056/1.056 |
| 1460 | GPIO1_MARK | F.Cu | 0.15 | 0.7745 | (105.6625, 99.2500) | (106.4370, 99.2500) | In1.Cu | 0.000/0.000 |
| 1461 | GPIO1_MARK | F.Cu | 0.20 | 0.4940 | (112.0875, 123.1060) | (112.0875, 123.6000) | In1.Cu | 0.000/0.000 |
| 1466 | GPIO1_MARK | B.Cu | 0.20 | 0.4243 | (106.9870, 98.7000) | (107.2870, 99.0000) | In2.Cu | 0.424/0.424 |
| 1467 | GPIO1_MARK | B.Cu | 0.20 | 5.4000 | (107.2870, 99.0000) | (112.6870, 99.0000) | In2.Cu | 3.526/2.813 |
| 1468 | GPIO1_MARK | In2.Cu | 0.20 | 9.2119 | (113.4383, 112.5433) | (113.4383, 121.7552) | In1.Cu | 0.550/0.550 |
| 1469 | GPIO1_MARK | In2.Cu | 0.20 | 0.9119 | (113.4383, 121.7552) | (112.7935, 122.4000) | In1.Cu | 0.550/0.550 |
| 1470 | VCAP3 | F.Cu | 0.15 | 2.2375 | (100.7500, 94.3375) | (100.7500, 92.1000) | In1.Cu | 0.000/0.000 |
| 1471 | VCAP3 | F.Cu | 0.15 | 2.2000 | (100.9500, 91.0000) | (100.9500, 88.8000) | In1.Cu | 0.000/0.000 |
| 1472 | VCAP3 | F.Cu | 0.15 | 0.9000 | (100.9500, 91.9000) | (100.9500, 91.0000) | In1.Cu | 0.000/0.000 |
| 1473 | VCAP3 | F.Cu | 0.15 | 0.2828 | (100.7500, 92.1000) | (100.9500, 91.9000) | In1.Cu | 0.000/0.000 |
| 1474 | VBAT_SENSE | F.Cu | 0.25 | 0.9737 | (111.7240, 132.5120) | (112.4120, 133.2010) | In1.Cu | 0.000/0.000 |
| 1475 | VBAT_SENSE | F.Cu | 0.25 | 0.4120 | (111.7240, 132.5120) | (111.3120, 132.5120) | In1.Cu | 0.000/0.000 |
| 1476 | VBAT_SENSE | F.Cu | 0.25 | 0.1500 | (113.4000, 130.6880) | (113.2500, 130.6880) | In1.Cu | 0.000/0.000 |
| 1477 | VBAT_SENSE | F.Cu | 0.25 | 0.4120 | (111.3120, 132.5120) | (110.9000, 132.5120) | In1.Cu | 0.000/0.000 |
| 1478 | VBAT_SENSE | F.Cu | 0.25 | 2.1581 | (113.2500, 130.6880) | (111.7240, 132.2140) | In1.Cu | 0.000/0.000 |
| 1479 | VBAT_SENSE | F.Cu | 0.25 | 0.1500 | (111.7240, 132.2140) | (111.7240, 132.3640) | In1.Cu | 0.000/0.000 |
| 1480 | VBAT_SENSE | F.Cu | 0.25 | 0.1480 | (111.7240, 132.3640) | (111.7240, 132.5120) | In1.Cu | 0.000/0.000 |
| 1481 | VBAT_SENSE | F.Cu | 0.25 | 0.7771 | (112.4120, 135.2510) | (112.9620, 135.8000) | In1.Cu | 0.000/0.000 |
| 1482 | VBAT_SENSE | F.Cu | 0.25 | 2.0500 | (112.4120, 133.2010) | (112.4120, 135.2510) | In1.Cu | 0.000/0.000 |
| 1483 | VBAT_SENSE | F.Cu | 0.25 | 0.4755 | (112.9620, 135.8000) | (113.4375, 135.8000) | In1.Cu | 0.000/0.000 |
| 1484 | BIASINV_OPT | F.Cu | 0.20 | 1.1175 | (95.7134, 83.7902) | (94.9232, 83.0000) | In1.Cu | 0.550/0.550 |
| 1485 | BIASINV_OPT | F.Cu | 0.20 | 1.0107 | (94.9232, 83.0000) | (93.9125, 83.0000) | In1.Cu | 0.000/0.000 |
| 1487 | BIASINV_OPT | In2.Cu | 0.20 | 2.9891 | (92.7000, 107.1799) | (94.8136, 105.0663) | In1.Cu | 0.000/0.000 |
| 1488 | BIASINV_OPT | In2.Cu | 0.20 | 13.9479 | (94.8136, 105.0663) | (94.8136, 91.1184) | In1.Cu | 0.000/0.000 |
| 1489 | BIASINV_OPT | In2.Cu | 0.20 | 14.8201 | (92.7000, 122.0000) | (92.7000, 107.1799) | In1.Cu | 1.100/1.100 |
| 1490 | BIASINV_OPT | In2.Cu | 0.20 | 5.3272 | (94.2630, 90.5678) | (94.2630, 85.2406) | In1.Cu | 0.000/0.000 |
| 1491 | BIASINV_OPT | In2.Cu | 0.20 | 2.0512 | (94.2630, 85.2406) | (95.7134, 83.7902) | In1.Cu | 0.550/0.550 |
| 1492 | BIASINV_OPT | In2.Cu | 0.20 | 0.7787 | (94.8136, 91.1184) | (94.2630, 90.5678) | In1.Cu | 0.000/0.000 |
| 1493 | VREFP | F.Cu | 0.20 | 2.7740 | (101.7780, 115.2450) | (101.7780, 112.4710) | In1.Cu | 0.000/0.000 |
| 1494 | VREFP | F.Cu | 0.15 | 0.7778 | (100.0250, 108.4000) | (99.4750, 107.8500) | In1.Cu | 0.000/0.000 |
| 1495 | VREFP | F.Cu | 0.20 | 1.4080 | (101.4540, 112.1470) | (100.0460, 112.1470) | In1.Cu | 0.000/0.000 |
| 1496 | VREFP | F.Cu | 0.15 | 1.5750 | (100.0250, 106.8250) | (100.0250, 108.4000) | In1.Cu | 0.000/0.000 |
| 1497 | VREFP | F.Cu | 0.15 | 6.0250 | (99.3000, 108.4000) | (99.3000, 114.4250) | In1.Cu | 0.000/0.000 |
| 1498 | VREFP | F.Cu | 0.20 | 2.6200 | (102.5620, 118.6500) | (102.5620, 116.0300) | In1.Cu | 0.000/0.000 |
| 1499 | VREFP | F.Cu | 0.15 | 2.1567 | (97.5250, 115.9500) | (99.0500, 114.4250) | In1.Cu | 0.000/0.000 |
| 1500 | VREFP | F.Cu | 0.15 | 0.2500 | (99.0500, 114.4250) | (99.3000, 114.4250) | In1.Cu | 0.000/0.000 |
| 1501 | VREFP | F.Cu | 0.15 | 1.3250 | (99.4750, 107.8500) | (98.1500, 107.8500) | In1.Cu | 0.000/0.000 |
| 1502 | VREFP | F.Cu | 0.20 | 0.4582 | (101.7780, 112.4710) | (101.4540, 112.1470) | In1.Cu | 0.000/0.000 |
| 1503 | VREFP | F.Cu | 0.15 | 0.2500 | (97.5250, 116.2000) | (97.5250, 115.9500) | In1.Cu | 0.000/0.000 |
| 1504 | VREFP | F.Cu | 0.15 | 0.8875 | (99.7500, 105.6625) | (99.7500, 106.5500) | In1.Cu | 0.000/0.000 |
| 1505 | VREFP | F.Cu | 0.15 | 0.3889 | (99.7500, 106.5500) | (100.0250, 106.8250) | In1.Cu | 0.000/0.000 |
| 1506 | VREFP | F.Cu | 0.20 | 1.1095 | (102.5620, 116.0300) | (101.7780, 115.2450) | In1.Cu | 0.000/0.000 |
| 1507 | VREFP | F.Cu | 0.15 | 0.7250 | (100.0250, 108.4000) | (99.3000, 108.4000) | In1.Cu | 0.000/0.000 |
| 1508 | VREFP | F.Cu | 0.20 | 1.0557 | (100.0460, 112.1470) | (99.3000, 112.8940) | In1.Cu | 0.000/0.000 |
| 1509 | BIASINV | F.Cu | 0.20 | 0.9001 | (93.2760, 89.6370) | (93.9120, 89.0000) | In1.Cu | 0.000/0.000 |
| 1510 | BIASINV | F.Cu | 0.20 | 1.1375 | (93.9500, 84.8625) | (93.9500, 86.0000) | In1.Cu | 0.000/0.000 |
| 1511 | BIASINV | F.Cu | 0.20 | 2.5450 | (93.2760, 92.1820) | (93.2760, 89.6370) | In1.Cu | 0.000/0.000 |
| 1512 | BIASINV | F.Cu | 0.20 | 2.4218 | (92.0875, 83.1500) | (93.8000, 84.8625) | In1.Cu | 0.000/0.000 |
| 1513 | BIASINV | F.Cu | 0.20 | 3.1110 | (97.4410, 93.2370) | (94.3300, 93.2370) | In1.Cu | 0.000/0.000 |
| 1514 | BIASINV | F.Cu | 0.20 | 0.1500 | (92.0875, 83.0000) | (92.0875, 83.1500) | In1.Cu | 0.000/0.000 |
| 1515 | BIASINV | F.Cu | 0.20 | 0.4363 | (97.7500, 93.5450) | (97.4410, 93.2370) | In1.Cu | 0.000/0.000 |
| 1516 | BIASINV | F.Cu | 0.20 | 0.7930 | (97.7500, 94.3380) | (97.7500, 93.5450) | In1.Cu | 0.000/0.000 |
| 1517 | BIASINV | F.Cu | 0.20 | 1.4913 | (94.3300, 93.2370) | (93.2760, 92.1820) | In1.Cu | 0.000/0.000 |
| 1518 | BIASINV | F.Cu | 0.20 | 0.1500 | (93.8000, 84.8625) | (93.9500, 84.8625) | In1.Cu | 0.000/0.000 |
| 1519 | BIASINV | F.Cu | 0.20 | 0.0530 | (93.9125, 89.0000) | (93.9500, 88.9625) | In1.Cu | 0.000/0.000 |
| 1520 | BIASINV | F.Cu | 0.20 | 2.9625 | (93.9500, 88.9625) | (93.9500, 86.0000) | In1.Cu | 0.000/0.000 |
| 1521 | GPIO3_SLOT | F.Cu | 0.20 | 3.7874 | (110.6108, 114.9233) | (110.6108, 111.1359) | In1.Cu | 0.550/0.550 |
| 1522 | GPIO3_SLOT | F.Cu | 0.20 | 3.2160 | (114.0928, 110.6037) | (114.0928, 113.8197) | In1.Cu | 1.047/1.047 |
| 1523 | GPIO3_SLOT | F.Cu | 0.20 | 2.0884 | (112.0875, 116.4000) | (110.6108, 114.9233) | In1.Cu | 0.000/0.000 |
| 1524 | GPIO3_SLOT | F.Cu | 0.20 | 1.2781 | (108.9220, 100.3146) | (110.2000, 100.3000) | In1.Cu | 0.551/0.551 |
| 1525 | GPIO3_SLOT | F.Cu | 0.20 | 0.2828 | (108.2766, 97.9528) | (108.0766, 97.7528) | In1.Cu | 0.000/0.000 |
| 1526 | GPIO3_SLOT | F.Cu | 0.20 | 2.0179 | (108.9220, 100.3146) | (108.9220, 98.2967) | In1.Cu | 0.000/0.000 |
| 1527 | GPIO3_SLOT | F.Cu | 0.20 | 0.3015 | (108.5781, 97.9528) | (108.2766, 97.9528) | In1.Cu | 0.000/0.000 |
| 1528 | GPIO3_SLOT | F.Cu | 0.20 | 0.2550 | (114.0928, 113.8197) | (113.9125, 114.0000) | In1.Cu | 0.000/0.000 |
| 1529 | GPIO3_SLOT | F.Cu | 0.20 | 2.4113 | (108.0766, 97.7528) | (105.6653, 97.7528) | In1.Cu | 0.000/0.000 |
| 1530 | GPIO3_SLOT | F.Cu | 0.20 | 0.4863 | (108.9220, 98.2967) | (108.5781, 97.9528) | In1.Cu | 0.000/0.000 |
| 1531 | GPIO3_SLOT | F.Cu | 0.20 | 0.4096 | (113.8032, 110.3141) | (114.0928, 110.6037) | In1.Cu | 0.410/0.410 |
| 1538 | GPIO3_SLOT | B.Cu | 0.20 | 1.1622 | (112.9814, 111.1359) | (113.8032, 110.3141) | In2.Cu | 1.162/1.162 |
| 1539 | GPIO3_SLOT | B.Cu | 0.20 | 1.0830 | (114.1000, 111.1000) | (113.0170, 111.1000) | In2.Cu | 1.083/1.083 |
| 1540 | GPIO3_SLOT | B.Cu | 0.20 | 0.8485 | (114.9000, 104.8000) | (115.5000, 105.4000) | In2.Cu | 0.550/0.550 |
| 1541 | GPIO3_SLOT | B.Cu | 0.20 | 4.4000 | (115.5000, 105.4000) | (115.5000, 109.8000) | In2.Cu | 1.463/1.463 |
| 1542 | GPIO3_SLOT | B.Cu | 0.20 | 2.3706 | (110.6108, 111.1359) | (112.9814, 111.1359) | In2.Cu | 2.371/2.371 |
| 1543 | GPIO3_SLOT | In2.Cu | 0.20 | 4.1012 | (110.2000, 100.8000) | (113.1000, 103.7000) | In1.Cu | 0.071/0.071 |
| 1544 | GPIO3_SLOT | In2.Cu | 0.20 | 0.1000 | (115.5000, 109.8000) | (115.4000, 109.8000) | In1.Cu | 0.100/0.100 |
| 1545 | GPIO3_SLOT | In2.Cu | 0.20 | 0.5000 | (110.2000, 100.3000) | (110.2000, 100.8000) | In1.Cu | 0.500/0.500 |
| 1546 | GPIO3_SLOT | In2.Cu | 0.20 | 1.8385 | (115.4000, 109.8000) | (114.1000, 111.1000) | In1.Cu | 1.030/0.550 |
| 1547 | GPIO3_SLOT | In2.Cu | 0.20 | 0.7000 | (113.1000, 103.7000) | (113.8000, 103.7000) | In1.Cu | 0.000/0.000 |
| 1548 | GPIO3_SLOT | In2.Cu | 0.20 | 1.5556 | (113.8000, 103.7000) | (114.9000, 104.8000) | In1.Cu | 0.550/0.550 |
| 1549 | INPUT_RMID_2 | F.Cu | 0.20 | 2.1750 | (71.9125, 115.0000) | (74.0875, 115.0000) | In1.Cu | 0.000/0.000 |
| 1550 | VCAP1 | F.Cu | 0.15 | 1.9233 | (101.7500, 109.8000) | (103.1100, 111.1600) | In1.Cu | 0.000/0.000 |
| 1551 | VCAP1 | F.Cu | 0.15 | 4.1375 | (101.7500, 105.6625) | (101.7500, 109.8000) | In1.Cu | 0.000/0.000 |
| 1552 | VCAP1 | F.Cu | 0.15 | 0.8900 | (103.1100, 111.1600) | (104.0000, 111.1600) | In1.Cu | 0.000/0.000 |
| 1553 | BUF_ADS_CS2_N | F.Cu | 0.20 | 0.2121 | (119.2120, 128.3000) | (119.0620, 128.4500) | In1.Cu | 0.000/0.000 |
| 1554 | BUF_ADS_CS2_N | F.Cu | 0.20 | 1.9255 | (121.1375, 128.3000) | (119.2120, 128.3000) | In1.Cu | 0.000/0.000 |
| 1555 | BUF_ADS_CS2_N | F.Cu | 0.20 | 0.2121 | (119.0620, 128.4500) | (118.9120, 128.6000) | In1.Cu | 0.000/0.000 |
| 1556 | EEG3 | F.Cu | 0.20 | 1.5439 | (84.4375, 102.3905) | (83.3458, 101.2988) | In1.Cu | 0.000/0.000 |
| 1557 | EEG3 | F.Cu | 0.20 | 5.2343 | (79.6137, 101.2988) | (75.9125, 105.0000) | In1.Cu | 0.000/0.000 |
| 1558 | EEG3 | F.Cu | 0.20 | 0.1368 | (88.0227, 104.8660) | (88.0500, 105.0000) | In1.Cu | 0.000/0.000 |
| 1559 | EEG3 | F.Cu | 0.15 | 0.9308 | (94.3375, 101.7500) | (93.4067, 101.7500) | In1.Cu | 0.000/0.000 |
| 1560 | EEG3 | F.Cu | 0.20 | 2.6095 | (84.4375, 105.0000) | (84.4375, 102.3905) | In1.Cu | 0.000/0.000 |
| 1561 | EEG3 | F.Cu | 0.20 | 0.8000 | (88.0227, 104.0660) | (88.0227, 104.8660) | In1.Cu | 0.316/0.316 |
| 1562 | EEG3 | F.Cu | 0.15 | 0.6845 | (93.4067, 101.7500) | (92.9227, 101.2660) | In1.Cu | 0.550/0.550 |
| 1563 | EEG3 | F.Cu | 0.20 | 3.7321 | (83.3458, 101.2988) | (79.6137, 101.2988) | In1.Cu | 0.000/0.000 |
| 1564 | EEG3 | F.Cu | 0.20 | 3.6125 | (88.0500, 105.0000) | (84.4375, 105.0000) | In1.Cu | 0.000/0.000 |
| 1565 | EEG3 | F.Cu | 0.20 | 0.2828 | (88.2227, 103.8660) | (88.0227, 104.0660) | In1.Cu | 0.283/0.283 |
| 1568 | EEG3 | B.Cu | 0.20 | 2.4042 | (92.9227, 101.2660) | (91.2227, 102.9660) | In2.Cu | 0.550/0.550 |
| 1569 | EEG3 | B.Cu | 0.20 | 1.2728 | (89.6227, 102.9660) | (88.7227, 103.8660) | In2.Cu | 0.071/0.071 |
| 1570 | EEG3 | B.Cu | 0.20 | 0.5000 | (88.7227, 103.8660) | (88.2227, 103.8660) | In2.Cu | 0.500/0.500 |
| 1571 | EEG3 | B.Cu | 0.20 | 1.6000 | (91.2227, 102.9660) | (89.6227, 102.9660) | In2.Cu | 0.000/0.000 |
| 1572 | VBAT_RAW | F.Cu | 0.25 | 2.3620 | (130.0000, 73.0000) | (127.6380, 73.0000) | In1.Cu | 1.101/1.101 |
| 1573 | VBAT_RAW | F.Cu | 0.25 | 3.5355 | (127.6380, 73.0000) | (125.1380, 70.5000) | In1.Cu | 0.000/0.000 |
| 1574 | VBAT_RAW | F.Cu | 0.25 | 3.5355 | (125.1380, 70.5000) | (122.6380, 68.0000) | In1.Cu | 0.000/0.000 |
| 1575 | VBAT_FUSED | F.Cu | 0.25 | 4.3620 | (118.3620, 68.0000) | (114.0000, 68.0000) | In1.Cu | 0.000/0.000 |
| 1576 | GPIO2_PG | F.Cu | 0.20 | 0.4375 | (101.6000, 129.6500) | (101.6000, 130.0875) | In1.Cu | 0.000/0.000 |
| 1577 | GPIO2_PG | F.Cu | 0.15 | 1.1125 | (105.6625, 98.2500) | (104.5500, 98.2500) | In1.Cu | 0.000/0.000 |
| 1578 | GPIO2_PG | F.Cu | 0.20 | 0.7071 | (102.1000, 129.1500) | (101.6000, 129.6500) | In1.Cu | 0.550/0.550 |
| 1579 | GPIO2_PG | F.Cu | 0.15 | 0.7071 | (104.5500, 98.2500) | (104.0500, 97.7500) | In1.Cu | 0.000/0.000 |
| 1580 | GPIO2_PG | F.Cu | 0.15 | 1.4500 | (104.0500, 97.7500) | (102.6000, 97.7500) | In1.Cu | 0.550/0.550 |
| 1583 | GPIO2_PG | B.Cu | 0.20 | 2.6870 | (102.6000, 97.7500) | (100.7000, 99.6500) | In2.Cu | 0.550/0.550 |
| 1584 | GPIO2_PG | B.Cu | 0.20 | 3.9000 | (100.7000, 99.6500) | (100.7000, 103.5500) | In2.Cu | 0.000/0.000 |
| 1585 | GPIO2_PG | B.Cu | 0.20 | 1.9799 | (100.7000, 103.5500) | (102.1000, 104.9500) | In2.Cu | 0.000/0.000 |
| 1586 | GPIO2_PG | B.Cu | 0.20 | 24.2000 | (102.1000, 104.9500) | (102.1000, 129.1500) | In2.Cu | 0.550/0.550 |
| 1587 | CONTACT_4 | F.Cu | 0.20 | 3.0615 | (70.0875, 95.0000) | (67.0260, 95.0000) | In1.Cu | 1.974/1.974 |
| 1588 | VCAP4 | F.Cu | 0.15 | 0.2828 | (100.9500, 110.8500) | (100.7500, 111.0500) | In1.Cu | 0.000/0.000 |
| 1589 | VCAP4 | F.Cu | 0.15 | 0.8375 | (100.7500, 105.6625) | (100.7500, 106.5000) | In1.Cu | 0.000/0.000 |
| 1590 | VCAP4 | F.Cu | 0.15 | 4.1500 | (100.9500, 106.7000) | (100.9500, 110.8500) | In1.Cu | 0.000/0.000 |
| 1591 | VCAP4 | F.Cu | 0.15 | 0.2828 | (100.7500, 106.5000) | (100.9500, 106.7000) | In1.Cu | 0.000/0.000 |
| 1592 | BUF_HOST_SPI_MISO | F.Cu | 0.20 | 2.9260 | (126.8620, 95.3500) | (129.7880, 95.3500) | In1.Cu | 0.000/0.000 |
| 1593 | INPUT_RMID_4 | F.Cu | 0.20 | 2.1750 | (71.9125, 95.0000) | (74.0875, 95.0000) | In1.Cu | 0.000/0.000 |

</details>

<details>
<summary>All vias and return-via proximity</summary>

| Via | Net | Center mm | Drill/pad mm | Attached copper layers | Nearest GND via center/distance mm |
| ---: | --- | --- | --- | --- | --- |
| 109 | GND | (111.8500, 89.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (111.8500, 86.0000) / 3.000 |
| 110 | GND | (133.0750, 116.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (130.3750, 112.0500) / 4.785 |
| 111 | GND | (98.0500, 62.4500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (104.9750, 60.5500) / 7.181 |
| 112 | GND | (91.0000, 93.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (94.1500, 92.2000) / 3.250 |
| 113 | GND | (115.2500, 83.1125) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (112.3500, 79.9500) / 4.291 |
| 114 | GND | (129.6700, 137.7000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (133.9750, 137.5000) / 4.310 |
| 115 | GND | (112.3500, 79.9500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (112.7250, 77.0500) / 2.924 |
| 116 | GND | (116.6500, 139.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (114.2500, 139.0875) / 2.400 |
| 117 | GND | (125.4750, 109.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (130.3750, 112.0500) / 5.745 |
| 118 | GND | (125.4750, 127.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (125.4750, 125.0500) / 1.950 |
| 119 | GND | (102.2500, 139.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (99.8500, 139.0875) / 2.400 |
| 120 | GND | (108.0500, 106.7000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (103.8750, 108.4000) / 4.508 |
| 121 | GND | (115.0750, 121.2000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (115.0750, 123.6000) / 2.400 |
| 122 | GND | (95.4090, 90.6310) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (94.1500, 92.2000) / 2.012 |
| 123 | GND | (122.5250, 126.3500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (125.4750, 127.0000) / 3.021 |
| 124 | GND | (130.3750, 112.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (133.0750, 116.0000) / 4.785 |
| 125 | GND | (97.6000, 131.8000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (95.6750, 135.0000) / 3.734 |
| 126 | GND | (109.4500, 139.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (111.8500, 139.0875) / 2.400 |
| 127 | GND | (123.7000, 115.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (125.4750, 109.0500) / 6.209 |
| 128 | GND | (91.0000, 113.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (93.8000, 112.0500) / 2.957 |
| 129 | GND | (111.8500, 86.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (111.8500, 89.0000) / 3.000 |
| 130 | GND | (111.8500, 139.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (109.4500, 139.0875) / 2.400 |
| 131 | GND | (104.9750, 60.5500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (98.0500, 62.4500) / 7.181 |
| 132 | GND | (115.2500, 77.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (112.7250, 77.0500) / 2.525 |
| 133 | GND | (123.7000, 131.4000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (121.6250, 134.4500) / 3.689 |
| 134 | GND | (110.4500, 96.2500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (111.8500, 92.5000) / 4.003 |
| 135 | GND | (100.7500, 113.8500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (101.3750, 116.2000) / 2.432 |
| 136 | GND | (105.3500, 92.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (105.7500, 89.0875) / 2.940 |
| 137 | GND | (96.1000, 108.5000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (98.1500, 110.6500) / 2.971 |
| 138 | GND | (91.0000, 97.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (91.0000, 93.0000) / 4.000 |
| 139 | GND | (104.7250, 77.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (107.6500, 79.0000) / 3.515 |
| 140 | GND | (102.7500, 96.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (101.7500, 96.0000) / 1.000 |
| 141 | GND | (89.4750, 102.3500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (89.9500, 103.6250) / 1.361 |
| 142 | GND | (112.7250, 77.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (115.2500, 77.0875) / 2.525 |
| 143 | GND | (91.0000, 109.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (91.0000, 113.0000) / 4.000 |
| 144 | GND | (91.0000, 135.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (91.0000, 137.6000) / 2.600 |
| 145 | GND | (94.8250, 112.9500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (93.8000, 112.0500) / 1.364 |
| 146 | GND | (99.2500, 104.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (98.3000, 104.0000) / 0.950 |
| 147 | GND | (107.0500, 139.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (104.6500, 139.0875) / 2.400 |
| 148 | GND | (93.8000, 112.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (94.8250, 112.9500) / 1.364 |
| 149 | GND | (107.6500, 79.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (104.7250, 77.0500) / 3.515 |
| 150 | GND | (130.3750, 128.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (125.4750, 127.0000) / 5.011 |
| 151 | GND | (99.5119, 89.9087) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (97.9236, 88.2615) / 2.288 |
| 152 | GND | (140.6000, 119.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (133.0750, 116.0000) / 8.101 |
| 153 | GND | (100.2500, 104.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (99.2500, 104.0000) / 1.000 |
| 154 | GND | (123.7000, 100.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (125.4750, 94.0500) / 6.209 |
| 155 | GND | (104.4157, 115.4178) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (101.3750, 116.2000) / 3.140 |
| 156 | GND | (109.8500, 135.8000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (109.4500, 139.0875) / 3.312 |
| 157 | GND | (125.4750, 94.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (130.3750, 97.0500) / 5.745 |
| 158 | GND | (104.0000, 103.7500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (103.5000, 104.0000) / 0.559 |
| 159 | GND | (101.3750, 116.2000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (100.7500, 113.8500) / 2.432 |
| 160 | GND | (133.9750, 137.5000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (129.6700, 137.7000) / 4.310 |
| 161 | GND | (111.8500, 92.5000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (111.8500, 89.0000) / 3.500 |
| 162 | GND | (95.6750, 135.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (97.6000, 131.8000) / 3.734 |
| 163 | GND | (115.0750, 123.6000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (115.0750, 121.2000) / 2.400 |
| 164 | GND | (125.5500, 79.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (122.6250, 77.0500) / 3.515 |
| 165 | GND | (107.1000, 127.6000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (109.5500, 130.6875) / 3.941 |
| 166 | GND | (83.1750, 62.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (98.0500, 62.4500) / 14.880 |
| 167 | GND | (81.2750, 92.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (81.2750, 96.0500) / 4.000 |
| 168 | GND | (81.2750, 104.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (81.2750, 100.0500) / 4.000 |
| 169 | GND | (81.2750, 134.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (91.0000, 135.0000) / 9.771 |
| 170 | GND | (98.2000, 95.8000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (99.5000, 96.0000) / 1.315 |
| 171 | GND | (122.6250, 77.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (125.5500, 79.0000) / 3.515 |
| 172 | GND | (103.7500, 96.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (102.7500, 96.0000) / 1.000 |
| 173 | GND | (130.6250, 79.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (130.4500, 79.9500) / 0.917 |
| 174 | GND | (114.2500, 139.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (111.8500, 139.0875) / 2.400 |
| 175 | GND | (115.0750, 116.4000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (115.0750, 121.2000) / 4.800 |
| 176 | GND | (133.1500, 79.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (130.6250, 79.0500) / 2.525 |
| 177 | GND | (98.1500, 110.6500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (96.1000, 108.5000) / 2.971 |
| 178 | GND | (125.4750, 125.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (125.4750, 127.0000) / 1.950 |
| 179 | GND | (101.7500, 96.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (102.7500, 96.0000) / 1.000 |
| 180 | GND | (109.5500, 130.6875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (107.1000, 127.6000) / 3.941 |
| 181 | GND | (130.3750, 97.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (125.4750, 94.0500) / 5.745 |
| 182 | GND | (116.2500, 135.8000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (116.6500, 139.0875) / 3.312 |
| 183 | GND | (121.6250, 134.4500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (123.7000, 131.4000) / 3.689 |
| 184 | GND | (104.0000, 99.7500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (103.7500, 96.0000) / 3.758 |
| 185 | GND | (97.9236, 88.2615) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (99.5119, 89.9087) / 2.288 |
| 186 | GND | (103.8750, 108.4000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (103.5000, 104.0000) / 4.416 |
| 187 | GND | (98.3000, 104.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (99.2500, 104.0000) / 0.950 |
| 188 | GND | (102.5500, 131.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (97.6000, 131.8000) / 5.014 |
| 189 | GND | (99.5000, 96.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (98.2000, 95.8000) / 1.315 |
| 190 | GND | (105.7500, 89.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (105.3025, 88.6404) / 0.633 |
| 191 | GND | (81.2750, 112.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (81.2750, 108.0500) / 4.000 |
| 192 | GND | (81.2750, 100.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (81.2750, 96.0500) / 4.000 |
| 193 | GND | (91.0000, 137.6000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (91.0000, 135.0000) / 2.600 |
| 194 | GND | (89.9500, 103.6250) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (89.4750, 102.3500) / 1.361 |
| 195 | GND | (103.5000, 104.0000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (104.0000, 103.7500) / 0.559 |
| 196 | GND | (105.3025, 88.6404) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (105.7500, 89.0875) / 0.633 |
| 197 | GND | (130.4500, 79.9500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (130.6250, 79.0500) / 0.917 |
| 198 | GND | (116.8750, 131.6500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (116.2500, 135.8000) / 4.197 |
| 199 | GND | (81.2750, 108.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (81.2750, 104.0500) / 4.000 |
| 200 | GND | (81.2750, 96.0500) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (81.2750, 92.0500) / 4.000 |
| 201 | GND | (99.8500, 139.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (102.2500, 139.0875) / 2.400 |
| 202 | GND | (104.6500, 139.0875) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (107.0500, 139.0875) / 2.400 |
| 203 | GND | (94.1500, 92.2000) | 0.30/0.60 | F.Cu/In1.Cu/In2.Cu | (95.4090, 90.6310) / 2.012 |
| 307 | DVDD_3V3 | (108.2380, 87.4684) | 0.30/0.60 | F.Cu/In2.Cu | (105.7500, 89.0875) / 2.968 |
| 308 | DVDD_3V3 | (105.3410, 65.8920) | 0.30/0.60 | F.Cu/In2.Cu | (104.9750, 60.5500) / 5.355 |
| 309 | DVDD_3V3 | (107.3040, 133.5880) | 0.30/0.60 | F.Cu/In2.Cu | (109.8500, 135.8000) / 3.373 |
| 353 | GPIO4_SLOT | (108.5257, 97.3511) | 0.30/0.60 | F.Cu/In2.Cu | (110.4500, 96.2500) / 2.217 |
| 354 | GPIO4_SLOT | (107.3041, 119.1554) | 0.30/0.60 | In2.Cu/B.Cu | (104.4157, 115.4178) / 4.724 |
| 355 | GPIO4_SLOT | (112.8060, 120.0000) | 0.30/0.60 | F.Cu/B.Cu | (115.0750, 121.2000) / 2.567 |
| 374 | HOST_ADS_DRDY_N | (132.1000, 108.6140) | 0.30/0.60 | F.Cu/In2.Cu | (130.3750, 112.0500) / 3.845 |
| 389 | HOST_SPI_MOSI | (128.1625, 96.0500) | 0.30/0.60 | F.Cu/B.Cu | (130.3750, 97.0500) / 2.428 |
| 407 | HOST_ADS_CS1_N | (126.3111, 98.9252) | 0.30/0.60 | F.Cu/B.Cu | (123.7000, 100.0000) / 2.824 |
| 423 | HOST_ADS_START | (125.5328, 111.6500) | 0.30/0.60 | F.Cu/B.Cu | (125.4750, 109.0500) / 2.601 |
| 430 | HOST_ADS_PWDN_N | (125.5328, 110.7543) | 0.30/0.60 | F.Cu/B.Cu | (125.4750, 109.0500) / 1.705 |
| 473 | IF_EN | (130.0953, 119.1554) | 0.30/0.60 | F.Cu/In2.Cu | (133.0750, 116.0000) / 4.340 |
| 474 | IF_EN | (122.4677, 94.0067) | 0.30/0.60 | F.Cu/In2.Cu | (125.4750, 94.0500) / 3.008 |
| 493 | HOST_ADS_CS2_N | (130.2283, 125.6116) | 0.30/0.60 | F.Cu/In2.Cu | (130.3750, 128.0500) / 2.443 |
| 502 | HOST_ADS_CS3_N | (124.5900, 128.6426) | 0.30/0.60 | F.Cu/B.Cu | (125.4750, 127.0000) / 1.866 |
| 503 | HOST_ADS_CS3_N | (130.1533, 128.9528) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (130.3750, 128.0500) / 0.930 |
| 522 | ADS_CS3_N | (107.7716, 126.9775) | 0.30/0.60 | In2.Cu/B.Cu | (107.1000, 127.6000) / 0.916 |
| 523 | ADS_CS3_N | (115.6188, 127.9967) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (116.8750, 131.6500) / 3.863 |
| 524 | ADS_CS3_N | (108.0332, 108.0888) | 0.30/0.60 | F.Cu/In2.Cu | (108.0500, 106.7000) / 1.389 |
| 552 | ADS_CS_LOCAL_N | (101.3955, 96.8491) | 0.30/0.60 | F.Cu/B.Cu | (101.7500, 96.0000) / 0.920 |
| 553 | ADS_CS_LOCAL_N | (101.3955, 100.8491) | 0.30/0.60 | F.Cu/B.Cu | (104.0000, 99.7500) / 2.827 |
| 554 | ADS_CS_LOCAL_N | (110.9531, 100.6491) | 0.30/0.60 | F.Cu/In2.Cu | (110.4500, 96.2500) / 4.428 |
| 555 | ADS_CS_LOCAL_N | (115.6955, 96.9491) | 0.30/0.60 | In2.Cu/B.Cu | (110.4500, 96.2500) / 5.292 |
| 556 | ADS_CS_LOCAL_N | (101.3955, 101.4518) | 0.30/0.60 | F.Cu/B.Cu | (100.2500, 104.0000) / 2.794 |
| 596 | REF_BUF | (95.1400, 137.1000) | 0.30/0.60 | F.Cu/B.Cu | (95.6750, 135.0000) / 2.167 |
| 597 | REF_BUF | (84.2382, 111.2200) | 0.30/0.60 | F.Cu/In2.Cu | (81.2750, 112.0500) / 3.077 |
| 616 | BIASOUT | (95.4193, 94.1477) | 0.30/0.60 | F.Cu/B.Cu | (94.1500, 92.2000) / 2.325 |
| 617 | BIASOUT | (91.2341, 92.1596) | 0.30/0.60 | F.Cu/B.Cu | (91.0000, 93.0000) / 0.872 |
| 638 | EEG2 | (89.6342, 106.6510) | 0.30/0.60 | F.Cu/In2.Cu | (91.0000, 109.0000) / 2.717 |
| 639 | EEG2 | (93.0600, 102.4500) | 0.30/0.60 | F.Cu/In2.Cu | (89.9500, 103.6250) / 3.325 |
| 649 | REF_BUF_DRV | (94.9063, 133.2470) | 0.30/0.60 | F.Cu/In2.Cu | (95.6750, 135.0000) / 1.914 |
| 650 | REF_BUF_DRV | (96.7473, 134.8580) | 0.30/0.60 | F.Cu/In2.Cu | (95.6750, 135.0000) / 1.082 |
| 663 | ADS_DRDY_N | (117.0875, 117.5000) | 0.30/0.60 | F.Cu/B.Cu | (115.0750, 116.4000) / 2.294 |
| 664 | ADS_DRDY_N | (104.5625, 96.7500) | 0.30/0.60 | F.Cu/B.Cu | (103.7500, 96.0000) / 1.106 |
| 665 | ADS_DRDY_N | (137.5000, 125.6000) | 0.30/0.60 | F.Cu/B.Cu | (140.6000, 119.0000) / 7.292 |
| 666 | ADS_DRDY_N | (122.2625, 110.4500) | 0.30/0.60 | F.Cu/B.Cu | (125.4750, 109.0500) / 3.504 |
| 667 | ADS_DRDY_N | (122.3875, 111.4000) | 0.30/0.60 | F.Cu/B.Cu | (123.7000, 115.0000) / 3.832 |
| 686 | MARK_PU | (93.7878, 61.1112) | 0.30/0.60 | F.Cu/In2.Cu | (98.0500, 62.4500) / 4.468 |
| 687 | MARK_PU | (92.5851, 54.3192) | 0.30/0.60 | F.Cu/In2.Cu | (98.0500, 62.4500) / 9.797 |
| 696 | MARK_IN | (92.8591, 63.2782) | 0.30/0.60 | F.Cu/B.Cu | (98.0500, 62.4500) / 5.257 |
| 697 | MARK_IN | (87.6394, 62.2263) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (83.1750, 62.0500) / 4.468 |
| 729 | CLKSEL | (102.4929, 93.0199) | 0.30/0.60 | F.Cu/B.Cu | (102.7500, 96.0000) / 2.991 |
| 730 | CLKSEL | (105.9669, 86.5552) | 0.30/0.60 | F.Cu/B.Cu | (105.3025, 88.6404) / 2.188 |
| 731 | CLKSEL | (105.5581, 93.3544) | 0.30/0.60 | F.Cu/B.Cu | (105.3500, 92.0000) / 1.370 |
| 750 | ADS_PWDN_N | (113.4537, 104.3436) | 0.30/0.60 | F.Cu/B.Cu | (108.0500, 106.7000) / 5.895 |
| 751 | ADS_PWDN_N | (103.9066, 102.2491) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (104.0000, 103.7500) / 1.504 |
| 752 | ADS_PWDN_N | (102.5433, 140.1000) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (102.2500, 139.0875) / 1.054 |
| 778 | MARK | (116.2875, 136.9000) | 0.30/0.60 | F.Cu/B.Cu | (116.2500, 135.8000) / 1.101 |
| 779 | MARK | (114.1875, 105.6000) | 0.30/0.60 | F.Cu/B.Cu | (108.0500, 106.7000) / 6.235 |
| 780 | MARK | (119.2875, 140.9000) | 0.30/0.60 | F.Cu/B.Cu | (116.6500, 139.0875) / 3.200 |
| 781 | MARK | (114.1875, 96.9000) | 0.30/0.60 | F.Cu/B.Cu | (110.4500, 96.2500) / 3.794 |
| 782 | MARK | (115.7875, 117.6000) | 0.30/0.60 | F.Cu/B.Cu | (115.0750, 116.4000) / 1.396 |
| 783 | MARK | (115.7875, 126.9000) | 0.30/0.60 | F.Cu/B.Cu | (115.0750, 123.6000) / 3.376 |
| 784 | MARK | (112.5875, 94.4500) | 0.30/0.60 | F.Cu/B.Cu | (111.8500, 92.5000) / 2.085 |
| 785 | MARK | (113.1353, 83.7335) | 0.30/0.60 | F.Cu/B.Cu | (115.2500, 83.1125) / 2.204 |
| 786 | MARK | (104.2992, 83.7291) | 0.30/0.60 | F.Cu/B.Cu | (105.3025, 88.6404) / 5.013 |
| 924 | AVDD_5V | (139.6860, 127.9970) | 0.30/0.60 | F.Cu/B.Cu | (140.6000, 119.0000) / 9.043 |
| 925 | AVDD_5V | (94.9000, 107.4500) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (96.1000, 108.5000) / 1.595 |
| 926 | AVDD_5V | (115.4000, 78.9125) | 0.30/0.60 | F.Cu/B.Cu | (115.2500, 77.0875) / 1.831 |
| 927 | AVDD_5V | (94.9000, 108.2500) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (96.1000, 108.5000) / 1.226 |
| 928 | AVDD_5V | (115.4000, 81.2875) | 0.30/0.60 | F.Cu/B.Cu | (115.2500, 83.1125) / 1.831 |
| 929 | AVDD_5V | (139.1203, 128.5627) | 0.30/0.60 | F.Cu/B.Cu | (130.3750, 128.0500) / 8.760 |
| 930 | AVDD_5V | (104.4380, 125.8500) | 0.30/0.60 | F.Cu/B.Cu | (107.1000, 127.6000) / 3.186 |
| 931 | AVDD_5V | (85.5023, 107.5328) | 0.30/0.60 | F.Cu/B.Cu | (81.2750, 108.0500) / 4.259 |
| 932 | AVDD_5V | (86.3023, 107.5328) | 0.30/0.60 | F.Cu/B.Cu | (91.0000, 109.0000) / 4.921 |
| 933 | AVDD_5V | (104.4380, 125.0500) | 0.30/0.60 | F.Cu/B.Cu | (107.1000, 127.6000) / 3.686 |
| 976 | PG_LOCAL | (102.8620, 130.0500) | 0.30/0.60 | F.Cu/B.Cu | (102.5500, 131.0000) / 1.000 |
| 977 | PG_LOCAL | (102.6620, 131.9500) | 0.30/0.60 | F.Cu/B.Cu | (102.5500, 131.0000) / 0.957 |
| 978 | PG_LOCAL | (133.9000, 135.5125) | 0.30/0.60 | F.Cu/B.Cu | (133.9750, 137.5000) / 1.989 |
| 979 | PG_LOCAL | (108.8000, 133.0125) | 0.30/0.60 | F.Cu/B.Cu | (109.5500, 130.6875) / 2.443 |
| 980 | PG_LOCAL | (116.3000, 134.9125) | 0.30/0.60 | F.Cu/B.Cu | (116.2500, 135.8000) / 0.889 |
| 981 | PG_LOCAL | (112.3000, 136.3125) | 0.30/0.60 | F.Cu/B.Cu | (109.8500, 135.8000) / 2.503 |
| 999 | Y1_OE | (124.6300, 136.9000) | 0.30/0.60 | F.Cu/In2.Cu | (121.6250, 134.4500) / 3.877 |
| 1000 | Y1_OE | (116.8000, 134.2500) | 0.30/0.60 | F.Cu/B.Cu | (116.2500, 135.8000) / 1.645 |
| 1001 | Y1_OE | (124.4300, 134.8000) | 0.30/0.60 | F.Cu/In2.Cu | (121.6250, 134.4500) / 2.827 |
| 1002 | Y1_OE | (124.3000, 132.0000) | 0.30/0.60 | F.Cu/B.Cu | (123.7000, 131.4000) / 0.849 |
| 1034 | SPI_SCLK | (111.2900, 99.7000) | 0.30/0.60 | F.Cu/B.Cu | (110.4500, 96.2500) / 3.551 |
| 1035 | SPI_SCLK | (111.2900, 97.0000) | 0.30/0.60 | F.Cu/In2.Cu | (110.4500, 96.2500) / 1.126 |
| 1036 | SPI_SCLK | (103.1000, 136.2125) | 0.30/0.60 | F.Cu/B.Cu | (102.2500, 139.0875) / 2.998 |
| 1037 | SPI_SCLK | (115.6900, 99.9000) | 0.30/0.60 | F.Cu/B.Cu | (110.4500, 96.2500) / 6.386 |
| 1038 | SPI_SCLK | (108.4900, 103.3000) | 0.30/0.60 | F.Cu/In2.Cu | (108.0500, 106.7000) / 3.428 |
| 1039 | SPI_SCLK | (108.1000, 136.4000) | 0.30/0.60 | F.Cu/In2.Cu | (109.8500, 135.8000) / 1.850 |
| 1040 | SPI_SCLK | (103.8000, 97.1125) | 0.30/0.60 | In2.Cu/B.Cu | (103.7500, 96.0000) / 1.114 |
| 1041 | SPI_SCLK | (115.4000, 142.0125) | 0.30/0.60 | F.Cu/B.Cu | (114.2500, 139.0875) / 3.143 |
| 1042 | SPI_SCLK | (109.5000, 140.9125) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (109.4500, 139.0875) / 1.826 |
| 1104 | VBAT | (113.4630, 133.6500) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (116.2500, 135.8000) / 3.520 |
| 1105 | VBAT | (121.8060, 87.5057) | 0.30/0.60 | F.Cu/In2.Cu | (125.4750, 94.0500) / 7.503 |
| 1137 | STACK_PG | (109.3625, 139.9500) | 0.30/0.60 | In2.Cu/B.Cu | (109.4500, 139.0875) / 0.867 |
| 1138 | STACK_PG | (108.7625, 137.3500) | 0.30/0.60 | F.Cu/In2.Cu | (109.4500, 139.0875) / 1.869 |
| 1139 | STACK_PG | (119.9200, 142.1400) | 0.30/0.60 | F.Cu/B.Cu | (116.6500, 139.0875) / 4.473 |
| 1140 | STACK_PG | (119.9200, 139.6400) | 0.30/0.60 | F.Cu/B.Cu | (116.6500, 139.0875) / 3.316 |
| 1141 | STACK_PG | (119.7625, 138.3500) | 0.30/0.60 | F.Cu/B.Cu | (116.6500, 139.0875) / 3.199 |
| 1171 | ADS_START | (107.9000, 102.2500) | 0.30/0.60 | F.Cu/B.Cu | (104.0000, 103.7500) / 4.179 |
| 1172 | ADS_START | (114.0875, 109.5000) | 0.30/0.60 | F.Cu/B.Cu | (108.0500, 106.7000) / 6.655 |
| 1173 | ADS_START | (113.5000, 100.7500) | 0.30/0.60 | In2.Cu/B.Cu | (110.4500, 96.2500) / 5.436 |
| 1174 | ADS_START | (113.5000, 109.4500) | 0.30/0.60 | F.Cu/B.Cu | (108.0500, 106.7000) / 6.105 |
| 1175 | ADS_START | (107.9875, 138.0000) | 0.30/0.60 | In2.Cu/B.Cu | (107.0500, 139.0875) / 1.436 |
| 1176 | ADS_START | (107.1875, 142.0000) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (107.0500, 139.0875) / 2.916 |
| 1177 | ADS_START | (108.3110, 142.0380) | 0.30/0.60 | F.Cu/B.Cu | (109.4500, 139.0875) / 3.163 |
| 1178 | ADS_START | (116.2000, 103.4500) | 0.30/0.60 | In2.Cu/B.Cu | (123.7000, 100.0000) / 8.255 |
| 1179 | ADS_START | (115.6000, 110.6500) | 0.30/0.60 | F.Cu/B.Cu | (115.0750, 116.4000) / 5.774 |
| 1217 | ADS_RESET_N | (108.8000, 112.9500) | 0.30/0.60 | F.Cu/B.Cu | (104.4157, 115.4178) / 5.031 |
| 1218 | ADS_RESET_N | (115.4203, 112.4421) | 0.30/0.60 | F.Cu/In2.Cu | (115.0750, 116.4000) / 3.973 |
| 1219 | ADS_RESET_N | (111.4000, 111.8500) | 0.30/0.60 | In2.Cu/B.Cu | (115.0750, 116.4000) / 5.849 |
| 1243 | ADS_CS1_N | (110.1450, 103.4780) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (108.0500, 106.7000) / 3.843 |
| 1244 | ADS_CS1_N | (116.1355, 101.4728) | 0.30/0.60 | F.Cu/B.Cu | (123.7000, 100.0000) / 7.707 |
| 1271 | ADS_CS2_N | (106.4875, 110.6000) | 0.30/0.60 | F.Cu/B.Cu | (103.8750, 108.4000) / 3.415 |
| 1272 | ADS_CS2_N | (106.4875, 119.8000) | 0.30/0.60 | F.Cu/B.Cu | (104.4157, 115.4178) / 4.847 |
| 1273 | ADS_CS2_N | (108.6875, 105.6000) | 0.30/0.60 | F.Cu/B.Cu | (108.0500, 106.7000) / 1.271 |
| 1274 | ADS_CS2_N | (115.0912, 130.3096) | 0.30/0.60 | F.Cu/In2.Cu | (116.8750, 131.6500) / 2.231 |
| 1275 | ADS_CS2_N | (110.3875, 123.7000) | 0.30/0.60 | F.Cu/B.Cu | (115.0750, 123.6000) / 4.689 |
| 1294 | SPI_MISO | (109.5270, 97.6756) | 0.30/0.60 | F.Cu/B.Cu | (110.4500, 96.2500) / 1.698 |
| 1295 | SPI_MISO | (122.4680, 94.9523) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (125.4750, 94.0500) / 3.139 |
| 1328 | SPI_MOSI | (104.3346, 107.6000) | 0.30/0.60 | F.Cu/B.Cu | (103.8750, 108.4000) / 0.923 |
| 1329 | SPI_MOSI | (118.6346, 134.3000) | 0.30/0.60 | In2.Cu/B.Cu | (116.2500, 135.8000) / 2.817 |
| 1330 | SPI_MOSI | (111.9346, 140.1000) | 0.30/0.60 | F.Cu/B.Cu | (111.8500, 139.0875) / 1.016 |
| 1331 | SPI_MOSI | (120.6346, 140.1000) | 0.30/0.60 | In2.Cu/B.Cu | (116.6500, 139.0875) / 4.111 |
| 1332 | SPI_MOSI | (109.4346, 136.7000) | 0.30/0.60 | In2.Cu/B.Cu | (109.8500, 135.8000) / 0.991 |
| 1333 | SPI_MOSI | (115.6190, 98.8874) | 0.30/0.60 | F.Cu/B.Cu | (110.4500, 96.2500) / 5.803 |
| 1334 | SPI_MOSI | (109.1346, 134.2000) | 0.30/0.60 | F.Cu/In2.Cu | (109.8500, 135.8000) / 1.753 |
| 1335 | SPI_MOSI | (116.8346, 132.5000) | 0.30/0.60 | F.Cu/B.Cu | (116.8750, 131.6500) / 0.851 |
| 1336 | SPI_MOSI | (104.4346, 105.6000) | 0.30/0.60 | F.Cu/B.Cu | (103.5000, 104.0000) / 1.853 |
| 1337 | SPI_MOSI | (106.5346, 125.8000) | 0.30/0.60 | F.Cu/B.Cu | (107.1000, 127.6000) / 1.887 |
| 1381 | ADS_CLK | (104.1420, 101.0000) | 0.30/0.60 | F.Cu/In2.Cu | (104.0000, 99.7500) / 1.258 |
| 1382 | ADS_CLK | (134.0000, 134.6000) | 0.30/0.60 | F.Cu/B.Cu | (133.9750, 137.5000) / 2.900 |
| 1383 | ADS_CLK | (110.5435, 137.6590) | 0.30/0.60 | In2.Cu/B.Cu | (109.4500, 139.0875) / 1.799 |
| 1384 | ADS_CLK | (140.4000, 123.9000) | 0.30/0.60 | F.Cu/B.Cu | (140.6000, 119.0000) / 4.904 |
| 1385 | ADS_CLK | (131.7400, 138.3000) | 0.30/0.60 | F.Cu/B.Cu | (129.6700, 137.7000) / 2.155 |
| 1422 | EEG4 | (87.9328, 102.3362) | 0.30/0.60 | F.Cu/In2.Cu | (89.4750, 102.3500) / 1.542 |
| 1423 | EEG4 | (88.8028, 98.9962) | 0.30/0.60 | In2.Cu/B.Cu | (91.0000, 97.0000) / 2.969 |
| 1424 | EEG4 | (93.0629, 100.3210) | 0.30/0.60 | F.Cu/B.Cu | (91.0000, 97.0000) / 3.910 |
| 1445 | ADS_DOUT | (107.7941, 100.6866) | 0.30/0.60 | F.Cu/B.Cu | (104.0000, 99.7500) / 3.908 |
| 1446 | ADS_DOUT | (104.0305, 98.7991) | 0.30/0.60 | F.Cu/B.Cu | (104.0000, 99.7500) / 0.951 |
| 1462 | GPIO1_MARK | (106.9870, 98.7000) | 0.30/0.60 | F.Cu/B.Cu | (104.0000, 99.7500) / 3.166 |
| 1463 | GPIO1_MARK | (112.6870, 99.0000) | 0.30/0.60 | F.Cu/B.Cu | (110.4500, 96.2500) / 3.545 |
| 1464 | GPIO1_MARK | (112.7935, 122.4000) | 0.30/0.60 | F.Cu/In2.Cu | (115.0750, 123.6000) / 2.578 |
| 1465 | GPIO1_MARK | (113.4383, 112.5433) | 0.30/0.60 | F.Cu/In2.Cu | (115.0750, 116.4000) / 4.190 |
| 1486 | BIASINV_OPT | (95.7134, 83.7902) | 0.30/0.60 | F.Cu/In2.Cu | (97.9236, 88.2615) / 4.988 |
| 1532 | GPIO3_SLOT | (115.5000, 109.8000) | 0.30/0.60 | In2.Cu/B.Cu | (115.0750, 116.4000) / 6.614 |
| 1533 | GPIO3_SLOT | (113.8032, 110.3141) | 0.30/0.60 | F.Cu/B.Cu | (115.0750, 116.4000) / 6.217 |
| 1534 | GPIO3_SLOT | (114.9000, 104.8000) | 0.30/0.60 | In2.Cu/B.Cu | (108.0500, 106.7000) / 7.109 |
| 1535 | GPIO3_SLOT | (110.6108, 111.1359) | 0.30/0.60 | F.Cu/B.Cu | (108.0500, 106.7000) / 5.122 |
| 1536 | GPIO3_SLOT | (110.2000, 100.3000) | 0.30/0.60 | F.Cu/In2.Cu | (110.4500, 96.2500) / 4.058 |
| 1537 | GPIO3_SLOT | (114.1000, 111.1000) | 0.30/0.60 | F.Cu/In2.Cu/B.Cu | (115.0750, 116.4000) / 5.389 |
| 1566 | EEG3 | (92.9227, 101.2660) | 0.30/0.60 | F.Cu/B.Cu | (89.4750, 102.3500) / 3.614 |
| 1567 | EEG3 | (88.2227, 103.8660) | 0.30/0.60 | F.Cu/B.Cu | (89.9500, 103.6250) / 1.744 |
| 1581 | GPIO2_PG | (102.1000, 129.1500) | 0.30/0.60 | F.Cu/B.Cu | (102.5500, 131.0000) / 1.904 |
| 1582 | GPIO2_PG | (102.6000, 97.7500) | 0.30/0.60 | F.Cu/B.Cu | (102.7500, 96.0000) / 1.756 |

</details>

<details>
<summary>All placed pads</summary>

| Ref.pad | Net | Center mm | Pad mm | Drill mm | Layers |
| --- | --- | --- | --- | --- | --- |
| C1.1 | EEG1 | (88.0500, 113.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C1.2 | GND | (89.9500, 113.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C10.1 | BIASOUT | (92.0500, 86.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C10.2 | BIASINV | (93.9500, 86.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C15.1 | REF_FILTERED | (88.0500, 137.6000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C15.2 | GND | (89.9500, 137.6000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C2.1 | EEG2 | (88.0500, 109.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C2.2 | GND | (89.9500, 109.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C20.1 | VBAT | (106.0000, 78.9500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C20.2 | GND | (106.0000, 77.0500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C21.1 | AVDD_5V | (114.0000, 78.9500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C21.2 | GND | (114.0000, 77.0500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C22.1 | VBAT | (124.0000, 78.9500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C22.2 | GND | (124.0000, 77.0500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C23.1 | DVDD_3V3 | (132.0000, 80.9500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C23.2 | GND | (132.0000, 79.0500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C24.1 | VCAP1 | (104.0000, 111.1600) | [1.34, 2.39] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C24.2 | GND | (104.0000, 114.2400) | [1.34, 2.39] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C25.1 | VCAP2 | (105.2500, 106.7000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C25.2 | GND | (107.1500, 106.7000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C26.1 | VCAP3 | (100.9500, 91.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C26.2 | GND | (99.0500, 91.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C27.1 | VCAP3 | (100.9500, 88.8000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C27.2 | GND | (99.0500, 88.8000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C28.1 | VCAP4 | (100.7500, 111.0500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C28.2 | GND | (100.7500, 112.9500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C29.1 | VREFP | (100.0250, 108.4000) | [1.15, 2.7] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C29.2 | GND | (102.9750, 108.4000) | [1.15, 2.7] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C3.1 | EEG3 | (88.0500, 105.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C3.2 | GND | (89.9500, 105.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C30.1 | VREFP | (98.1500, 107.8500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C30.2 | GND | (98.1500, 109.7500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C31.1 | AVDD_5V | (96.1000, 107.4500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C31.2 | GND | (96.1000, 109.3500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C32.1 | AVDD_5V | (96.1000, 111.0500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C32.2 | GND | (96.1000, 112.9500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C33.1 | AVDD_5V | (93.8000, 109.2500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C33.2 | GND | (93.8000, 111.1500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C34.1 | AVDD_5V | (96.9500, 92.2000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C34.2 | GND | (95.0500, 92.2000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C35.1 | AVDD_5V | (97.4500, 89.5000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C35.2 | GND | (95.5500, 89.5000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C36.1 | AVDD_5V | (102.5500, 91.7000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C36.2 | GND | (104.4500, 91.7000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C37.1 | AVDD_5V | (109.0500, 86.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C37.2 | GND | (110.9500, 86.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C38.1 | AVDD_5V | (109.0500, 89.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C38.2 | GND | (110.9500, 89.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C39.1 | DVDD_3V3 | (107.6500, 96.2500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C39.2 | GND | (109.5500, 96.2500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C4.1 | EEG4 | (88.0500, 101.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C4.2 | GND | (89.9500, 101.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C40.1 | DVDD_3V3 | (104.5000, 89.7500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C40.2 | GND | (104.5000, 87.8500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C41.1 | DVDD_3V3 | (109.0500, 92.5000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C41.2 | GND | (110.9500, 92.5000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C42.1 | VREFP | (97.5250, 116.2000) | [1.15, 2.7] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C42.2 | GND | (100.4750, 116.2000) | [1.15, 2.7] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C43.1 | HOST_3V3 | (129.0000, 98.9500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C43.2 | GND | (129.0000, 97.0500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C44.1 | HOST_3V3 | (129.0000, 113.9500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C44.2 | GND | (129.0000, 112.0500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C45.1 | DVDD_3V3 | (120.6500, 100.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C45.2 | GND | (122.5500, 100.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C46.1 | DVDD_3V3 | (120.6500, 115.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C46.2 | GND | (122.5500, 115.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C47.1 | HOST_3V3 | (129.0000, 129.9500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C47.2 | GND | (129.0000, 128.0500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C48.1 | DVDD_3V3 | (120.6500, 131.4000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C48.2 | GND | (122.5500, 131.4000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C5.1 | EEG5 | (88.0500, 97.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C5.2 | GND | (89.9500, 97.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C6.1 | EEG6 | (88.0500, 93.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C6.2 | GND | (89.9500, 93.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C70.1 | DVDD_3V3 | (123.0000, 136.3500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C70.2 | GND | (123.0000, 134.4500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C71.1 | DVDD_3V3 | (103.6000, 62.4500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C71.2 | GND | (103.6000, 60.5500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C9.1 | REF_FILTERED | (88.0500, 135.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C9.2 | GND | (89.9500, 135.0000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C90.1 | REF_MOD | (91.8000, 102.1500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C90.2 | GND | (91.8000, 100.2500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C91.1 | AVDD_5V | (94.5500, 131.8000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C91.2 | GND | (96.4500, 131.8000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C92.1 | DVDD_3V3 | (104.0500, 127.6000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C92.2 | GND | (105.9500, 127.6000) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C93.1 | DVDD_3V3 | (115.5000, 133.5500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| C93.2 | GND | (115.5000, 131.6500) | [1.0, 1.45] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D1.1 | GND | (82.5625, 112.0500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D1.2 | AVDD_5V | (82.5625, 113.9500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D1.3 | EEG1 | (84.4375, 113.0000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D10.1 | VBAT_DIODE | (110.0000, 68.0000) | [2.5, 1.8] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D10.2 | VBAT_FUSED | (114.0000, 68.0000) | [2.5, 1.8] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D15.1 | DVDD_3V3 | (95.0625, 56.5500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D15.2 | unconnected-(D15-NC-Pad2) | (95.0625, 58.4500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D15.3 | MARK_PU | (96.9375, 57.5000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D16.1 | GND | (84.5625, 62.0500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D16.2 | DVDD_3V3 | (84.5625, 63.9500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D16.3 | MARK_SCHMITT | (86.4375, 63.0000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D17.1 | VREFP | (102.5625, 118.6500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D17.2 | unconnected-(D17-NC-Pad2) | (102.5625, 120.5500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D17.3 | AVDD_5V | (104.4375, 119.6000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D18.1 | STACK_PG | (105.0625, 134.8500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D18.2 | unconnected-(D18-NC-Pad2) | (105.0625, 136.7500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D18.3 | PG_LOCAL | (106.9375, 135.8000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D19.1 | AVDD_5V | (119.5625, 85.5500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D19.2 | unconnected-(D19-NC-Pad2) | (119.5625, 87.4500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D19.3 | VBAT | (121.4375, 86.5000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D2.1 | GND | (82.5625, 108.0500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D2.2 | AVDD_5V | (82.5625, 109.9500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D2.3 | EEG2 | (84.4375, 109.0000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D3.1 | GND | (82.5625, 104.0500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D3.2 | AVDD_5V | (82.5625, 105.9500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D3.3 | EEG3 | (84.4375, 105.0000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D4.1 | GND | (82.5625, 100.0500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D4.2 | AVDD_5V | (82.5625, 101.9500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D4.3 | EEG4 | (84.4375, 101.0000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D5.1 | GND | (82.5625, 96.0500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D5.2 | AVDD_5V | (82.5625, 97.9500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D5.3 | EEG5 | (84.4375, 97.0000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D6.1 | GND | (82.5625, 92.0500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D6.2 | AVDD_5V | (82.5625, 93.9500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D6.3 | EEG6 | (84.4375, 93.0000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D9.1 | GND | (82.5625, 134.0500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D9.2 | AVDD_5V | (82.5625, 135.9500) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| D9.3 | REF_FILTERED | (84.4375, 135.0000) | [1.475, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| F1.1 | VBAT_RAW | (122.6375, 68.0000) | [1.125, 3.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| F1.2 | VBAT_FUSED | (118.3625, 68.0000) | [1.125, 3.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| H1.mechanical | Unassigned | (56.0000, 54.0000) | [3.2, 3.2] | [3.2, 3.2] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| H2.mechanical | Unassigned | (140.0000, 54.0000) | [3.2, 3.2] | [3.2, 3.2] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| H3.mechanical | Unassigned | (140.0000, 146.0000) | [3.2, 3.2] | [3.2, 3.2] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| H4.mechanical | Unassigned | (54.0000, 146.0000) | [3.2, 3.2] | [3.2, 3.2] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J1.mechanical | Unassigned | (56.8660, 122.4600) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J1.mechanical | Unassigned | (56.8660, 127.5400) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J1.1 | CONTACT_1 | (67.0260, 125.0000) | [3.1, 3.1] | [2.1, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J10.mechanical | Unassigned | (56.8660, 62.4600) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J10.mechanical | Unassigned | (56.8660, 67.5400) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J10.1 | CONTACT_BIAS | (67.0260, 65.0000) | [3.1, 3.1] | [2.1, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.1 | GND | (137.0000, 96.0000) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.10 | HOST_ADS_PWDN_N | (139.5400, 106.1600) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.11 | HOST_3V3 | (137.0000, 108.7000) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.12 | IF_EN | (139.5400, 108.7000) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.13 | HOST_ADS_CS2_N | (137.0000, 111.2400) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.14 | HOST_ADS_CS3_N | (139.5400, 111.2400) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.2 | unconnected-(J11-Pin_2-Pad2) | (139.5400, 96.0000) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.3 | HOST_SPI_SCLK | (137.0000, 98.5400) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.4 | HOST_SPI_MOSI | (139.5400, 98.5400) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.5 | HOST_SPI_MISO | (137.0000, 101.0800) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.6 | HOST_ADS_CS1_N | (139.5400, 101.0800) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.7 | HOST_ADS_DRDY_N | (137.0000, 103.6200) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.8 | HOST_ADS_RESET_N | (139.5400, 103.6200) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J11.9 | HOST_ADS_START | (137.0000, 106.1600) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J12.1 | VBAT_RAW | (130.0000, 73.0000) | [1.7, 2.0] | [1.0, 1.0] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J12.2 | GND | (132.5000, 73.0000) | [1.7, 2.0] | [1.0, 1.0] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J17.1 | MARK_IN | (88.0000, 57.0000) | [1.7, 2.0] | [1.0, 1.0] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J17.2 | GND | (90.5000, 57.0000) | [1.7, 2.0] | [1.0, 1.0] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.1 | VBAT | (102.5000, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.10 | ADS_RESET_N | (112.6600, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.11 | ADS_PWDN_N | (115.2000, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.12 | MARK | (115.2000, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.13 | ADS_CS1_N | (117.7400, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.14 | ADS_CS2_N | (117.7400, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.15 | ADS_CS3_N | (120.2800, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.16 | SPI_MISO | (120.2800, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.17 | SPI_MOSI | (122.8200, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.18 | GND | (122.8200, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.19 | GND | (125.3600, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.2 | VBAT | (102.5000, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.20 | SPI_SCLK | (125.3600, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.21 | GND | (127.9000, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.22 | GND | (127.9000, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.23 | ADS_CLK | (130.4400, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.24 | GND | (130.4400, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.3 | GND | (105.0400, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.4 | GND | (105.0400, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.5 | DVDD_3V3 | (107.5800, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.6 | DVDD_3V3 | (107.5800, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.7 | GND | (110.1200, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.8 | STACK_PG | (110.1200, 146.0400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J18.9 | ADS_START | (112.6600, 143.5000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.1 | GND | (80.0000, 122.0000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.10 | GND | (90.1600, 124.5400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.11 | BIASINV_OPT | (92.7000, 122.0000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.12 | GND | (92.7000, 124.5400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.2 | GND | (80.0000, 124.5400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.3 | REF_BUF | (82.5400, 122.0000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.4 | GND | (82.5400, 124.5400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.5 | GND | (85.0800, 122.0000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.6 | GND | (85.0800, 124.5400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.7 | GND | (87.6200, 122.0000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.8 | GND | (87.6200, 124.5400) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J19.9 | GND | (90.1600, 122.0000) | [1.7, 1.7] | [1.02, 1.02] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J2.mechanical | Unassigned | (56.8660, 112.4600) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J2.mechanical | Unassigned | (56.8660, 117.5400) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J2.1 | CONTACT_2 | (67.0260, 115.0000) | [3.1, 3.1] | [2.1, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J3.mechanical | Unassigned | (56.8660, 102.4600) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J3.mechanical | Unassigned | (56.8660, 107.5400) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J3.1 | CONTACT_3 | (67.0260, 105.0000) | [3.1, 3.1] | [2.1, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J4.mechanical | Unassigned | (56.8660, 92.4600) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J4.mechanical | Unassigned | (56.8660, 97.5400) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J4.1 | CONTACT_4 | (67.0260, 95.0000) | [3.1, 3.1] | [2.1, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J5.mechanical | Unassigned | (56.8660, 82.4600) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J5.mechanical | Unassigned | (56.8660, 87.5400) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J5.1 | CONTACT_5 | (67.0260, 85.0000) | [3.1, 3.1] | [2.1, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J6.mechanical | Unassigned | (56.8660, 72.4600) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J6.mechanical | Unassigned | (56.8660, 77.5400) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J6.1 | CONTACT_6 | (67.0260, 75.0000) | [3.1, 3.1] | [2.1, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J9.mechanical | Unassigned | (56.8660, 132.4600) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J9.mechanical | Unassigned | (56.8660, 137.5400) | [5.0, 2.9] | [4.2, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| J9.1 | CONTACT_REF | (67.0260, 135.0000) | [3.1, 3.1] | [2.1, 2.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| R1.1 | CONTACT_1 | (70.0875, 125.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R1.2 | INPUT_RMID_1 | (71.9125, 125.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R10.1 | INPUT_RMID_5 | (74.0875, 85.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R10.2 | EEG5 | (75.9125, 85.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R100.1 | VBAT_SENSE | (110.9000, 132.5125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R100.2 | GND | (110.9000, 130.6875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R101.1 | Y1_OE | (125.2875, 132.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R101.2 | DVDD_3V3 | (127.1125, 132.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R11.1 | CONTACT_6 | (70.0875, 75.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R11.2 | INPUT_RMID_6 | (71.9125, 75.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R12.1 | INPUT_RMID_6 | (74.0875, 75.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R12.2 | EEG6 | (75.9125, 75.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R130.1 | ADS_CS2_N | (115.6000, 140.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R130.2 | GND | (115.6000, 139.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R141.1 | BUF_ADS_CS2_N | (118.9125, 128.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R141.2 | ADS_CS2_N | (117.0875, 128.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R142.1 | BUF_ADS_CS3_N | (118.9125, 126.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R142.2 | ADS_CS3_N | (117.0875, 126.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R17.1 | CONTACT_REF | (70.0875, 135.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R17.2 | INPUT_RMID_REF | (71.9125, 135.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R18.1 | INPUT_RMID_REF | (74.0875, 135.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R18.2 | REF_FILTERED | (75.9125, 135.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R2.1 | INPUT_RMID_1 | (74.0875, 125.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R2.2 | EEG1 | (75.9125, 125.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R20.1 | BIASOUT | (92.0875, 89.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R20.2 | BIASINV | (93.9125, 89.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R21.1 | BIASOUT | (75.9125, 65.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R21.2 | BIAS_LIMIT_MID | (74.0875, 65.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R22.1 | BIAS_LIMIT_MID | (71.9125, 65.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R22.2 | CONTACT_BIAS | (70.0875, 65.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R3.1 | CONTACT_2 | (70.0875, 115.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R3.2 | INPUT_RMID_2 | (71.9125, 115.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R30.1 | ADS_CS1_N | (113.2000, 140.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R30.2 | GND | (113.2000, 139.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R31.1 | ADS_RESET_N | (101.2000, 140.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R31.2 | GND | (101.2000, 139.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R32.1 | ADS_PWDN_N | (103.6000, 140.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R32.2 | GND | (103.6000, 139.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R33.1 | ADS_START | (106.0000, 140.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R33.2 | GND | (106.0000, 139.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R34.1 | SPI_SCLK | (108.4000, 140.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R34.2 | GND | (108.4000, 139.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R35.1 | SPI_MOSI | (110.8000, 140.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R35.2 | GND | (110.8000, 139.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R36.1 | CLKSEL | (107.0000, 90.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R36.2 | GND | (107.0000, 89.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R37.1 | GPIO1_MARK | (112.0875, 123.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R37.2 | GND | (113.9125, 123.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R39.1 | GPIO3_SLOT | (112.0875, 116.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R39.2 | GND | (113.9125, 116.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R4.1 | INPUT_RMID_2 | (74.0875, 115.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R4.2 | EEG2 | (75.9125, 115.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R40.1 | GPIO4_SLOT | (112.0875, 121.2000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R40.2 | GND | (113.9125, 121.2000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R41.1 | BUF_SPI_SCLK | (118.9125, 98.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R41.2 | SPI_SCLK | (117.0875, 98.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R42.1 | BUF_SPI_MOSI | (118.9125, 96.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R42.2 | SPI_MOSI | (117.0875, 96.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R43.1 | BUF_ADS_CS1_N | (118.9125, 94.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R43.2 | ADS_CS1_N | (117.0875, 94.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R44.1 | BUF_ADS_RESET_N | (118.9125, 113.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R44.2 | ADS_RESET_N | (117.0875, 113.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R45.1 | BUF_ADS_START | (118.9125, 111.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R45.2 | ADS_START | (117.0875, 111.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R46.1 | BUF_ADS_PWDN_N | (118.9125, 109.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R46.2 | ADS_PWDN_N | (117.0875, 109.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R47.1 | BUF_HOST_SPI_MISO | (129.7875, 95.3500) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R47.2 | HOST_SPI_MISO | (131.6125, 95.3500) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R48.1 | BUF_HOST_ADS_DRDY_N | (129.7875, 110.3500) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R48.2 | HOST_ADS_DRDY_N | (131.6125, 110.3500) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R49.1 | IF_EN | (130.0875, 116.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R49.2 | GND | (131.9125, 116.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R5.1 | CONTACT_3 | (70.0875, 105.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R5.2 | INPUT_RMID_3 | (71.9125, 105.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R50.1 | AVDD_5V | (116.5000, 78.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R50.2 | GND | (116.5000, 77.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R51.1 | DVDD_3V3 | (134.5000, 80.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R51.2 | GND | (134.5000, 79.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R52.1 | AVDD_5V | (116.5000, 81.2875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R52.2 | GND | (116.5000, 83.1125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R54.1 | ADS_DOUT | (108.0875, 99.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R54.2 | SPI_MISO | (109.9125, 99.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R56.1 | HOST_ADS_CS1_N | (131.5875, 123.5000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R56.2 | HOST_3V3 | (133.4125, 123.5000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R57.1 | HOST_ADS_CS2_N | (131.5875, 125.9000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R57.2 | HOST_3V3 | (133.4125, 125.9000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R58.1 | BIASINV | (92.0875, 83.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R58.2 | BIASINV_OPT | (93.9125, 83.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R6.1 | INPUT_RMID_3 | (74.0875, 105.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R6.2 | EEG3 | (75.9125, 105.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R7.1 | CONTACT_4 | (70.0875, 95.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R7.2 | INPUT_RMID_4 | (71.9125, 95.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R70.1 | Y1_OUT | (130.9875, 135.1000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R70.2 | ADS_CLK | (132.8125, 135.1000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R71.1 | ADS_CLK | (130.9875, 137.5000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R71.2 | GND | (132.8125, 137.5000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R72.1 | CLKSEL | (107.0000, 87.4125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R72.2 | DVDD_3V3 | (107.0000, 85.5875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R74.1 | MARK_PU | (95.0875, 61.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R74.2 | MARK_IN | (96.9125, 61.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R75.1 | MARK_IN | (89.0875, 63.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R75.2 | MARK_SCHMITT | (90.9125, 63.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R76.1 | MARK | (112.5875, 95.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R76.2 | GPIO1_MARK | (114.4125, 95.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R8.1 | INPUT_RMID_4 | (74.0875, 95.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R8.2 | EEG4 | (75.9125, 95.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R80.1 | ADS_CS1_N | (109.2875, 102.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R80.2 | ADS_CS_LOCAL_N | (111.1125, 102.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R81.1 | ADS_CS2_N | (109.2875, 104.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R81.2 | ADS_CS_LOCAL_N | (111.1125, 104.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R82.1 | ADS_CS3_N | (109.2875, 107.2000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R82.2 | ADS_CS_LOCAL_N | (111.1125, 107.2000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R83.1 | DVDD_3V3 | (112.0875, 114.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R83.2 | GPIO3_SLOT | (113.9125, 114.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R84.1 | DVDD_3V3 | (112.0875, 118.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R84.2 | GPIO4_SLOT | (113.9125, 118.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R85.1 | PG_LOCAL | (101.6000, 131.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R85.2 | GPIO2_PG | (101.6000, 130.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R86.1 | ADS_CS_LOCAL_N | (109.2875, 109.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R86.2 | DVDD_3V3 | (111.1125, 109.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R87.1 | PG_LOCAL | (108.4000, 131.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R87.2 | DVDD_3V3 | (108.4000, 130.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R88.1 | ADS_DRDY_N | (116.5875, 116.5000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R88.2 | DVDD_3V3 | (118.4125, 116.5000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R89.1 | ADS_CS3_N | (118.0000, 140.9125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R89.2 | GND | (118.0000, 139.0875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R9.1 | CONTACT_5 | (70.0875, 85.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R9.2 | INPUT_RMID_5 | (71.9125, 85.0000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R90.1 | HOST_ADS_CS3_N | (131.5875, 128.3000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R90.2 | HOST_3V3 | (133.4125, 128.3000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R92.1 | STACK_PG | (120.8875, 138.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R92.2 | DVDD_3V3 | (122.7125, 138.8000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R95.1 | MARK_OUT | (101.4125, 64.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R95.2 | MARK | (99.5875, 64.6000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R96.1 | REF_BUF_DRV | (98.5375, 135.0000) | [1.125, 1.75] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R96.2 | REF_BUF | (101.4625, 135.0000) | [1.125, 1.75] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R97.1 | REF_BUF | (91.8000, 105.7125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R97.2 | REF_MOD | (91.8000, 103.8875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R98.1 | REF_FILTERED | (94.5875, 138.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R98.2 | REF_BUF | (96.4125, 138.4000) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R99.1 | VBAT | (113.4000, 132.5125) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| R99.2 | VBAT_SENSE | (113.4000, 130.6875) | [1.025, 1.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| SW1.1 | VBAT_DIODE | (104.0000, 68.0000) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| SW1.2 | VBAT | (104.0000, 70.5400) | [1.7, 1.7] | [1.1, 1.1] | F.Cu, F.Mask, B.Cu, B.Mask, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, In9.Cu, In10.Cu, In11.Cu, In12.Cu, In13.Cu, In14.Cu, In15.Cu, In16.Cu, In17.Cu, In18.Cu, In19.Cu, In20.Cu, In21.Cu, In22.Cu, In23.Cu, In24.Cu, In25.Cu, In26.Cu, In27.Cu, In28.Cu, In29.Cu, In30.Cu |
| TP1.1 | GND | (142.0000, 119.0000) | [1.5, 1.5] | [0.0, 0.0] | F.Cu, F.Mask |
| TP2.1 | ADS_CLK | (142.0000, 122.3000) | [1.5, 1.5] | [0.0, 0.0] | F.Cu, F.Mask |
| TP3.1 | ADS_DRDY_N | (142.0000, 125.6000) | [1.5, 1.5] | [0.0, 0.0] | F.Cu, F.Mask |
| TP5.1 | AVDD_5V | (142.0000, 128.9000) | [1.5, 1.5] | [0.0, 0.0] | F.Cu, F.Mask |
| TP6.1 | DVDD_3V3 | (142.0000, 132.2000) | [1.5, 1.5] | [0.0, 0.0] | F.Cu, F.Mask |
| TP7.1 | REF_BUF | (98.5000, 147.0000) | [1.5, 1.5] | [0.0, 0.0] | F.Cu, F.Mask |
| TP8.1 | PG_LOCAL | (142.0000, 135.5000) | [1.5, 1.5] | [0.0, 0.0] | F.Cu, F.Mask |
| TP9.1 | STACK_PG | (142.0000, 138.8000) | [1.5, 1.5] | [0.0, 0.0] | F.Cu, F.Mask |
| U1.1 | AVDD_5V | (94.3375, 96.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.10 | EEG4 | (94.3375, 100.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.11 | REF_MOD | (94.3375, 101.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.12 | EEG3 | (94.3375, 101.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.13 | REF_MOD | (94.3375, 102.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.14 | EEG2 | (94.3375, 102.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.15 | REF_MOD | (94.3375, 103.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.16 | EEG1 | (94.3375, 103.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.17 | unconnected-(U1-SRB1-Pad17) | (96.2500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.18 | unconnected-(U1-SRB2-Pad18) | (96.7500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.19 | AVDD_5V | (97.2500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.2 | AVDD_5V | (94.3375, 96.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.20 | GND | (97.7500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.21 | AVDD_5V | (98.2500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.22 | AVDD_5V | (98.7500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.23 | GND | (99.2500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.24 | VREFP | (99.7500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.25 | GND | (100.2500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.26 | VCAP4 | (100.7500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.27 | unconnected-(U1-NC-Pad27) | (101.2500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.28 | VCAP1 | (101.7500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.29 | unconnected-(U1-NC-Pad29) | (102.2500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.3 | AVDD_5V | (94.3375, 97.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.30 | VCAP2 | (102.7500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.31 | GND | (103.2500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.32 | GND | (103.7500, 105.6625) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.33 | GND | (105.6625, 103.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.34 | SPI_MOSI | (105.6625, 103.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.35 | ADS_PWDN_N | (105.6625, 102.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.36 | ADS_RESET_N | (105.6625, 102.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.37 | ADS_CLK | (105.6625, 101.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.38 | ADS_START | (105.6625, 101.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.39 | ADS_CS_LOCAL_N | (105.6625, 100.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.4 | AVDD_5V | (94.3375, 97.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.40 | SPI_SCLK | (105.6625, 100.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.41 | GND | (105.6625, 99.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.42 | GPIO1_MARK | (105.6625, 99.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.43 | ADS_DOUT | (105.6625, 98.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.44 | GPIO2_PG | (105.6625, 98.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.45 | GPIO3_SLOT | (105.6625, 97.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.46 | GPIO4_SLOT | (105.6625, 97.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.47 | ADS_DRDY_N | (105.6625, 96.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.48 | DVDD_3V3 | (105.6625, 96.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.49 | GND | (103.7500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.5 | REF_MOD | (94.3375, 98.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.50 | DVDD_3V3 | (103.2500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.51 | GND | (102.7500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.52 | CLKSEL | (102.2500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.53 | GND | (101.7500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.54 | AVDD_5V | (101.2500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.55 | VCAP3 | (100.7500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.56 | AVDD_5V | (100.2500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.57 | GND | (99.7500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.58 | GND | (99.2500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.59 | AVDD_5V | (98.7500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.6 | EEG6 | (94.3375, 98.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.60 | unconnected-(U1-BIASREF-Pad60) | (98.2500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.61 | BIASINV | (97.7500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.62 | GND | (97.2500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.63 | BIASOUT | (96.7500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.64 | unconnected-(U1-RESERVED-Pad64) | (96.2500, 94.3375) | [0.3, 1.475] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.7 | REF_MOD | (94.3375, 99.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.8 | EEG5 | (94.3375, 99.7500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U1.9 | REF_MOD | (94.3375, 100.2500) | [1.475, 0.3] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U10.1 | Y1_OE | (117.5625, 134.8500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U10.2 | GND | (117.5625, 135.8000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U10.3 | STACK_PG | (117.5625, 136.7500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U10.4 | unconnected-(U10-CT-Pad4) | (119.8375, 136.7500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U10.5 | DVDD_3V3 | (119.8375, 135.8000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U10.6 | DVDD_3V3 | (119.8375, 134.8500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U11.1 | REF_BUF_DRV | (94.3625, 134.0500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U11.2 | GND | (94.3625, 135.0000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U11.3 | REF_FILTERED | (94.3625, 135.9500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U11.4 | REF_BUF_DRV | (96.6375, 135.9500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U11.5 | AVDD_5V | (96.6375, 134.0500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U12.1 | STACK_PG | (111.1625, 134.8500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U12.2 | GND | (111.1625, 135.8000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U12.3 | unconnected-(U12-~{MR}-Pad3) | (111.1625, 136.7500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U12.4 | unconnected-(U12-CT-Pad4) | (113.4375, 136.7500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U12.5 | VBAT_SENSE | (113.4375, 135.8000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U12.6 | DVDD_3V3 | (113.4375, 134.8500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U2.1 | VBAT | (108.8625, 78.0500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U2.2 | GND | (108.8625, 79.0000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U2.3 | VBAT | (108.8625, 79.9500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U2.4 | GND | (111.1375, 79.9500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U2.5 | AVDD_5V | (111.1375, 78.0500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U3.1 | VBAT | (126.8625, 78.0500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U3.2 | GND | (126.8625, 79.0000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U3.3 | VBAT | (126.8625, 79.9500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U3.4 | GND | (129.1375, 79.9500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U3.5 | DVDD_3V3 | (129.1375, 78.0500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.1 | HOST_3V3 | (126.8625, 97.9500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.10 | SPI_MISO | (121.1375, 95.3500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.11 | BUF_ADS_CS1_N | (121.1375, 96.0000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.12 | BUF_SPI_MOSI | (121.1375, 96.6500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.13 | BUF_SPI_SCLK | (121.1375, 97.3000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.14 | DVDD_3V3 | (121.1375, 97.9500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.2 | HOST_SPI_SCLK | (126.8625, 97.3000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.3 | HOST_SPI_MOSI | (126.8625, 96.6500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.4 | HOST_ADS_CS1_N | (126.8625, 96.0000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.5 | BUF_HOST_SPI_MISO | (126.8625, 95.3500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.6 | unconnected-(U4-NC-Pad6) | (126.8625, 94.7000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.7 | GND | (126.8625, 94.0500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.8 | IF_EN | (121.1375, 94.0500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U4.9 | unconnected-(U4-NC-Pad9) | (121.1375, 94.7000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.1 | HOST_3V3 | (126.8625, 112.9500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.10 | ADS_DRDY_N | (121.1375, 110.3500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.11 | BUF_ADS_PWDN_N | (121.1375, 111.0000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.12 | BUF_ADS_START | (121.1375, 111.6500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.13 | BUF_ADS_RESET_N | (121.1375, 112.3000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.14 | DVDD_3V3 | (121.1375, 112.9500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.2 | HOST_ADS_RESET_N | (126.8625, 112.3000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.3 | HOST_ADS_START | (126.8625, 111.6500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.4 | HOST_ADS_PWDN_N | (126.8625, 111.0000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.5 | BUF_HOST_ADS_DRDY_N | (126.8625, 110.3500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.6 | unconnected-(U5-NC-Pad6) | (126.8625, 109.7000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.7 | GND | (126.8625, 109.0500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.8 | IF_EN | (121.1375, 109.0500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U5.9 | unconnected-(U5-NC-Pad9) | (121.1375, 109.7000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.1 | HOST_3V3 | (126.8625, 128.9500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.10 | GND | (121.1375, 126.3500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.11 | unconnected-(U7-B3Y-Pad11) | (121.1375, 127.0000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.12 | BUF_ADS_CS3_N | (121.1375, 127.6500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.13 | BUF_ADS_CS2_N | (121.1375, 128.3000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.14 | DVDD_3V3 | (121.1375, 128.9500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.2 | HOST_ADS_CS2_N | (126.8625, 128.3000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.3 | HOST_ADS_CS3_N | (126.8625, 127.6500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.4 | GND | (126.8625, 127.0000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.5 | unconnected-(U7-A4Y-Pad5) | (126.8625, 126.3500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.6 | unconnected-(U7-NC-Pad6) | (126.8625, 125.7000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.7 | GND | (126.8625, 125.0500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.8 | IF_EN | (121.1375, 125.0500) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U7.9 | unconnected-(U7-NC-Pad9) | (121.1375, 125.7000) | [1.475, 0.4] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U8.1 | unconnected-(U8-NC-Pad1) | (99.3625, 60.5500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U8.2 | MARK_SCHMITT | (99.3625, 61.5000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U8.3 | GND | (99.3625, 62.4500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U8.4 | MARK_OUT | (101.6375, 62.4500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U8.5 | DVDD_3V3 | (101.6375, 60.5500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U9.1 | PG_LOCAL | (103.8625, 130.0500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U9.2 | GND | (103.8625, 131.0000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U9.3 | AVDD_5V | (103.8625, 131.9500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U9.4 | DVDD_3V3 | (106.1375, 131.9500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U9.5 | DVDD_3V3 | (106.1375, 131.0000) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| U9.6 | PG_LOCAL | (106.1375, 130.0500) | [1.325, 0.6] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| Y1.1 | Y1_OE | (125.7300, 137.7000) | [1.5, 2.0] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| Y1.2 | GND | (128.2700, 137.7000) | [1.5, 2.0] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| Y1.3 | Y1_OUT | (128.2700, 135.1000) | [1.5, 2.0] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |
| Y1.4 | DVDD_3V3 | (125.7300, 135.1000) | [1.5, 2.0] | [0.0, 0.0] | F.Cu, F.Mask, F.Paste |

</details>

