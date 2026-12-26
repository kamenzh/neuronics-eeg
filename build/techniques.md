# Techniques

[All pages](README.md)

Each technique has a short film without sound. Click its picture. GitHub shows the film, or offers it for download. The films are animations made from the board file, not films of a real board.

| Technique | Film |
| --- | --- |
| [Small resistor or capacitor (0603, 0805)](#chip-small) | [film](films/chip-small.mp4) |
| [Bigger part with two ends (1206, 1210, diode, tantalum)](#chip-big) | [film](films/chip-big.mp4) |
| [Small chip with 3 to 8 legs](#sot-small) | [film](films/sot-small.mp4) |
| [Chip with 8 to 20 legs in two rows](#chip-legs) | [film](films/chip-legs.mp4) |
| [The chip with 64 legs, U1](#chip-64) | [film](films/chip-64.mp4) |
| [Part without legs, Y1](#oscillator) | [film](films/oscillator.mp4) |
| [Part with wires or pins through the board](#through-hole) | [film](films/through-hole.mp4) |
| [Box header J11 with 14 pins, pin 2 pulled out](#header-14) | [film](films/header-14.mp4) |
| [The jacks in one line](#jacks-ruler) | [film](films/jacks-ruler.mp4) |
| [Long sockets of the base](#sockets-long) | [film](films/sockets-long.mp4) |
| [Short sockets of the expansion](#sockets-short) | [film](films/sockets-short.mp4) |
| [The board on legs, underside up](#legs) | [film](films/legs.mp4) |
| [Measuring without power](#measure) | [film](films/measure.mp4) |
| [EEG lead without a crimping tool](#lead-plug) | [film](films/lead-plug.mp4) |
| [Wires on the solder side of the carrier](#carrier-links) | [film](films/carrier-links.mp4) |
| [Joining and separating the two boards](#stacking) | [film](films/stacking.mp4) |
| [The wire in J18 that lets the base run alone](#wire-j18) | [film](films/wire-j18.mp4) |
| [Putting a program onto the module](#flash) | [film](films/flash.mp4) |
| [The base, part by part](#tour-base) | [film](films/tour-base.mp4) |
| [The expansion, part by part](#tour-expansion) | [film](films/tour-expansion.mp4) |
| [The stack](#tour-stack) | [film](films/tour-stack.mp4) |

<a id="tour-base"></a>

## The base, part by part

[![Film: The base, part by part](films/tour-base.webp)](films/tour-base.mp4)

<a id="tour-expansion"></a>

## The expansion, part by part

[![Film: The expansion, part by part](films/tour-expansion.webp)](films/tour-expansion.mp4)

<a id="tour-stack"></a>

## The stack

[![Film: The stack](films/tour-stack.webp)](films/tour-stack.mp4)

<a id="chip-small"></a>

## Small resistor or capacitor (0603, 0805)

[![Film: Small resistor or capacitor (0603, 0805)](films/chip-small.webp)](films/chip-small.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, flux, tweezers |
| Tip of the iron | Fine chisel tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. |

- [ ] Put a little solder on ONE pad.
- [ ] Put a little flux on both pads.
- [ ] Hold the part with the tweezers beside the pads.
- [ ] Melt the solder on the pad.
- [ ] Push the part into it, flat and in the middle.
- [ ] Take the iron away.
- [ ] Hold the part still for two seconds.
- [ ] Look: is it flat and straight?
- [ ] Solder the other end. Touch the pad, not the end cap of the part.
- [ ] Touch the first end once more with a little fresh solder.

**Good**

- The solder makes a hollow curve from the pad up to the end of the part.
- The part lies flat and in the middle.
- It is shiny.

**Bad**

- One end stands in the air.
- A round ball that does not touch the pad.
- A crack or a dull grey joint.
- Solder also touches the next pad.

**How to save it**

- One end is up: melt this end and push the part down with the tweezers.
- Crooked: melt both ends in turns and turn the part.
- Too much solder: hold clean braid on it, iron on top.
- A cracked capacitor: take it off and use a new one.

<a id="chip-big"></a>

## Bigger part with two ends (1206, 1210, diode, tantalum)

[![Film: Bigger part with two ends (1206, 1210, diode, tantalum)](films/chip-big.webp)](films/chip-big.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, flux, tweezers |
| Tip of the iron | Fine chisel tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. The pads need a moment longer to get hot, but not more than this. |

- [ ] Look which way round the part must lie.
- [ ] Put solder on ONE pad.
- [ ] Put flux on both pads.
- [ ] Hold the part beside the pads.
- [ ] Melt the solder and push the part into it.
- [ ] Take the iron away and hold the part still.
- [ ] Look again: is the mark on the right side?
- [ ] Wait until it is cold.
- [ ] Solder the other end.
- [ ] Touch the first end once more. Not at the tantalum capacitor `C24`: there each end gets only one touch.

**Good**

- The part lies flat.
- Both ends have a hollow curve of solder.
- The bar or the band is on the marked side.

**Bad**

- The mark is on the wrong side.
- The part stands on one end.
- The solder sits only on the part, not on the pad.

**How to save it**

- Wrong way round: put solder on both ends, heat them in turns, lift the part off.
- Then clean the pads with braid.
- A tantalum capacitor that was hot for longer than 3 s: use a fresh one.
- It does not melt: the pad is joined with a big copper area. Use the wider side of the tip and more flux.

<a id="sot-small"></a>

## Small chip with 3 to 8 legs

[![Film: Small chip with 3 to 8 legs](films/sot-small.webp)](films/sot-small.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, flux, tweezers, magnifier, wrist strap |
| Tip of the iron | Thinner tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. |

- [ ] Put on the wrist strap.
- [ ] Read the print of the chip.
- [ ] Find the dot, if the chip has one.
- [ ] Put a little solder on ONE pad at a corner.
- [ ] Put flux on all pads.
- [ ] Lay the chip on its pads.
- [ ] Melt the solder at this corner and let the chip sink.
- [ ] Look with the magnifier: every leg is on its pad.
- [ ] Solder the leg at the opposite corner.
- [ ] Solder the other legs, one after the other.
- [ ] Look for bridges.

**Good**

- Every leg stands in a small hollow curve of solder.
- You see the dark board between all legs.
- The chip lies flat.

**Bad**

- Solder joins two legs.
- A leg lies on its pad without solder.
- The chip is one leg too far to the side.

**How to save it**

- A bridge: flux, clean braid, iron on top for a moment.
- A dry leg: flux, then touch it with a little solder on the tip.
- Crooked: melt the first joint and move the chip BEFORE you solder more legs.
- Wrong chip: much solder on both sides, heat them in turns, lift it off. Clean the pads.

<a id="chip-legs"></a>

## Chip with 8 to 20 legs in two rows

[![Film: Chip with 8 to 20 legs in two rows](films/chip-legs.webp)](films/chip-legs.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, flux, tweezers, braid, magnifier, wrist strap |
| Tip of the iron | Fine chisel tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. The same leg at most 2 times. |

- [ ] Put on the wrist strap.
- [ ] Find the dot and the printed triangle.
- [ ] Put flux on all pads.
- [ ] Put a little solder on ONE pad at a corner.
- [ ] Lay the chip down, dot at the triangle.
- [ ] Melt this corner and let the chip sink.
- [ ] Look at both rows with the magnifier.
- [ ] Solder the opposite corner.
- [ ] Look again.
- [ ] Put fresh flux on one row.
- [ ] Put a little solder on the tip.
- [ ] Pull the tip slowly along the ends of the legs.
- [ ] Let the chip cool.
- [ ] Do the other row.
- [ ] Take bridges away with braid.

**Good**

- Every leg has a small hollow curve at its end.
- All legs are in the middle of their pads.
- No solder joins two legs.

**Bad**

- Solder joins two or more legs, often at the end of a row.
- Legs stand beside their pads.
- A leg moves when you push it gently with a toothpick.

**How to save it**

- A bridge: fresh flux, then pull the clean tip along the legs, outwards.
- It stays: braid.
- Crooked: only while two corners are soldered. Melt one and turn the chip.
- Turned round: hot air, or much solder on both rows. Heat a leg at most 2 times.

<a id="chip-64"></a>

## The chip with 64 legs, U1

[![Film: The chip with 64 legs, U1](films/chip-64.webp)](films/chip-64.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, much flux, braid, two tweezers, magnifier, wrist strap |
| Tip of the iron | Fine chisel tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. The same leg at most 2 times. Let the chip cool after each side. |

- [ ] Put on the wrist strap. Clip it to bare earthed metal or an ESD ground snap, never to an insulating mat.
- [ ] Clean the pads with alcohol.
- [ ] Put flux on all four rows of pads.
- [ ] Take the chip at two corners of its body, never at the legs.
- [ ] Lay it down, dot at the triangle.
- [ ] Push it with a toothpick until all four sides fit.
- [ ] Look at all four sides with the magnifier.
- [ ] Hold it down with the tweezers.
- [ ] Solder ONE leg at a corner.
- [ ] Look at all four sides again.
- [ ] Solder ONE leg at the opposite corner.
- [ ] Look at all four sides again. This is the last moment to correct it.
- [ ] Put fresh flux on side one.
- [ ] Pull the tip with a little solder along the ends of the legs.
- [ ] Let the chip cool.
- [ ] Do the other three sides in the same way.
- [ ] Take bridges away with flux and braid.
- [ ] Clean it with alcohol.
- [ ] Look at every leg from the front, with light from the side.

**Good**

- All 64 legs are in the middle of their pads.
- Each leg has a small hollow curve of solder at its end.
- You see the board between all legs.

**Bad**

- A bridge, often at the last legs of a side.
- A leg that shines but has no solder on the pad.
- A leg that is bent up or sideways.

**How to save it**

- A bridge: fresh flux, clean braid flat on it, tip on the braid, lift both together.
- A dry leg: flux, then touch it once with a clean tip.
- Crooked after ONE corner: melt it and move the chip.
- Crooked after a whole side: stop. Do not pull. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.
- Never bend a leg while it is soldered.

<a id="oscillator"></a>

## Part without legs, Y1

[![Film: Part without legs, Y1](films/oscillator.webp)](films/oscillator.mp4)

| | |
| --- | --- |
| Tools | Hot air, iron, solder wire, flux, tweezers |
| Tip of the iron | Thinner tip for the pads |
| Temperature | Your own air setting. Start at 260 °C on the practice crystals, go up in steps of 10 °C, never above 300 °C. Iron 340 °C. |
| Time | The body stands 260 °C for at most 10 s. |

- [ ] Is a plastic part close by? Cover it with heat tape. At `Y1` there is none.
- [ ] Put a thin layer of your solder wire on each of the four pads.
- [ ] Look from the side: all four are equally high and thin.
- [ ] Put flux on them.
- [ ] Lay the part down, dot at the filled triangle.
- [ ] Warm the place from a hand high for a moment.
- [ ] Go closer with the air, in small circles.
- [ ] Watch: the part sinks and moves into place by itself.
- [ ] Take the air away at once.
- [ ] Do not touch it until it is cold.
- [ ] Touch the four long pad ends with the iron, one second each.
- [ ] Second way, if you have leaded paste: a thin dot on each pad in place of the solder layer. The rest is the same.

**Good**

- The part lies flat, also seen from the side.
- You see solder at all four pad ends.
- It sits in the middle of its outline.

**Bad**

- One corner stands up: too much solder on one pad.
- It has not moved at all: the solder did not melt.
- A solder ball lies beside it.

**How to save it**

- Not melted: fresh flux and air again, only one more time.
- One corner up: heat it again and touch the top gently with the tweezers.
- It lies crooked: heat it and push it with the tweezers.
- After three times of heat: stop and use a new `Y1`. The maker allows at most 3 cycles.

<a id="through-hole"></a>

## Part with wires or pins through the board

[![Film: Part with wires or pins through the board](films/through-hole.webp)](films/through-hole.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, cutters, goggles |
| Tip of the iron | Fine chisel tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. |

- [ ] Put the part in from its side.
- [ ] Turn the board over. Hold the part with tape.
- [ ] Solder ONE pin.
- [ ] Look: does it stand straight and lie on the board?
- [ ] If not: melt this pin and press the part down.
- [ ] Solder the other pins.
- [ ] Put on the goggles.
- [ ] Cut the tails to 1.5 mm.
- [ ] Look at every joint again after you cut.

**Good**

- The solder makes a small cone around the pin.
- It fills the hole.
- The part lies on the board.

**Bad**

- A round ball on the pin: the pad was too cold.
- A ring around the pin without solder.
- The part stands crooked.

**How to save it**

- A ball: flux, heat pin and pad together, add a little solder.
- Crooked: melt one pin after the other and press.
- A pin in the wrong hole: braid, then push it out while the solder is melted. Never pull hard.

<a id="header-14"></a>

## Box header J11 with 14 pins, pin 2 pulled out

[![Film: Box header J11 with 14 pins, pin 2 pulled out](films/header-14.webp)](films/header-14.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, small pliers, cutters |
| Tip of the iron | Fine chisel tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. |

- [ ] Push the ribbon plug into the loose header once to check the fit and notch, then pull it out.
- [ ] Hold it with the opening UP and the notch to the left. Pin 1 with its triangle is at the UPPER LEFT.
- [ ] Do not turn it over while you count.
- [ ] Find pin 2: beside pin 1, in the row away from the notch.
- [ ] Mark pin 2 with the pen.
- [ ] Compare it with the picture once more.
- [ ] Pull pin 2 out from below with the pliers.
- [ ] Put the header in, notch at the printed notch.
- [ ] Turn the board over.
- [ ] Solder pin 1 and pin 14.
- [ ] Press it down while you melt one of them again.
- [ ] Solder the other pins.
- [ ] Cut the tails to 1.5 mm.

**Good**

- The notch is at the printed notch.
- 13 pins are there, pin 2 is missing.
- The plastic lies on the board.

**Bad**

- The notch looks to the other side.
- Another pin than 2 is missing.
- It stands up on one side.

**How to save it**

- Wrong side and only two pins soldered: melt them in turns and take it out.
- Wrong side and all pins soldered: do not pull. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.
- A wrong pin pulled out: do not solder this header. Take a new one.

<a id="jacks-ruler"></a>

## The jacks in one line

[![Film: The jacks in one line](films/jacks-ruler.webp)](films/jacks-ruler.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, steel ruler, heat tape (or two small clamps) |
| Tip of the iron | Fine chisel tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. |

- [ ] Put all jacks in from the top.
- [ ] Lay the ruler across all front faces.
- [ ] Tape it at both ends.
- [ ] Turn the board over.
- [ ] Solder ONE tab of each jack.
- [ ] Take the ruler off.
- [ ] Look from the front and from the side.
- [ ] Correct each crooked one now.
- [ ] Solder the other tabs and pins.

**Good**

- All fronts are in one line.
- All jacks lie on the board.
- The two side tabs have contact to nothing.

**Bad**

- One jack looks up or to the side.
- Solder runs from a tab to the middle pin.

**How to save it**

- Crooked: melt its one tab and push it against the ruler.
- A bridge to the middle pin: braid. Then measure again: it must read open.

<a id="sockets-long"></a>

## Long sockets of the base

[![Film: Long sockets of the base](films/sockets-long.webp)](films/sockets-long.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, tweezers, the gauge board |
| Tip of the iron | Fine chisel tip |
| Temperature | 350 °C |
| Time | About 3 s for each pin. |

- [ ] Put both sockets in from the top.
- [ ] Turn the board over onto the mat. It rests on the bodies of the sockets, no legs.
- [ ] Solder ONE pin at each end of each socket.
- [ ] Look from the side: the body lies flat.
- [ ] Slide the gauge board over all 36 pins.
- [ ] Bend single pins gently until it glides without force.
- [ ] Take the gauge off.
- [ ] Solder the other pins. Change from one end to the other.
- [ ] Slide the gauge over once more.

**Good**

- The gauge glides over all pins.
- The outer 6 mm of every pin is clean.
- The bodies lie flat on the board.

**Bad**

- The gauge jams.
- Solder has run up a pin.
- A pin was cut.

**How to save it**

- It jams: find the bent pin with the ruler. Bend it back a little at a time.
- Solder on a pin: clean braid and flux, then alcohol.
- A cut pin: the socket is lost. Take a new one.

<a id="sockets-short"></a>

## Short sockets of the expansion

[![Film: Short sockets of the expansion](films/sockets-short.webp)](films/sockets-short.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, flux, soft foam, the finished base |
| Tip of the iron | Fine chisel tip |
| Temperature | 350 °C |
| Time | About 3 s for each pin. |

- [ ] Put both sockets in from the top.
- [ ] Solder ONE pin at each end of each socket. Stop there.
- [ ] Join the base and the expansion as in the technique "stacking".
- [ ] Turn the stack over onto soft foam.
- [ ] Melt the four joints again, one after the other.
- [ ] Solder the other pins. Change from one end to the other.
- [ ] Let it cool.
- [ ] Separate the boards.
- [ ] Clean the joints.

**Good**

- Both bodies lie flat.
- The boards join and separate without a hard place.
- 36 joints without a bridge.

**Bad**

- A socket stands more than 0.3 mm above the board.
- Solder has run into a socket.

**How to save it**

- It stands up: melt the end joint while you press the body.
- Solder inside a socket: stop. Do not push the base in. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.

<a id="legs"></a>

## The board on legs, underside up

[![Film: The board on legs, underside up](films/legs.webp)](films/legs.mp4)

| | |
| --- | --- |
| Tools | Four spacers 12 mm, four feet 10 mm, four washers, four nuts, spanner |

- [ ] Screw the stud of each 10 mm foot into a 12 mm spacer.
- [ ] Put the studs of the four 12 mm spacers through the corner holes from the TOP side.
- [ ] Put a washer and a nut on each stud, from the underside.
- [ ] Turn the board over.
- [ ] Press gently on each corner.

**Good**

- The board stands on four legs and does not rock.
- Nothing of the top side touches the table.

**Bad**

- The board rocks.
- The fuse or a jack touches the table.

**How to save it**

- It rocks: turn the shorter leg tight.
- Something touches: are all four feet on?

<a id="measure"></a>

## Measuring without power

[![Film: Measuring without power](films/measure.webp)](films/measure.mp4)

| | |
| --- | --- |
| Tools | Multimeter, two thin tips |
| Time | Wait until the number is steady. |

- [ ] Take every supply and every cable away.
- [ ] Set the meter to resistance.
- [ ] Join the tips: it must show below 1 ohm.
- [ ] Hold red and black on the two points of the picture.
- [ ] Press the tips into the solder, not onto the part.
- [ ] Do not touch the metal of BOTH tips with your fingers.
- [ ] Wait.
- [ ] Write the number into your record ([record/readings.csv](record/readings.csv) or printed sheet).
- [ ] A resistance reading too low: swap red and black. The higher reading counts. For diode tests, keep red and black as shown.

**Good**

- The number is steady and inside the limits.
- It is the same when you measure again.

**Bad**

- The number jumps.
- It creeps upwards for a long time.
- It is far below the limit.

**How to save it**

- It jumps: press harder, scratch a little through the flux.
- It creeps: a capacitor charges. Wait longer.
- Too low both ways: look for a bridge at the parts of the last stage.

<a id="lead-plug"></a>

## EEG lead without a crimping tool

[![Film: EEG lead without a crimping tool](films/lead-plug.webp)](films/lead-plug.mp4)

| | |
| --- | --- |
| Tools | Cutters, iron, red sleeve, multimeter |
| Tip of the iron | Fine chisel tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. |

- [ ] Cut the ready-made wire in the middle.
- [ ] Each half has one metal contact at its end.
- [ ] Put red sleeve on the half for plus, at both ends.
- [ ] Turn the plug so that you see the number 1.
- [ ] Push the red contact into cavity 1 until it clicks.
- [ ] Push the other one into cavity 2.
- [ ] Pull gently at both wires.
- [ ] Put a red 4 mm plug on the red wire.
- [ ] Put a black 4 mm plug on the other wire.
- [ ] Measure both wires.

**Good**

- Each wire reads below 1 ohm from end to end.
- The two wires are open to each other.
- No contact comes out when you pull gently.

**Bad**

- The contacts are exchanged.
- A contact slides out.

**How to save it**

- Exchanged: press the small metal tongue with a needle and pull the contact out. Put it in again.
- It slides out: bend the metal tongue up a little.

<a id="carrier-links"></a>

## Wires on the solder side of the carrier

[![Film: Wires on the solder side of the carrier](films/carrier-links.webp)](films/carrier-links.mp4)

| | |
| --- | --- |
| Tools | Iron, solder wire, cutters, tweezers, stiff wires |
| Tip of the iron | Fine chisel tip |
| Temperature | 340 °C |
| Time | At most 3 s for each touch. |

- [ ] Read the holes of the link in the picture. Some links have more than two.
- [ ] Remember: seen from the solder side, left and right are exchanged.
- [ ] Take the colour that the step names.
- [ ] Cut the wire to the length plus a little.
- [ ] Take off the insulation at both ends.
- [ ] Solder one end to its pad.
- [ ] Lead the wire flat along the board.
- [ ] Solder the other end.
- [ ] Bare wire: solder it also at every hole that the step names on its way.
- [ ] Pull gently at the wire.
- [ ] Mark the link off in your copy or printout.

**Good**

- The wire lies flat.
- An insulated wire is bare only at its two ends.
- It holds when you pull gently.

**Bad**

- Bare wire touches a joint that the step does not name.
- The wire goes to the next row.

**How to save it**

- Wrong hole: melt the end and lift it off. Do it again with a new wire.
- A bare place: put sleeve over it, or use a new wire.

<a id="stacking"></a>

## Joining and separating the two boards

[![Film: Joining and separating the two boards](films/stacking.webp)](films/stacking.mp4)

| | |
| --- | --- |
| Tools | Four spacers, four feet, nuts, two erasers, caliper |

- [ ] Take all cables off. Take the wire out of `J18`.
- [ ] Put the feet below the expansion and the spacers on top.
- [ ] Hold the base above it. Lower it straight.
- [ ] Stop when the four studs are in the holes.
- [ ] Look along both rows. Every pin is over its hole.
- [ ] Lift the stack. Hold an eraser under `J18` of the expansion.
- [ ] Squeeze `J18` a few millimetres at one end, then at the other.
- [ ] Do the same at `J19`.
- [ ] Go on in turns until the base lies on all four spacers.
- [ ] Put on the washers and the nuts, hand tight.
- [ ] Measure the gap at four places.
- [ ] To separate: nuts off. Lift beside `J18` and `J19` in turns, about 1 mm at a time.

**Good**

- The gap is 11.46 to 12.34 mm at all four places.
- No pin is beside its hole.

**Bad**

- One place feels hard.
- The gap is different at one end.
- A pin sticks out at the side.

**How to save it**

- Hard: stop. Lift the base off. Find the bent pin with the gauge board.
- Gap wrong: separate the boards. Never pull them together with the nuts.

<a id="wire-j18"></a>

## The wire in J18 that lets the base run alone

[![Film: The wire in J18 that lets the base run alone](films/wire-j18.webp)](films/wire-j18.mp4)

| | |
| --- | --- |
| Tools | One jumper wire with a pin at each end, a red paper flag |

- [ ] Switch both supplies off.
- [ ] Hold the board with the text upright.
- [ ] Find hole 1 of `J18`: left end, upper row.
- [ ] Count the upper row: 1, 3, 5. Put one end into hole 5.
- [ ] Count the lower row: 2, 4, 6, 8. Put the other end into hole 8.
- [ ] Tie the red flag to it.
- [ ] Take the readings of the step: three from below, the fourth on the top side.
- [ ] Before stacking: pull it out and put it away.

**Good**

- The third hole of the upper row and the fourth hole of the lower row are used.
- All four readings are GOOD.

**Bad**

- One end is in hole 1 or 2. These carry the supply.
- The wire is still in when you stack.

**How to save it**

- Wrong hole: no power. Pull it out and count again.
- Forgotten in the stack: supplies off, pull it out from the top of the base.

<a id="flash"></a>

## Putting a program onto the module

[![Film: Putting a program onto the module](films/flash.webp)](films/flash.mp4)

| | |
| --- | --- |
| Tools | Bare module, USB-C cable with data, laptop |
| Time | About one minute. |

- [ ] Switch both supplies off.
- [ ] Pull the module out of the carrier.
- [ ] Lay it on the mat. Nothing else touches it.
- [ ] Way A: double-click `FLASH.bat`. Way B: type the commands of the page [Programs for the module](program-the-module.md).
- [ ] Plug the USB cable into the module.
- [ ] Follow the window until it says GOOD.
- [ ] Unplug USB before you bring the module back.

**Good**

- The last lines say that the module has the new program and passed its self test.

**Bad**

- The window does not find the module.
- The window says PROBLEM.

**How to save it**

- Not found: hold BOOT, plug the cable in, let BOOT go.
- Still not found: another cable.
- Way A, PROBLEM: do the line WHAT TO DO below it. Start `FLASH.bat` again. You cannot break the module like this.
