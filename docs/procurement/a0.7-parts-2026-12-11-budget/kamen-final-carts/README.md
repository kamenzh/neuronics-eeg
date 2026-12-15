# Kamen's final carts (input for the final review)

Put the **final** exports of every cart in this folder before you start the
final-review thread. The reviewer reads only what is in this folder. The
earlier cart files in `C:\Users\MSI\.t3\userdata\attachments\` are out of date:
they are from before the SiT8008 change.

None of these files may contain your name, address, e-mail, phone number or
order or account numbers. Cart exports normally contain none of these. If a
screenshot shows any of them, crop it out first.

## Files to drop here

| File name (suggested) | What it is | How to get it |
| --- | --- | --- |
| `digikey-cart-final.xlsx` (or `.csv`) | The DigiKey cart as it is now, after adding the SiT8008 | DigiKey cart page → **Export** / **Download** (the same way as before) |
| `mouser-cart-final.xls` (or `.xlsx`/`.csv`) | The Mouser basket as it is now | Mouser cart page → **Export** (the same way as before) |
| `jlcpcb-settings.png` (optional) | Screenshot of the filled JLCPCB quote form, **before** paying. Skip it if you use the settings in `../carts/jlcpcb_quote-settings.txt` unchanged | jlcpcb.com quote page, after the Gerber upload. Do not pay. |
| `jacks-alibaba.md` + images | Link to the touch-proof jack listing you will buy, plus screenshots of its drawing, dimensions and photos | Copy the link and save the listing images |
| `electrodes-sino-k.md` + images | Link to the electrode/lead listing, plus any photo or drawing showing the plug grip diameter | Same |
| `anything-else.md` (optional) | Any other shop or part not listed below | Free text |

If a shop cannot export, a full-page screenshot of the cart with part numbers
and quantities visible is enough.

## What Kamen has said (conversation-reported, 2026-12-11)

The reviewer must treat these as Kamen's statements and check them against the
files. They have not been checked against the files yet.

- **Build:** 12 channels, meaning two boards: slot 1 (base) and slot 2. A 3rd
  board (18 ch) may be added later.
- **ADS1299-6PAG:** one from DigiKey and one from Mouser, so both orders get free
  shipping.
- **U12 `TPS3808G01DBVR`:** from Mouser, because DigiKey has none in stock.
- **Samtec ESQ:** `ESQ-112-13-G-D` × 2 and `ESQ-106-13-G-D` × 2 from Mouser,
  with no spare for the V-08 hand-solder coupon.
- **Y1:** `SIT8008BI-33-33E-2.048000` added at DigiKey. It is a factory order
  ("Available To Order", factory stock shown). Kamen says he "removed the old
  one". The reviewer must check which line that was.
- **Spares:** the minimal set only. Kamen does not want to spend about €40 on
  spares.
- **Already owned:**
  - M3 nuts;
  - the SW1 2-pin header;
  - female-to-female Dupont jumper wires.
  These jumpers replace the JST XH leads (XHP-2 and ASXHSXH22K305) on J12
  (battery) and J17 (marker).
- **Bought elsewhere:**
  - touch-proof jacks from Alibaba (listing to be added here);
  - electrodes and leads from Sino-k (listing to be added here);
  - Ten20 paste from a Sofia shop for €10, picked up in person;
  - AA cells, bought locally.
- **Practice parts:** these may be in the DigiKey cart for soldering practice.
  They are not for the board:
  - `AVR128DA64T-I/PT`, a 64-TQFP practice chip;
  - `74HC00PW`, a TSSOP-14 practice chip;
  - a spare Geyer `12.94672`;
  - a spare `MF-MSMF020/33X-2`.
- **PCB:** JLCPCB, 4 layers, 94 × 100 mm, 5 pieces, 1.6 mm,
  JLC04161H-7628 stackup, ENIG, vias Untented, "Confirm Production file" on.
  The planned settings are in `../carts/jlcpcb_quote-settings.txt`.
- **No hot-air station.** Everything will be soldered with an iron.
