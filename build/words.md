# Words

[All pages](README.md)

| Word | What it means |
| --- | --- |
| AC coupling | A setting of the scope that hides the steady DC voltage and shows only changes. Do not use it in this guide. |
| adapter | A small board that gives a tiny part three normal pins. |
| ADC | The part inside `U1` that turns a voltage into a number. |
| ADS1299-6 | The big chip `U1`. It measures six channels very exactly. |
| analog | A signal that can have any value, not only on and off. |
| arm the scope | Press SINGLE. From then on the scope waits for one event and draws one picture. |
| AVDD | The 5 V supply of the analog side of `U1`. Test point `TP5`. |
| AWG | A number for the thickness of a wire. A bigger number means a thinner wire. |
| bandwidth limit | A filter setting on a scope that hides fast peaks. Keep it off in this guide. |
| bare module | The ESP32-S3-Zero alone, out of the carrier. |
| base | The upper board of the stack. It can also work alone with six channels. |
| bench supply | A supply for the table with a voltage you can set and a current limit. |
| BIAS | An output that holds the middle voltage of the source steady. It makes the 50 Hz hum smaller. |
| bit | The smallest piece of data: 0 or 1. |
| BNC | The round plug of a scope. You push it on and turn it until it holds. |
| box header | A connector with pins and a plastic wall around them. |
| braid | Copper braid. It sucks up solder. |
| bridge | Solder that joins two places by mistake. In Test B you make one on purpose. |
| buffer | A chip that passes a signal on and keeps two sides apart. |
| C0G | A steady kind of ceramic capacitor whose value barely changes with voltage or heat. |
| calculated | Nobody has measured this number. It comes from a calculation. |
| caliper | A tool that measures lengths to a hundredth of a millimetre. |
| capacitance | The size of a capacitor. Most meters can measure it. |
| capacitor | A part that stores a little charge. Its value is in pF, nF or uF. |
| carrier | The perfboard that holds the module and makes its 5 V. |
| cavity | One of the two chambers in the plug for the supply. |
| channel | One input for one electrode, or one line of the scope. |
| chip | A black part with many legs and a circuit inside. |
| chip select (CS) | The line that says to a chip: now I talk to you. It is low when the chip is asked. |
| clock | A signal that goes up and down at a steady speed. All chips work in its rhythm. |
| COM port | The name that Windows gives to a module on USB, for example COM5. |
| continuity test | A test if two points are joined. Many meters beep. |
| controller | The computer on the module. It gives the commands to the board. |
| crimping | Pressing a metal contact onto a wire with a special tool. You do not need it here. |
| crystal | A part that makes a clock. Here the word also stands for the two practice parts. |
| CS1, CS2 | Chip select of the base (`CS1`, at `RH5`) and of the expansion (`CS2`, at `RH11`). Low means the module talks to that chip. |
| current | How much electricity flows. It is measured in mA. |
| current limit | The most current that the supply gives. You set it before you connect a board. |
| cursors | Two lines on the picture of the scope that you move. It shows the time between them. |
| dB | A way to say how much smaller something is. 20 dB less means ten times smaller. |
| DC coupling | A setting of the scope. It shows the true voltage, not only the changes. |
| diode | A part that lets current through in one direction only. The cathode bar marks the side where it comes out. |
| diode test | A setting of the meter for diodes. It shows a number in one direction and open in the other. |
| divider | Two resistors in a row that make a smaller voltage. |
| docked | The module sits in the carrier. |
| doctor | A command of the PC program. It looks for faults and says what to do. |
| DRDY | A signal of `U1`: a new value is ready. |
| dummy source | A box with resistors that takes the place of the body. |
| DVDD | The 3.3 V supply of all digital chips. Test point `TP6`. |
| edge | The moment when a signal goes up or down. Also the side of a board. |
| EEG | The recording of very small voltages from the head. |
| electrode | The small cup at the end of a lead. In these pages it only touches the dummy source. |
| expansion | The lower board of the stack. It adds six channels. |
| EXT TRIG | A third input on many scopes. It triggers the picture from the pulse line while both probes stay free. |
| fault | Something is wrong. The program gives each fault a number. |
| FLASH | Writing a program onto the module. |
| float | The output of a supply has no connection to earth. |
| flux | A liquid or gel that lets solder flow well. |
| frequency | How many waves come in one second. |
| gate | A step that stays closed until a test has passed. Also one leg of a transistor. |
| gauge board | An empty board that you slide over the long pins, to see if they are straight. |
| GND | Ground, 0 V. All voltages are measured against it. |
| GPIO | A pin of the module that the program can switch. |
| host supply | The second supply. It feeds the carrier with the module. |
| Hz, MHz | How many times per second something happens. 1 MHz is a million times. |
| IF_EN | A signal of the module: it switches the buffers of the board on. |
| infinite persistence | A setting of the scope: all old lines stay on the screen. |
| interrupter | The tool that switches the supply off for an exact short time. |
| isolation | No electrical way from the mains to a person. These boards do not have it. |
| jack | The socket for an electrode lead. |
| jumper wire | A ready-made wire with a pin or a socket at each end. |
| Kapton | The name of a yellow tape that stands heat. |
| kohm, Mohm | 1 kohm is 1000 ohm. 1 Mohm is 1,000,000 ohm. |
| lead | A cable with a plug. The metal lead in solder is written the same way and is poisonous. |
| load | A resistor that draws current, so that a supply has work to do. |
| logic | Chips that know only two levels: high and low. |
| low, high | Low is near 0 V. High is near 3.3 V. |
| magnifier | A lens to see small things. |
| mains earth | The protective earth contact of the wall socket and of the green terminal on a bench supply. |
| Math (scope) | A setting on a scope that adds or subtracts two channels, for example probe 1 minus probe 2. |
| mirrored | Seen from the other side, left and right are exchanged. |
| module | The ESP32-S3-Zero. |
| MOSFET | A transistor that works as an electronic switch. N-channel and P-channel are two kinds. |
| ms, us, ns | 1 ms is a thousandth of a second. 1 us is a millionth. 1 ns is a thousand times shorter. |
| multimeter | The instrument for voltage, resistance and current. Also called meter. |
| network | Here: the Wi-Fi of the module. |
| no-clean | Flux that may stay on the board. We clean it anyway. |
| notch | A small cut in the plastic. It shows which way round. |
| offset (generator) | How far the middle of a wave lies above 0 V. Offset 0 V: the wave goes equally far up and down. |
| ohm | The unit of resistance. |
| OL | "Over limit". The meter shows it when nothing is connected. |
| oscillator | A part that makes a clock by itself. Here `Y1`. |
| overshoot | A voltage jumps a little above its goal before it comes to rest. |
| pad | A small copper area on the board where a leg is soldered. |
| parallel | Two parts beside each other, joined at both ends. |
| peak | The highest point of a short jump of the voltage. |
| peak detect | A setting of the scope that also shows very short peaks. |
| peak to peak | From the lowest to the highest point of a signal. |
| perfboard | A board full of holes with copper rings. |
| petrol | The liquid for cars. It leaves dirt and can burn. |
| pF, nF, uF | Units for capacitors. 1 uF is 1000 nF. 1 nF is 1000 pF. |
| PG | Print on the board, "power good". Test point `TP8`. |
| PLA, PETG | Two kinds of plastic for 3D printers. |
| probe | The pen at the end of a lead of the meter or the scope. |
| pull-up | A resistor that holds a line high as long as nobody pulls it low. |
| pulse | A signal that changes for a short time and comes back. |
| pulse source | The module with another program. It makes exact pulses for Test A. |
| rail | A supply line on the board: 5 V or 3.3 V. |
| ramp | A voltage that rises slowly. |
| reference | An exact voltage. Other voltages are compared with it. |
| register | A small store in a chip for one setting. |
| regulator | A chip that makes a steady voltage from a higher one. |
| remaining error | How far the result can still be wrong after the zero check. If this is unknown, stop. |
| resistance | How strongly something holds back the current. |
| resistor | A part with a fixed resistance. |
| ribbon | A flat cable with 14 wires. |
| ring | A signal swings after a step. Also a round piece of copper. |
| rms | A kind of average for noise. |
| RUN_OK | The signal of the board: I am ready. |
| S (star point) | The one point in the dummy source where all leads meet. |
| sample | One measured value. The board takes 250 of them per second. |
| scope | Short for oscilloscope. It draws a voltage over time. |
| short | Two points are joined that must not be joined. |
| shunt | The small cap that joins two pins. |
| signed peak | The highest value with its plus or minus sign. Keep that sign in the record. |
| simulator | A program that acts like the board. It is for practice only. |
| sine | A smooth, round wave. |
| single shot | Trigger mode SINGLE: the scope waits for one event, draws one picture, and stops. |
| sleeve | A thin tube of plastic over a wire. Shrink sleeve gets tight when it is warm. |
| slot code | A number that says which board answers: 01 is the base, 10 is the expansion. |
| SOT | A small plastic chip case with three to six legs, such as SOT-23. |
| spacer | A metal hex pillar with a threaded stud and hole. Used as feet and to hold the two boards 12 mm apart. |
| SPI | The four lines on which the module and `U1` talk. |
| square wave | A signal that jumps between two levels. |
| stack | Both boards on top of each other. |
| stub | The short rest of a cut pin. |
| stud | The threaded pin at the end of a spacer. |
| subtract | Take one number away from another. |
| swap | Exchange two things. |
| sweep | The same test many times, each time with a slightly different time. |
| t0 | The time from the start of an interruption to the moment when `U23` switches off. |
| tail | The end of a pin that sticks out below the board. |
| tantalum | The kind of capacitor of `C24`. It has a plus side. |
| tin | Put a thin layer of solder on something. |
| transistor | A small electronic switch with three legs. |
| trigger | The event at which the scope starts to draw. In the mode AUTO it also draws without it, in NORMAL it waits. |
| ultrasonic bath | A machine that cleans with sound. It destroys `Y1`. |
| unpowered | Without any supply. |
| USB guard | The printed wall around the module. It keeps a USB plug away while the module is docked. |
| VBAT | The supply line that comes from the lead, 8 to 9 V. It is at `SW1` pin 2. |
| venv | A small private Python folder made by `SETUP.bat` so the PC program has its own packages. |
| vise | A tool on the table that holds a board. |
| voltage | The pressure of electricity, in volts. |
| watcher | A chip that looks at the supplies and stops the board if one is wrong. |
| wrist strap | A band for your wrist with a built-in safety resistor. Clip it to bare earthed metal or an ESD ground snap, never to an insulating mat. |
| XHP-2 | The white two-pin plug at the board end of the EEG supply lead. It fits `J12`. |
| Zener diode | A diode that opens at a fixed voltage. Here it protects the module. |
