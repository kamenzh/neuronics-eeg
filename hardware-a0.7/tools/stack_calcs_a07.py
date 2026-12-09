"""Reproducible numbers for docs/A0_7_STACK_ARCHITECTURE.md (stackable ADS1299-6 modules).

Run with any Python 3 (no packages):  python hardware-a0.7/tools/stack_calcs_a07.py
Every input is listed at the top with its source. Results are [calc] evidence; nothing here
is a measurement. Change an input, re-run, and update the architecture record.
"""
import math

# ---- Inputs and their sources -----------------------------------------------------------
F_MAINS = 50.0                      # Hz, Bulgaria
RS = 200e3                          # ohm, 2 x 100 k per contact path (A0.5/A0.6 input network)
C_FILT = 470e-12                    # F, per recording node (A0.5/A0.6)
C_PIN = 20e-12                      # F, ADS1299 input capacitance, typical only [DS SBAS499C p.9]
C_PIN_SPREAD = 5e-12                # F, assumed per-pin deviation (A0.6 review b used 15/25 pF)
C_STRAY_CH = 3.4e-12                # F, mean EEG-net stray on A0.6 as routed [A0.6 routing record]
PINS_PER_MODULE = 6                 # INxN pins per ADS1299-6 joined to the module's REF node
R_MOD = 10e3                        # ohm, per-module resistor from the REF_BUF bus to the module REF node
C_MOD = 470e-12                     # F, per-module REF node capacitor (same C0G part as the channels)
C_STRAY_MOD = 5e-12                 # F, module REF node copper [assume; recompute after routing]
C_BUF_IN = 13e-12                   # F, OPA376 common-mode input capacitance [DS SBOS406G 6.7]
C_STRAY_REF_BASE = 5e-12            # F, base REF node copper [assume; recompute after routing]
R_ISO = 100.0                       # ohm, R96 from U11 OUT to the REF_BUF bus (record section 6.2)
C_BUS = (30e-12, 50e-12)            # F, REF_BUF copper through a 3-module stack [assume; recompute after routing]
IB_ADS = 300e-12                    # A, ADS1299 input bias current, typical at 25 C [DS SBAS499C p.9]
IB_BUF_MAX_25C = 10e-12             # A, OPA376 input bias current, max at 25 C [DS SBOS406G p.8]
CMRR_BUF_DB = (76.0, 90.0)          # dB, OPA376 CMRR min / typ for VCM < (V+) - 1.3 V [DS SBOS406G p.8]
Z_IN_ADS = 1e9                      # ohm, ADS1299 DC input impedance, typical only, per pin [DS SBAS499C p.9]
EN_BUF = 7.5e-9                     # V/rtHz, OPA376 at 1 kHz [DS SBOS406G 6.7]
EN_BUF_PP_01_10 = 0.8e-6            # Vpp, OPA376 0.1-10 Hz [DS SBOS406G 6.7]
IN_BUF = 2e-15                      # A/rtHz, OPA376 [DS SBOS406G 6.7]
K_BOLTZ_T = 1.380649e-23 * 300      # J at 300 K
VFAULT = 10.2                       # V, highest pack voltage used by the injection rule
R_BIAS_PATH = 978e3                 # ohm, R21 + R22 at -2 % (A0.6 D3)
R_PATH_LOW = 196e3                  # ohm, one contact path at -2 % (A0.6 D3)
R_BLEED_HIGH = 509.0                # ohm, 499 ohm bleed at +2 % (A0.6 D3)
AVDD_LIMIT = 0.3                    # V, TPS7A24 VOUT <= VIN + 0.3 V with VIN = 0 [DS TPS7A24]
ADC_AVDD_MA = (5.57, 6.1)           # mA typ, max-ish per ADS1299-6 [DS p.11; A0.6 D2 scaling]
BLEED_MA = 5.05 / 494.0 * 1e3       # mA per 499 ohm bleed at 5.05 V and -1 % resistance
DVDD_BASE_MA = (10.0, 16.0)         # mA typ, worst on the base: Y1, R51, buffers, pulls (A0.6 D2)
DVDD_PER_MODULE_MA = 0.7 + 0.6      # mA per module: ADS1299-6 DVDD 0.66 [DS p.11] + up to two
                                    # 1 k / 10 k slot straps at 0.3 mA each (section 5 of the record)
PG_MA = 0.01                        # mA, TPS3808 IDD 5 uA max at 3.3 V plus SENSE 1.7 uA [SBVS050N 6.5]
PTC_HOLD = {                        # A at 23 / 40 / 50 C [Bourns MF-MSMF datasheet p.9, derating table]
    'MF-MSMF014': (0.14, 0.12, 0.10),
    'MF-MSMF020': (0.20, 0.17, 0.15),       # flagged "not recommended for new designs" [DS p.1]
    'MF-MSMF020/33X': (0.20, 0.17, 0.15),   # chosen in M1 (C-01): 33 V, R1max 5.0 ohm [DS p.1]
}
PTC_R1MAX = 5.0                     # ohm, MF-MSMF020/33X one hour after trip [Bourns MF-MSMF p.1]
SS14_VF = 0.45                      # V at 0.1 A, assumed (A0.6 D2)
BAT54_VF_1MA = 0.32                 # V max at 1 mA, 25 C [DS Nexperia BAT54 series rev 5, Table 7]
R86_PULLUP = 47e3                   # ohm, module CS pull-up to DVDD (M1 change C-05; was 100 k)
R_CS_PULLDOWN = 2.7e3               # ohm, base CS1-CS3 bus pull-downs (M1 change C-05; was 10 k)
I_DIG_LEAK = 10e-6                  # A, ADS1299 digital input current, max [DS SBAS499C p.10]
DVDD_MIN, DVDD_MAX = 3.3 * (1 - 0.0125 - 0.0025 - 0.005), 3.3 * 1.02   # TPS7A2433 worst case [DS TPS7A24]
STANDOFF = 12.0                     # mm, M3 hex standoff between boards: the spacing datum (M1 change C-04)
FOOT = 10.0                         # mm, M3 hex standoffs used as feet under the bottom board (C-04)
NUT_SPACER = 2.4                    # mm, M3 nut used as the jig spacer (section 3.5 of the record)
BITS_PER_DEVICE = 24 + 6 * 24       # 168 bits, ADS1299-6 RDATAC frame (A0.6 A3, bench-confirmed later)
PER_DEVICE_OVERHEAD_S = 5e-6        # CS setup/hold the A0.5 driver inserts (3 us + 2 us)
ESQ = {                             # Samtec ESQ lead styles, catalog F-226 rev 16JUN26: (tail A, body B) mm
    '-13': (7.36, 11.05),
    '-14': (12.19, 11.05),
}
ESQ_INSERTION = (3.68, 6.35)        # mm, ESQ insertion depth range [Samtec F-226]
PCB_T = 1.6                         # mm
JACK_H = 6.4                        # mm, P1 36619 body height above the PCB [P1 drawing 36619-50 rev H]
JACK_PIN_BELOW_BODY = 4.0           # mm, pin length below the body [same drawing]
PLUG_GRIP_MAX = 9.6                 # mm, assumed widest touchproof plug grip (A0.6 C5, unverified)
BIAS_GAIN_PER_INPUT = 1e6 / 220e3   # A0.6 C3: R20 1 Mohm over the 220 kohm internal summing path


def db(x):
    return 20 * math.log10(x)


def section(title):
    print('\n' + title)
    print('-' * len(title))


w = 2 * math.pi * F_MAINS
c_node = C_FILT + C_PIN + C_STRAY_CH

section('1a. Buffered REF (chosen): base REF chain identical to a channel, then a buffer [calc]')
tau_ch = RS * c_node
tau_mod = R_MOD * (C_MOD + PINS_PER_MODULE * C_PIN + C_STRAY_MOD)
c_ref_node = c_node - tau_mod / RS
c9_c15 = c_ref_node - C_BUF_IN - C_STRAY_REF_BASE
print(f'channel: 200 k into {c_node * 1e12:.1f} pF, tau {tau_ch * 1e6:.2f} us')
print(f'module REF node: R_MOD {R_MOD / 1e3:.0f} k into C_MOD {C_MOD * 1e12:.0f} pF + 6 pins + '
      f'{C_STRAY_MOD * 1e12:.0f} pF stray, tau {tau_mod * 1e6:.2f} us (same on every module, any N)')
print(f'base REF node must be {c_ref_node * 1e12:.1f} pF so the two delays add up to the channel: '
      f'C9 + C15 = {c9_c15 * 1e12:.1f} pF after {C_BUF_IN * 1e12:.0f} pF buffer input and '
      f'{C_STRAY_REF_BASE * 1e12:.0f} pF stray (start C9 430 pF C0G 1 % + C15 trim)')
print('The REF electrode now drives exactly one channel-like load: its loading term is zero for any N '
      '(R96 adds its own small N-dependent term, below)')
for label, dtau in (('module pin spread, 6 x 5 pF coherent', R_MOD * 6 * C_PIN_SPREAD),
                    ('C_MOD 1 % tolerance', R_MOD * 0.01 * C_MOD),
                    ('C9 1 % tolerance', RS * 0.01 * 430e-12),
                    ('channel pin spread, 5 pF on one INxP', RS * C_PIN_SPREAD)):
    k = w * dtau
    print(f'  residual, {label}: {k:.1e} ({db(k):.0f} dB)')
print('  OPA376 open-loop gain >= 120 dB: buffer gain error <= 1e-6 (-120 dB) [DS SBOS406G 6.7]')
print('  The 5 pF pin spread is an assumption: TI gives the 20 pF input capacitance as typical only')
# R96 carries the 50 Hz charging current of every module's REF network, so its delay grows with N
# (Elmore sum: R96 times all capacitance downstream of it). Added in M1 for review finding B-01.
tau_mod_c = C_MOD + PINS_PER_MODULE * C_PIN + C_STRAY_MOD
r96_terms = {}
for n in (1, 2, 3):
    lo, hi = (R_ISO * (cb + n * tau_mod_c) for cb in C_BUS)
    r96_terms[n] = (lo, hi)
    print(f'  R96 {R_ISO:.0f} ohm term, N={n}: {lo * 1e6:.3f}-{hi * 1e6:.3f} us '
          f'({db(w * hi):.0f} dB at the high end) with {C_BUS[0] * 1e12:.0f}-{C_BUS[1] * 1e12:.0f} pF bus copper')
d13 = r96_terms[3][1] - r96_terms[1][0]
print(f'  R96 term change from N=1 to N=3: <= {d13 * 1e6:.3f} us ({db(w * d13):.0f} dB) if C15 is nulled at N=1 '
      '-> the REF match is nominal, not exact, and stays below -85 dB without a re-trim')
tau_base = tau_ch - tau_mod
k2 = w * w * tau_base * tau_mod
print(f'  Second-order term of the two cascaded poles: w^2 x {tau_base * 1e6:.2f} us x {tau_mod * 1e6:.2f} us = '
      f'{k2:.1e} ({db(k2):.0f} dB), in phase, not trimmable by C15 (review S-03)')
k_cmrr = [10 ** (-d / 20) for d in CMRR_BUF_DB]
print(f'  OPA376 CMRR {CMRR_BUF_DB[0]:.0f} dB min, {CMRR_BUF_DB[1]:.0f} dB typ: {k_cmrr[0]:.1e} to {k_cmrr[1]:.1e} '
      f'({-CMRR_BUF_DB[0]:.0f} to {-CMRR_BUF_DB[1]:.0f} dB), in phase; the AOL term above is only the gain error')
k_zp = RS / Z_IN_ADS
k_zn = R_MOD / (Z_IN_ADS / PINS_PER_MODULE)
k_z6 = RS / (Z_IN_ADS / (2 * PINS_PER_MODULE))
print(f'  ADC input impedance {Z_IN_ADS / 1e9:.0f} G typical: P path {k_zp:.1e}, N path {k_zn:.1e}, net '
      f'{k_zp - k_zn:.1e} ({db(k_zp - k_zn):.0f} dB), in phase (A0.6, 12 pins on 200 k: {k_z6:.1e}, '
      f'{db(k_z6 - k_zp):.0f} dB)')
k_inph = k2 + k_cmrr[0] + (k_zp - k_zn)
print(f'  Untrimmable in-phase terms added at their worst: {k_inph:.1e} ({db(k_inph):.0f} dB), better than the '
      '60 dB goal and than A0.5/A0.6')

section('1b. Unbuffered alternatives, for comparison [calc]')
print(f'channel node {c_node * 1e12:.1f} pF through {RS / 1e3:.0f} kohm; w*R*C = {w * RS * c_node:.4f}')
print('Per-module passive REF networks fed by a raw REF bus (first proposal): '
      'extra term (N-1) * Ze_ref * w * C, common to all channels')
for ze in (5e3, 10e3, 20e3):
    row = []
    for n in (1, 2, 3):
        k = (n - 1) * ze * w * c_node
        row.append('N=%d: %s' % (n, 'none' if k == 0 else f'{k:.2e} ({db(k):.0f} dB)'))
    print(f'  Ze_ref {ze / 1e3:>4.0f} kohm  ' + '   '.join(row))
spread = RS * w * (PINS_PER_MODULE - 1) * C_PIN_SPREAD
print(f'Per-module pin-capacitance spread, untrimmed: 5 x {C_PIN_SPREAD * 1e12:.0f} pF on the REF node '
      f'-> {spread:.2e} ({db(spread):.0f} dB), common to that module\'s 6 channels')
print('Electrode mismatch term, present in every topology: |Ze_ch - Ze_ref| * w * C')
for dz in (2e3, 5e3, 10e3):
    k = dz * w * c_node
    print(f'  mismatch {dz / 1e3:.0f} kohm -> {k:.2e} ({db(k):.0f} dB)')
print('Shared filtered REF across modules (A0.6 style), capacitor needed on the base for a match:')
for n in (1, 2, 3, 4):
    stray_ref = (10 + 8 * (n - 1)) * 1e-12      # assumed: 10 pF on the base + 8 pF per extra module
    c9 = c_node - n * PINS_PER_MODULE * C_PIN - stray_ref
    print(f'  N={n}: REF pins {n * PINS_PER_MODULE * C_PIN * 1e12:.0f} pF, stray ~{stray_ref * 1e12:.0f} pF '
          f'-> C9 = {c9 * 1e12:.0f} pF' + ('  (impossible)' if c9 < 0 else '') +
          f'; pin-spread uncertainty {n * PINS_PER_MODULE * C_PIN_SPREAD * 1e12:.0f} pF')
c9_module = c_node - PINS_PER_MODULE * C_PIN - 6e-12
print(f'Per-module REF node: C9 + C15 = {c9_module * 1e12:.0f} pF with ~6 pF local stray '
      f'(start 360 pF C0G 1 % + C15 trim position)')

section('1c. DC offset on the module REF node, estimate [calc]')
v_ads = PINS_PER_MODULE * IB_ADS * R_MOD
v_buf = IB_BUF_MAX_25C * RS
print(f'  6 INxN bias currents x R_MOD: 6 x {IB_ADS * 1e12:.0f} pA x {R_MOD / 1e3:.0f} k = {v_ads * 1e6:.0f} uV '
      '(TI gives 300 pA as typical at 25 C, not a limit)')
print(f'  OPA376 input bias x 200 k: {IB_BUF_MAX_25C * 1e12:.0f} pA max at 25 C -> {v_buf * 1e6:.0f} uV '
      '(no limit over temperature; TI gives a typical curve)')
print(f'  Sum {(v_ads + v_buf) * 1e6:.0f} uV. Not counted: BAV199 leakage on REF_FILTERED (3 pA typical; '
      'the 5 nA maximum is specified at 75 V, not at the 2.5 V the diodes see). The channel nodes carry '
      'the same clamps, so much of it is common. Measure on the bench; DC offset is removed in software')

section('2. Power-off injection bound per module, 2 x 499 ohm bleeds [calc, A0.6 D3 method]')
print('  Expansions have 6 contact paths (REF arrives buffered through 10 k); the base has 6 + REF + BIAS')
print(f'  Base powered, expansion AVDD dead: REF_BUF at mid-supply into its 6 INxN pins through 10 k '
      f'-> {2.5 / R_MOD * 1e3:.2f} mA (ADS1299 limit 10 mA), its AVDD rises to '
      f'{2.5 / R_MOD * R_BLEED_HIGH / 2:.3f} V')
for name, paths, bias in (('expansion', 6, False), ('base', 7, True)):
    g = paths / R_PATH_LOW + (1 / R_BIAS_PATH if bias else 0.0)
    for label, b in (('both bleeds', 2 / R_BLEED_HIGH), ('one bleed open', 1 / R_BLEED_HIGH)):
        v = VFAULT * g / (g + b)
        print(f'  {name:9s} {paths} paths{" + BIAS" if bias else ""}: G = {g * 1e6:.1f} uS, {label}: '
              f'AVDD = {v:.3f} V ({"pass" if v < AVDD_LIMIT else "FAIL"})')
    g2 = g + 1 / (R_PATH_LOW / 2) - 1 / R_PATH_LOW
    v2 = VFAULT * g2 / (g2 + 1 / R_BLEED_HIGH)
    print(f'  {name:9s} double fault (one 100 k shorted + one bleed open): AVDD = {v2:.3f} V '
          f'({"pass" if v2 < AVDD_LIMIT else "FAIL"})')

section('3. Battery current and fuse margin [calc]')
for n in (1, 2, 3):
    for label, i in (('typ', 0), ('worst', 1)):
        avdd = n * (ADC_AVDD_MA[i] + 2 * BLEED_MA + PG_MA) + 1.0 + 0.95  # base: bias amp < 1 mA,
        # OPA376 REF buffer 0.95 mA max [DS SBOS406G 6.7]
        dvdd = DVDD_BASE_MA[i] + 3 * 3.3 / R_CS_PULLDOWN * 1e3 + n * DVDD_PER_MODULE_MA  # + 3 CS lines held high
        tot = avdd + dvdd
        marg = '  '.join(f'{p} {tot / 1e3 / h[1] * 100:.0f} % of 40 C hold' for p, h in PTC_HOLD.items())
        print(f'  N={n} {label:5s}: AVDD {avdd:5.1f} mA + DVDD {dvdd:4.1f} mA = {tot:5.1f} mA   {marg}')

section('4. SPI read time per conversion, cascaded mode [calc]')
for f in (1e6, 2e6, 4e6):
    parts = []
    for n in (1, 2, 3):
        t = n * (BITS_PER_DEVICE / f + PER_DEVICE_OVERHEAD_S)
        parts.append(f'N={n} {t * 1e6:4.0f} us ({t / 4e-3 * 100:4.1f} % of 250 SPS, '
                     f'{t / 1e-3 * 100:4.1f} % of 1000 SPS)')
    print(f'  {f / 1e6:.0f} MHz: ' + '; '.join(parts))
c_miso = 35e-12
print(f'  MISO bus: 1 kohm DOUT resistor x ~{c_miso * 1e12:.0f} pF [assume] -> tau {1e3 * c_miso * 1e9:.0f} ns, '
      f'70 % in {1.2 * 1e3 * c_miso * 1e9:.0f} ns (half period 250 ns at 2 MHz)')

section('5. Logic defaults on the shared bus [calc]')
v_pwdn = 10e3 * (3 * 10e-6 + 5e-6)
print(f'  PWDN low, 10 k pull-down, 3 ADC inputs at 10 uA + buffer input 5 uA: {v_pwdn:.2f} V '
      f'(ADS1299 VIL 0.66 V at DVDD 3.3 V)')
def cs_low(n_up, dvdd):
    r_up = R86_PULLUP * 0.99 / n_up                 # n_up module pull-ups on one CS line, -1 %
    r_dn = R_CS_PULLDOWN * 1.01                     # +1 %
    return dvdd * r_dn / (r_dn + r_up) + n_up * I_DIG_LEAK * (r_dn * r_up / (r_dn + r_up))
for n_up, label in ((1, 'one module (correct assembly)'), (3, 'three modules on one CS (misassembly)')):
    v = max(cs_low(n_up, DVDD_MIN), cs_low(n_up, DVDD_MAX))
    vil = 0.2 * DVDD_MIN
    print(f'  CS power-up low, {R_CS_PULLDOWN / 1e3:.1f} k pull-down vs {label}: <= {v:.2f} V with '
          f'{n_up} x 10 uA leakage; VIL {vil:.2f} V: {"pass" if v < vil else "FAIL"}')
v_unconf = DVDD_MIN - I_DIG_LEAK * R86_PULLUP * 1.01
print(f'  Unconfigured module (no CS link): CS held at >= {v_unconf:.2f} V by {R86_PULLUP / 1e3:.0f} k against '
      f'10 uA leakage; VIH {0.8 * DVDD_MIN:.2f} V: {"pass" if v_unconf > 0.8 * DVDD_MIN else "FAIL"}')
print(f'  Cost: {3 * 3.3 / R_CS_PULLDOWN * 1e3:.1f} mA from the base DVDD while the host holds CS1-CS3 high')
c_clk = 25e-12
print(f'  ADS_CLK: 120 ohm source resistor x ~{c_clk * 1e12:.0f} pF bus [assume] -> tau {120 * c_clk * 1e9:.1f} ns '
      f'(period 488 ns)')

section('6. Mechanics with Samtec ESQ stacking sockets [calc]')
for style, (a, b) in ESQ.items():
    below = a - PCB_T
    if style == '-13':
        gap = b                                   # the upper board rests on the lower socket body
        ins = below
        print(f'  ESQ{style}: tail {a} mm, body {b} mm. Upper board rests on the socket: gap {gap:.2f} mm, '
              f'insertion {ins:.2f} mm (allowed {ESQ_INSERTION[0]}-{ESQ_INSERTION[1]})')
    else:
        lo = below + b - ESQ_INSERTION[1]
        hi = below + b - ESQ_INSERTION[0]
        print(f'  ESQ{style}: tail {a} mm, body {b} mm. Needs standoffs: gap {lo:.2f}-{hi:.2f} mm '
              f'for the allowed insertion (PC/104 uses 15.24 mm)')
gap = STANDOFF
a13, b13 = ESQ['-13']
ins = a13 - PCB_T - (gap - b13)
print(f'  Chosen datum: M3 x {STANDOFF:.0f} mm standoffs set the gap ({gap:.2f} mm). The upper board clears the '
      f'socket body below by {gap - b13:.2f} mm for its bottom-side fillets; insertion {ins:.2f} mm '
      f'(allowed {ESQ_INSERTION[0]}-{ESQ_INSERTION[1]}): {"pass" if ESQ_INSERTION[0] < ins < ESQ_INSERTION[1] else "FAIL"}')
ins_min = ins - 0.16 - 0.1 - 0.13
print(f'  Insertion with the board 0.16 mm thick (1.76 mm), standoff +0.1 mm and tail -0.13 mm [assume tolerances]: '
      f'{ins_min:.2f} mm (min {ESQ_INSERTION[0]})')
clear = gap - JACK_H - (JACK_PIN_BELOW_BODY - PCB_T)
print(f'  Jack clearance: {gap} - {JACK_H} (jack body) - {JACK_PIN_BELOW_BODY - PCB_T:.1f} '
      f'(unclipped jack pins of the board above) = {clear:.2f} mm')
print(f'  Feet: M3 x {FOOT:.0f} mm standoffs under the bottom board leave {FOOT - (a13 - PCB_T):.2f} mm below '
      f'the {a13 - PCB_T:.2f} mm tails')
print(f'  Jig: a spare bare board on M3 nuts ({NUT_SPACER} mm) takes {NUT_SPACER + PCB_T:.1f} mm of the '
      f'{a13 - PCB_T:.2f} mm tails; {a13 - PCB_T - NUT_SPACER - PCB_T:.2f} mm protrude below it')
pitch = gap + PCB_T
print(f'  Vertical plug pitch {pitch:.2f} mm against an assumed {PLUG_GRIP_MAX} mm plug grip: '
      f'{pitch - PLUG_GRIP_MAX:.2f} mm between plugs')
for n in (1, 2, 3):
    print(f'  N={n}: board stack {(n - 1) * pitch + PCB_T:.2f} mm from bottom board underside to base top surface')

section('7. Bias loop gain with base-only sensing [calc]')
for n_inputs in (6, 12, 24, 36):
    print(f'  {n_inputs:2d} sensed inputs -> DC loop gain {BIAS_GAIN_PER_INPUT * n_inputs:5.1f}')

section('8. Marker input J17 (two-wire, base only) fault bounds [calc]')
r51, r75, rpu = 1e3, 47e3, 47e3
u8_leak = 5e-6                      # A, SN74LVC1G17 input leakage (A0.6 review E2-09)
vt_minus_min, vt_plus_max = 1.01, 2.08   # V at 3.3 V (A0.6 architecture E, interpolated from SCES351Y)
print(f'  +10.2 V on J17.1, board off: R75 + D16 path into DVDD -> {VFAULT * r51 / (r51 + r75):.3f} V '
      f'(pull-up path blocked by its series BAT54)')
print(f'  -10.2 V on J17.1, board off: pull-up path (BAT54 forward + {rpu / 1e3:.0f} k) -> '
      f'{-VFAULT * r51 / (r51 + rpu):.3f} V (TPS7A24 limit -0.3 V)')
v_low = vt_minus_min - u8_leak * r75
v_high = vt_plus_max + u8_leak * r75
print(f'  Lit sensor must pull MARK_IN below {v_low:.2f} V: sink >= (3.3 - 0.3 - {v_low:.2f}) / 47 k = '
      f'{(3.3 - 0.3 - v_low) / rpu * 1e6:.0f} uA; dark leakage must keep it above {v_high:.2f} V: '
      f'<= {(3.3 - 0.3 - v_high) / rpu * 1e6:.0f} uA (active-low marker)')

section('9. Power-good supervisors: TI TPS3808 (SBVS050N Table 4-1, 6.5) and TPS3702 (SBVS251A 5.5, Table 10-2) [calc]')
SUP = {  # name: (VIT nominal, accuracy -40..85 C, hysteresis max, rail minimum, required falling minimum)
    'TPS3808G33 on DVDD (base, gates Y1)': (3.07, 0.0125, 0.025, 3.3 * (1 - 0.0125 - 0.0025 - 0.005), 2.97),
}
for name, (vit, acc, hyst, rail_min, fall_req) in SUP.items():
    fall_lo, fall_hi = vit * (1 - acc), vit * (1 + acc)
    rise_hi = fall_hi * (1 + hyst)
    ok_release = rise_hi < rail_min
    line = (f'  {name}: falling {fall_lo:.3f}-{fall_hi:.3f} V, rising <= {rise_hi:.3f} V; '
            f'regulator minimum {rail_min:.3f} V (TPS7A24 1.25 % + 0.25 % line + 0.5 % load) -> '
            f'{"always releases" if ok_release else "MAY NEVER RELEASE"}')
    if fall_req:
        line += f'; trips above {fall_req} V (SiT8008 -33 minimum): {"yes" if fall_lo > fall_req else "NO"}'
    print(line)
# AVDD window monitor on every module (M1 change C-03): TPS3702CX50, SET high: UV 4.80 V, OV 5.20 V nominal
# [DS SBVS251A Table 10-2], accuracy +-0.9 %, hysteresis 0.3-0.8 % of the nominal trip point (-40..125 C, 5.5)
UV_NOM, OV_NOM, W_ACC, W_HYS = 4.80, 5.20, 0.009, (0.003, 0.008)
avdd_min = 5.0 * (1 - 0.0125 - 0.0025 - 0.005)
avdd_max = 5.0 * (1 + 0.0125 + 0.0025 + 0.005)
uv_lo, uv_hi = UV_NOM * (1 - W_ACC), UV_NOM * (1 + W_ACC)
uv_rise_lo, uv_rise_hi = uv_lo + W_HYS[0] * UV_NOM, uv_hi + W_HYS[1] * UV_NOM
ov_lo, ov_hi = OV_NOM * (1 - W_ACC), OV_NOM * (1 + W_ACC)
ov_fall_lo = ov_lo - W_HYS[1] * OV_NOM
print(f'  TPS3702CX50 on AVDD (every module): UV falling {uv_lo:.3f}-{uv_hi:.3f} V, rising {uv_rise_lo:.3f}-'
      f'{uv_rise_hi:.3f} V; regulator minimum {avdd_min:.3f} V -> '
      f'{"always releases" if uv_rise_hi < avdd_min else "MAY NEVER RELEASE"}; '
      f'trips above 4.75 V (ADS1299 AVDD minimum): {"yes" if uv_lo > 4.75 else "NO"}')
print(f'  TPS3702CX50 OV: rising {ov_lo:.3f}-{ov_hi:.3f} V, falling >= {ov_fall_lo:.3f} V; regulator maximum '
      f'{avdd_max:.3f} V -> OV never trips on a healthy regulator: {"yes" if ov_fall_lo > avdd_max else "NO"}; '
      f'trips at or below 5.25 V (ADS1299 recommended maximum): {"yes" if ov_hi <= 5.25 else "NO"}')
fall_rate = 28e-3 / 20e-6                       # V/s, module AVDD 20 uF at 28 mA [assume capacitance]
print(f'  Fast fault: AVDD falls {fall_rate:.0f} V/s; in the 19 us nominal TPS3702 delay [DS 5.6] that is '
      f'{fall_rate * 19e-6 * 1e3:.0f} mV, so the host discards the frame before every DRDY timeout')
# VBAT supervisor: TPS3808G01, SENSE 0.405 V +-2 % (-40..125 C), hysteresis <= 3 % [SBVS050N 6.5]
r_top, r_bot = 127e3, 10e3                      # C-10 (M3): margin > 0.2 V (check 23); C-08 had 121 k, first 130 k
vit = 0.405 * (r_top + r_bot) / r_bot
div_tol = 0.002                         # two 0.1 % resistors
fall_lo, fall_hi = vit * (1 - 0.02 - div_tol), vit * (1 + 0.02 + div_tol)
rise_hi = fall_hi * 1.03
avdd_set_max = 5.0 * (1 + 0.0125 + 0.0025)      # worst-high set point plus line, before load
dropout_28ma = 0.16 * 28 / 100                  # TPS7A24 160 mV at 100 mA, scaled to the real 28 mA [assume linear]
need = avdd_set_max + dropout_28ma
vbat_fresh = 7.2 - PTC_R1MAX * 0.1 - SS14_VF    # 7.2 V pack minus PTC R1max x 0.1 A and SS14
print(f'  VBAT supervisor TPS3808G01, divider {r_top / 1e3:.0f} k / {r_bot / 1e3:.0f} k: trips {fall_lo:.2f}-{fall_hi:.2f} V, '
      f'releases <= {rise_hi:.2f} V; AVDD regulators stay in regulation at 28 mA down to VBAT {need:.2f} V -> margin '
      f'{fall_lo - need:.2f} V; a 7.2 V pack gives about {vbat_fresh:.2f} V on VBAT at 100 mA '
      f'({"releases" if vbat_fresh > rise_hi else "does NOT release"}), headroom {vbat_fresh - fall_hi:.2f}-'
      f'{vbat_fresh - fall_lo:.2f} V for host-induced sag')
entry_drop = PTC_R1MAX * 0.1 + SS14_VF           # pack to VBAT at 100 mA
print(f'  Pack voltages at 100 mA (PTC R1max x 0.1 A + SS14 = {entry_drop:.2f} V): AVDD stays regulated down to '
      f'a pack of {need + entry_drop:.2f} V; U12 stops the stack at a pack of '
      f'{fall_lo + entry_drop:.2f}-{fall_hi + entry_drop:.2f} V')
print('  Host sag allowance: pack + wiring <= 1.1 ohm and host peak <= 0.5 A -> <= 0.55 V (carrier requirement, C-10)')
print(f'  SENSE leakage 25 nA x {r_top * r_bot / (r_top + r_bot) / 1e3:.1f} k = '
      f'{25e-9 * r_top * r_bot / (r_top + r_bot) * 1e3:.2f} mV '
      f'({25e-9 * r_top * r_bot / (r_top + r_bot) / 0.405 * 100:.2f} % of 0.405 V)')
c_avdd, i_mod = 20e-6, 28e-3
print(f'  Ride-through after the clock stops: {c_avdd * 1e6:.0f} uF of module AVDD at {i_mod * 1e3:.0f} mA falls '
      f'4.90 -> 4.75 V in {c_avdd * 0.15 / i_mod * 1e6:.0f} us [assume capacitance]; supervisor '
      f'SENSE-to-RESET 20 us max [SBVS050N 6.6]')
pg_low_25 = max(0.40, 0.25 + BAT54_VF_1MA)      # U12 direct (TPS3808 VOL) or U9 TPS3702 VOL + D18 on STACK_PG -> U10 MR_N
pg_low_m40 = max(0.40, 0.25 + BAT54_VF_1MA + 0.13)  # cold -40 C estimate (+2 mV/C below 25 C [assume])
vil_min = 0.30 * DVDD_MIN                       # U10 MR VIL and SiT8008 OE VIL at lowest regulated DVDD (3.234 V)
i_spg_max = DVDD_MAX / (1.0 / (1.0 / 10e3 + 1.0 / 70e3))  # R92 10k || U10 R_MR 70k min [DS SBVS050N 6.5]
y1_oe_low = 0.40                                # U10 RESET_N direct (TPS3808 VOL <= 0.40 V at 1 mA, -40..125 C [DS SBVS050N 6.5])
print(f'  STACK_PG (U10 MR_N, C-11) sink <= {i_spg_max * 1e3:.2f} mA (< 1 mA): low <= {pg_low_25:.2f} V at 25 C [DS], '
      f'<= {pg_low_m40:.2f} V at -40 C [assume -2 mV/C estimate, not DS cold max; verify P-05] against U10 MR VIL '
      f'{vil_min:.2f} V (30 % of {DVDD_MIN:.2f} V): {"pass" if pg_low_m40 < vil_min else "FAIL"} '
      f'(estimated cold margin {vil_min - pg_low_m40:.2f} V)')
print(f'  Y1_OE (U10 RESET_N -> Y1 OE, C-11): direct <= {y1_oe_low:.2f} V (-40..125 C [DS], no diode) '
      f'against SiT8008 OE VIL {vil_min:.2f} V (0.99 V at 3.3 V): {"pass" if y1_oe_low < vil_min else "FAIL"} '
      f'(margin {vil_min - y1_oe_low:.2f} V); recognized U10 MR_N assertion stretches clock stop to 12-28 ms [DS min/max]')

section('10. Emergency fallback, buffer bypassed (U11 off, R98 fitted, C_MOD off): base C9 + C15 [calc]')
for n in (1, 2, 3):
    stray = (10 + 8 * (n - 1)) * 1e-12
    c = c_node - n * (PINS_PER_MODULE * C_PIN + C_STRAY_MOD) - stray
    print(f'  N={n}: C9 + C15 = {c * 1e12:.0f} pF (assumed REF stray {stray * 1e12:.0f} pF; '
          f'recompute from the routed copper)')

section('11. Noise in the REF path, 0.5-40 Hz [calc]')
bw = 40 - 0.5
e_r = lambda r: math.sqrt(4 * K_BOLTZ_T * r)
v_200k = e_r(RS) * math.sqrt(bw)
v_rmod = e_r(R_MOD) * math.sqrt(bw)
v_buf_1f = EN_BUF_PP_01_10 / 6.6 * math.sqrt(math.log(40 / 0.5) / math.log(10 / 0.1))
v_buf_w = EN_BUF * math.sqrt(bw)
v_buf_i = IN_BUF * RS * math.sqrt(bw)
v_ref_unbuf = v_200k
v_ref_buf = math.sqrt(v_200k ** 2 + v_rmod ** 2 + v_buf_1f ** 2 + v_buf_w ** 2 + v_buf_i ** 2)
print(f'  200 k thermal {e_r(RS) * 1e9:.1f} nV/rtHz -> {v_200k * 1e6:.3f} uV rms; '
      f'R_MOD {e_r(R_MOD) * 1e9:.1f} nV/rtHz -> {v_rmod * 1e6:.3f} uV rms')
print(f'  OPA376: 1/f about {v_buf_1f * 1e6:.3f} uV rms (from 0.8 uVpp / 6.6), white {v_buf_w * 1e6:.3f}, '
      f'current noise x 200 k {v_buf_i * 1e9:.2f} nV rms')
print(f'  REF path: {v_ref_unbuf * 1e6:.3f} uV rms unbuffered -> {v_ref_buf * 1e6:.3f} uV rms buffered '
      f'(+{(v_ref_buf / v_ref_unbuf - 1) * 100:.0f} %)')
ch_unbuf = math.sqrt(v_200k ** 2 + v_ref_unbuf ** 2)
ch_buf = math.sqrt(v_200k ** 2 + v_ref_buf ** 2)
print(f'  One channel, resistor + buffer noise: {ch_unbuf * 1e6:.3f} -> {ch_buf * 1e6:.3f} uV rms '
      f'(+{(ch_buf / ch_unbuf - 1) * 100:.1f} %), before the ADC\'s own noise; '
      f'the REF part is common to the channels of a module')
