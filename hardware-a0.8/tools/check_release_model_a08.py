#!/usr/bin/env python3
"""A0.8 RC3.1 source-bound engineering screens. No hardware data are generated here."""
from itertools import product
from math import exp, log, sqrt
import hashlib
import json
import re
from a08_common import A08, catalog, design, fitted

out = A08 / 'validation' / 'limits-a08.json'
pins = {x['ref']: x for x in design()['parts']}
buy = {r: g for g in catalog()['groups'] for r in g['references']}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def val(r):
    v = re.sub(r'^(\d+)R(\d+)$', r'\1.\2R', buy[r]['value'].split()[0])      # 3R3 = 3.3R
    suffix = next(k for k in ('nF', 'pF', 'uF', 'k', 'M', 'R') if v.endswith(k))
    return float(v[:-len(suffix)]) * dict(k=1e3, M=1e6, R=1, nF=.001, pF=1e-6, uF=1)[suffix]


def extent(x):
    xs = list(x)
    return [min(xs), max(xs)]


def bracket(m, t):
    return [m * (1 - t), m * (1 + t)]


def trip(upper, lower, feedback, vpg, ref_frac, offset_v, r_frac=.001625, rf_frac=.015):
    # Open-drain PG pull-up drives positive feedback on both inputs.
    return extent((v + os) * (1 + u / l + u / f) - pg * u / f for u, l, f, pg, v, os in product(
        bracket(val(upper), r_frac), bracket(val(lower), r_frac), bracket(val(feedback), rf_frac),
        vpg, bracket(1.25, ref_frac), [-offset_v, +offset_v]))


def thresholds(ref_frac, os):
    return {s: {k: trip(*refs, pg, ref_frac, os) for k, pg in
                [('release', (0, .30)), ('assert', (2.95, 3.376))]}
            for s, refs in [('AVDD', ('R102', 'R103', 'R104')), ('DVDD', ('R127', 'R128', 'R129'))]}


def pack():
    # R99 and R100 in ohms. 25 nA can raise or lower the threshold.
    return {k: extent(x * (1 + u / l) * h + i * u for x, u, l, h, i in product(
                bracket(.405, .02),
                bracket(val('R99'), .001625), bracket(val('R100'), .001625), hs, (-25e-9, 25e-9)))
            for k, hs in [('fall', [1]), ('release', [1, 1.03])]}


def supply_switch():
    """U23 thresholds, soft start and limits from TI SLVSCE1C tables 7.3 and 7.5. 30 K of drift on top of the tolerance."""
    r1, r2, r3 = (bracket(val(r), t) for r, t in (('R155', .01 + 30 * 100e-6), ('R156', .001 + 30 * 25e-6), ('R157', .01 + 30 * 100e-6)))
    ien, iflt, rflt = (-1e-7, 1e-7), (-5e-7, 5e-7), (22, 32)
    # FLT is low while U23 is off, so R157 stands parallel to R156 and lifts the start threshold only.
    rise = extent(v + a * (v / b + v / (c + d) + i) for v, a, b, c, d, i in product((1.36, 1.42), r1, r2, r3, rflt, ien))
    fall = extent(v + a * (v / b + i + j) for v, a, b, i, j in product((1.30, 1.37), r1, r2, ien, iflt))
    r_ss = bracket(val('R166'), .01 + 30 * 100e-6)
    c_ss = bracket(val('C119') * 1e-6, .10)                    # F, tolerance only: X7R bias and age reduce it further
    plateau = extent(i * r for i, r in product((.9e-6, 1.2e-6), r_ss))
    ceiling = [plateau[0] * 4.81, plateau[1] * 4.92]
    to_9v = extent(-r * c * log(1 - 9.0 / (g * i * r)) for r, c, g, i in product(r_ss, c_ss, (4.81, 4.92), (.9e-6, 1.2e-6)))
    drop = .50 + 4.40 * .10                                    # D10 at 0.1 A and F1 at its largest resistance
    feed_w = .40 ** 2 * val('R159') * 1.05                     # F1 trips at 0.40 A, one feed takes all of it
    # RC3.1: C120 from ENUV to FLT. FLT goes low at switch-off and pulls ENUV to 0 V with it. U23 can only start again once ENUV
    # has risen to its start threshold through R155. Shortest case: smallest parts, highest supply, lowest threshold, supply already back.
    # A longer time is harmless. Too much C120 is not: it would delay the next switch-off if FLT were still low then.
    check(pins['C120']['nets'] == {'1': 'EF_UV', '2': 'EF_FLT_N'}, 'C120 must sit between ENUV and FLT')
    c_hold = bracket(val('C120') * 1e-6, .05 + .003)
    hold = extent(-c / g * log(1 - v / (bus / a / g)) for c, v, a, b, c3, bus in product(c_hold, (1.36, 1.42), r1, r2, r3, (8.0, 9.0))
                  for g in (1 / a + 1 / b + 1 / (c3 + 26),))
    out = dict(hold_time_us=[1e6 * t for t in hold], rise_v=rise, fall_v=fall, least_hysteresis_v=rise[0] - fall[1], ss_plateau_v=plateau, output_ceiling_v=ceiling,
               ramp_to_9v_s=to_9v, start_supply_at_j12_v=rise[1] + .50, bench_supply_v=[8.0, 9.0],
               current_limit_a=[.837, 1.062], feed_resistor_at_fuse_trip_w=feed_w, u10_fall_v=pack()['fall'],
               status='Calculated from datasheet limits. Interruption recovery is modelled in the Phase 3F power report, not here. Nothing is measured.')
    check(rise[0] - fall[1] > .3, 'U23 start and stop thresholds too close')
    # The switch is fully on while V(SS) x gain is above its input. The highest supply at J12 is 9.0 V, D10 lowers it further.
    check(ceiling[0] > 9.0 + 1, 'soft-start voltage would hold the U23 output down')
    check(8.0 - .50 - rise[1] > .10, 'U23 does not start from the 8.0 V bench supply')
    check(8.0 - drop - fall[1] > .50, 'load drop could open U23 at the 8.0 V bench supply')
    check(hold[0] > 40e-6, 'C120 holds U23 off for less than 40 us')
    check(c_hold[1] < 5.7e-9, 'C120 above the simulated range: it could delay switch-off if FLT stayed low')
    check(feed_w < .66, 'R159 or R165 above its rating before F1 trips')
    check(plateau[1] < 5.5 and 1e-9 <= val('C119') * 1e-6 <= 1e-6 and .1 <= val('C118') <= 1.0 and 35.7e3 <= val('R158') <= 158e3, 'U23 outside its recommended conditions')
    return out


def rail_caps(s):
    return {rail: sum(val(r) for r, p in pins.items() if r.startswith('C') and
                      fitted(p['variant'], s) and rail in p['nets'].values())
            for rail in ('AVDD_5V', 'DVDD_3V3', 'VREFP', 'U2_VIN', 'U3_VIN', 'DUMP_HOLD')}


def collapse(mv_per_us, capacitance_uf, delay_us, tail_ma=0.0, start=4.78):
    # VREFP initially 4.55 V, voltage step on gate after delay. Post-gate exponential
    # toward I_tail * R. Max relative lift on a piecewise-linear fall is at a corner
    # of each interval (a convex function). D17 is deliberately given no credit.
    r = val('R116') * 1.05 + .1
    end = start * 1000 / mv_per_us
    tau = r * capacitance_uf
    target = r * tail_ma * .001

    def lift(t):
        return target + (4.55 - target) * exp(-max(0, t - delay_us) / tau) - max(0, start - t * mv_per_us * .001)

    peak = max(lift(0), lift(delay_us), lift(end))
    return dict(mv_per_us=mv_per_us, cap_uf=capacitance_uf, delay_us=delay_us, tail_ma=tail_ma,
                peak_ref_minus_avdd_v=peak, within_screen=peak <= .25)


def model():
    # Note: RC2 high-speed series damping resistors R144-R151 (including R148) are validated by
    # check_a08_netlist.py, not by this static power/supervision release-model script.
    expected = {
        'U13': 'TLV9022DDFR', 'U18': 'TLV803EA30DBZR', 'U19': 'REF3312AIDBZT',
        'U21': 'SN74LVC1G97DBVR', 'U15': 'SN74AUP1G125DBVR', 'U14': '74LVC541APW-Q100J',
        'U16': 'SN74LVC1G04DBVR', 'U10': 'TPS3808G01DBVR', 'U11': 'OPA388IDBVT',
        'U22': 'SN74LVC1G17DBVR', 'U1': 'ADS1299-6PAG', 'U17': 'ADG4612BRUZ',
        'U9': 'TPS3702CX50DDCR', 'U2': 'TPS7A2450DBVR', 'U3': 'TPS7A2433DBVR',
        'Q1': 'AO3400A', 'Q2': 'AO3400A', 'Y1': 'SiT8008BIF11-33E-2.048000G',
        'U23': 'TPS25921ADR', 'U24': 'SN74LVC1G17DBVR', 'R156': 'RT0805BRD0714K3L', 'R159': 'ERJ-P08J3R3V', 'R165': 'ERJ-P08J3R3V',
        'F1': 'MF-R020', 'C119': 'C0805C473K5RACTU', 'C120': 'C0805C472J5GACTU',
    }
    for r, code in expected.items():
        check(r in buy and buy[r]['mpn'] == code, f'{r} different MPN, review assumptions')
    for r, ohm in {
        'R50': 499, 'R52': 499, 'R96': 680, 'R97': 10000, 'R99': 140000, 'R100': 10000,
        'R112': 10000, 'R115': 2200, 'R116': 10,
        'R102': 14300, 'R103': 4990, 'R104': 4.7e6, 'R127': 7500, 'R128': 4990, 'R129': 4.7e6,
        'R86': 2700, 'R87': 10000, 'R118': 36000, 'R119': 36000, 'R120': 36000,
        'R121': 36000, 'R122': 36000, 'R123': 36000, 'R37': 36000, 'R54': 1000, 'R82': 1000,
        'R155': 47000, 'R156': 14300, 'R157': 100000, 'R158': 95300, 'R159': 3.3, 'R165': 3.3, 'R166': 2.4e6, 'R20': 220000, 'C119': .047, 'C120': .0047,
    }.items():
        check(r in buy and val(r) == ohm, r + ' model mismatch')
    check(pins['U18']['nets'] == {'1': 'GND', '2': 'PG_LOCAL', '3': 'DVDD_3V3'}, 'U18 reversed')

    raw = thresholds(.0015 + .000030 * 165 + .000050 * 4.05 + .000050 * .1, .002 + 1.26 * 10**(-50 / 20) + .00032)
    sel = thresholds(.0045, .003)

    # Fixed version over temperature + line + load. Ten millivolts includes all
    # additional local effects (noise, ripple, ground and distribution). Test it.
    var = .0125 + .0025 + .005
    rail = lambda nominal: [nominal * (1 - var) - .010, nominal * (1 + var) + .010]
    a, d = rail(5), rail(3.3)

    # TI TPS3702CX50DDCR (SBVS251A, SET >= VIH(SET)):
    #   Table 10-2: nominal V_IT-(UV) = 4.80 V, V_IT+(OV) = 5.20 V
    #   Section 5.5 & Footnote (2): accuracy +/-0.9% (-40..125 C), V_HYS = 0.3% min / 0.55% typ / 0.8% max
    #   of the NOMINAL trip point (4.80 V for UV, 5.20 V for OV).
    #   Section 6.3.1 / 7.1.1: V_IT+(UV) = V_IT-(UV) + V_HYS, V_IT-(OV) = V_IT+(OV) - V_HYS.
    #   Therefore:
    #     UV clear max = 4.80 * (1 + 0.009 + 0.008) = 4.8816 V  (+8.40 mV below 4.890 V AVDD screen min)
    #     OV clear min = 5.20 * (1 - 0.009 - 0.008) = 5.1116 V  (+1.60 mV above 5.110 V AVDD screen max)
    u9_uv_nom, u9_ov_nom = 4.80, 5.20
    u9_acc, u9_hys_max = .009, .008
    uv = bracket(u9_uv_nom, u9_acc)
    ov = bracket(u9_ov_nom, u9_acc)
    u9_high = u9_uv_nom * (1 + u9_acc + u9_hys_max)
    ov_clear = u9_ov_nom * (1 - u9_acc - u9_hys_max)

    # TI TLV803EA30DBZR (SLVSES2J, Section 7.5): V_IT- = 3.08 V +/-2%, V_HYS = 1.5% max from V_IT-.
    u18 = bracket(3.08, .02)
    u18_high = u18[1] * 1.015

    au = sel['AVDD']['assert'][0]
    du = sel['DVDD']['assert'][0]
    uv_release_dom = 'U9' if u9_high >= sel['AVDD']['release'][1] else 'U13'
    margins = dict(
        avdd_start_mv=(a[0] - max(u9_high, sel['AVDD']['release'][1])) * 1e3,
        avdd_unscreened_start_mv=(a[0] - max(u9_high, raw['AVDD']['release'][1])) * 1e3,
        avdd_ov_mv=(ov[0] - a[1]) * 1e3,
        ov_clear_mv=(ov_clear - a[1]) * 1e3,
        dvdd_start_mv=(d[0] - max(u18_high, sel['DVDD']['release'][1])) * 1e3,
        input_min_uv_mv=(6.55 - pack()['release'][1]) * 1e3,
        avdd_fall_after_5us_mv=(au - 4.75 - .005 * 5) * 1e3,
        dvdd_fall_after_5us_mv=(du - 2.97 - .020 * 5) * 1e3,
    )
    # Fail closed on every positive-required static margin including ov_clear_mv.
    # Only avdd_unscreened_start_mv (-14.42 mV full-temp worst corner) is allowed negative,
    # documenting why every board is started 20 times and TP5 is measured (BENCH.md Tests B, C and D).
    for k, v in margins.items():
        if k != 'avdd_unscreened_start_mv':
            check(v > 0, k + ' lost')
    check(a[0] >= 4.75 and a[1] < 5.25 and d[0] >= 2.97 and d[1] <= 3.60, 'required rails')
    check(uv[0] >= 4.75 and ov[1] < 5.25, 'slow window outside ADC envelope')

    switch = supply_switch()
    bias_corner = 1 / (2 * 3.141592653589793 * val('R20') * val('C10') * 1e-6)
    check(7000 < bias_corner < 7500, 'bias amplifier corner')

    # These are imposed, testable envelopes. No maxima inferred from typical delays.
    caps = {s: rail_caps(s) for s in ['SLOT1', 'SLOT2', 'SOLO']}
    shutdown = [collapse(rate, c, td, tail) for rate, c, td, tail in
                product([.5, 1, 2, 2.5, 5, 10, 20, 100], [22, 44.1, 56], [5, 25, 100], [0, 5])]
    nominal = collapse(2, 56, 25, 5)
    check(nominal['within_screen'] and not collapse(5, 56, 25, 5)['within_screen'], 'VREF sweep regression')
    vdrop_i = 4.55 / (val('R116') * .95)
    max_latency = 50  # us to a fault marker. Independent capture within 10 us.
    timing = []
    for rate, k in [(250, 32777), (500, 16393), (1000, 8201)]:
        period_us = 1e6 / rate
        # 1 MHz, preselect 1 us, wait 2.5 us at end and 1.5 us deselected per slot.
        spi_us = 2 * (21 * 8 + 1 + 2.5 + 1.5)
        qmin = 4 * period_us + max_latency
        qhold = 5 * period_us
        check(qhold >= qmin, f'quarantine hold below minimum at {rate} SPS')
        timing.append(dict(
            sps=rate, settle_us=k / 2.048, period_us=period_us,
            raw_api_budget_us=period_us - spi_us - 5, spi_pair_us=spi_us,
            quarantine_min_us=qmin, chosen_hold_us=qhold,
        ))

    # Verify a pulse detector that may ignore short crossings does not produce a
    # fictitious hold. An unobserved event has no finite recorder error bound.
    test_grid = dict(
        rails=['base DVDD only', 'expansion DVDD only', 'both DVDD', 'AVDD per module', 'pack'],
        dvdd_floor_v=[3.20, 3.15, 3.12, 3.10, 3.08, 3.04, 3.00, 2.97, 2.90, 2.70, 2.50, 1.8, 0],
        avdd_floor_v=[4.93, 4.89, 4.85, 4.81, 4.78, 4.75, 4.70, 4.5, 2.7, .8, 0],
        duration_us=[.05, .1, .25, .5, 1, 2, 5, 10, 20, 50, 100, 500, 1000, 10000, 300000],
        slew_mv_us=[.1, .5, 1, 2, 5, 10, 20, 100, 1000, 'fastest measured source interruption'],
        phases=['clock rising', 'clock falling', 'START', 'each DRDY', 'CS1', 'between reads', 'CS2', 'radio peak', 'power up', 'restart'],
        fixtures=['solo', 'base+expansion'], temperatures_c=[10, 25, 40],
        result='test design only, no test results',
    )

    # Distinguish certain static crossing from an unknown pulse response.
    grid = []
    for rail_name, key, slow in [('DVDD', 'dvdd_floor_v', u18), ('AVDD', 'avdd_floor_v', uv)]:
        def effect(v, p):
            return 'below both limits' if v < p[0] else ('no threshold crossing' if v > p[1] else 'corner dependent')
        for v in test_grid[key]:
            grid.append(dict(rail=rail_name, v=v, fast_trip=effect(v, sel[rail_name]['assert']),
                             slow_trip=effect(v, slow), response='characterize', capture_guaranteed=False))

    rc_max = val('R118') * 1.015
    io_low = rc_max * 15e-6
    rc_time = rc_max * 25e-6 * log((d[1] - io_low) / (.2 * 2.97 - io_low))  # ohm*pF to us
    active_ua = 1e6 * (d[1] - .2) / (val('R118') * .985) + 10
    check(io_low < .2 * 2.97 and active_ua <= 100, 'ADC controls')
    noise = lambda ohm: sqrt(4 * 1.380649e-23 * 298.15 * ohm * 39.5) * 1e6

    # Explicit three-way epistemic separation (Phase 2C Material Correction #1 / Phase 2D E2):
    #   1. static_thresholds_calculated (datasheet static trip/clear arithmetic only)
    #   2. dynamic_propagation_unbounded (no upper bound inferred from typical propagation delays)
    #   3. physical_measurements (NONE until protected bench qualification passes)
    epistemic_boundaries = dict(
        static_thresholds_calculated=dict(
            basis='TI SBVS251A (TPS3702CX50, SET=HIGH) Section 5.5 + Footnote (2), SLVSES2J (TLV803E), SBVS050N (TPS3808), SNOSDA3H (TLV9022), SBOS392I (REF3312)',
            clear_vs_trip_distinction='Static clear/release thresholds (V_IT+(UV), V_IT-(OV)) apply to recovery after fault assertion and are distinct from initial fault trip thresholds (V_IT-(UV), V_IT+(OV)).',
            u9_uv_clear_max_v=u9_high,
            u9_ov_clear_min_v=ov_clear,
            u13_screened_avdd_release_max_v=sel['AVDD']['release'][1],
            avdd_uv_release_dominating_device=uv_release_dom,
            avdd_start_margin_mv=margins['avdd_start_mv'],
            ov_clear_margin_mv=margins['ov_clear_mv'],
            caveat='Guardband ripple, instrument uncertainty, and drift on bench. Static calculations do not promise cold start or recovery.',
        ),
        dynamic_propagation_unbounded=dict(
            bounded_by_datasheet_max=False,
            pg_local_topology='Shared wired-OR open-drain node driven by U13.1, U13.7, U9.1, U9.6, and U18.2; feeds Q2.1 (Q2.3 -> Q1.1 DUMP_GATE).',
            uv_first_sink_wins='First valid open-drain device to pull PG_LOCAL low initiates UV dump; winner depends on crossing times, valid supplies, overdrive, and actual propagation delay.',
            u9_tpd_hl_typical_us=19.0,
            u9_tpd_hl_note='TPS3702 SBVS251A 19 us typical (VDD=2 V, 2.5% overdrive) is NEITHER a guaranteed maximum NOR a mandatory series delay in the UV path.',
            ov_detection_ownership='U13 monitors undervoltage only and does NOT replace U9 for overvoltage (OV) detection.',
            u10_mr_timing_note='TPS3808 SBVS050N tw(MR)=1 ns typ and tpd(MR->RESET)=150 ns typ have no guaranteed min/max.',
            u18_tpd_hl_max_us=50.0,
            dump_delay_25us_status='UNPROVEN — 25 us in shutdown.bounded_scenario is an illustrative screen parameter only; actual dump latency includes comparator delay, Q2 release, R115/DUMP_GATE charging, Q1 current, effective biased capacitance, and real rail slope.',
            ldo_dropout_recovery_overshoot='UNBOUNDED (C-013) — TPS7A24 SBVS386E 7.4.3 does not bound dropout-recovery overshoot; requires protected bench qualification before ADC fit or battery use.',
        ),
        physical_measurements=dict(
            status='NONE — pending protected bench qualification',
            hardware_qualified=False,
            battery_operation_authorized=False,
            human_use_authorized=False,
            required_bench_gates=['P-03', 'P-05', 'P-09', 'C-013', 'U23 interruption test', 'BIAS stages', 'V-08', 'V-09/USB-01', 'V-10'],
        ),
    )

    return dict(
        candidate='A0.8 RC3.1',
        pcb_sha256=hashlib.sha256((A08 / 'kicad/neuronic_a08.kicad_pcb').read_bytes()).hexdigest(),
        status='Computed static screens only. Dynamic propagation is unbounded; physical measurements: NONE (pending protected bench qualification).',
        epistemic_boundaries=epistemic_boundaries,
        screened_trip_v=sel, unscreened_sensitivity_v=raw, pack_thresholds_v=pack(),
        ldo_rail_v=dict(avdd=a, dvdd=d),
        u9_v=dict(
            uv_nom_trip=u9_uv_nom, ov_nom_trip=u9_ov_nom,
            accuracy_frac=u9_acc, hysteresis_frac_max=u9_hys_max,
            hysteresis_basis='nominal trip point (SBVS251A Section 5.5 Footnote 2)',
            uv=uv, ov=ov, max_uv_release=u9_high, min_ov_clear=ov_clear,
            uv_release_dominating_device=uv_release_dom,
        ),
        u18_v=dict(fall=u18, max_release=u18_high),
        margins_mv=margins, nominal_uf=caps, supply_switch=switch, bias_corner_hz=bias_corner,
        power=dict(
            dissipation_40ma_avdd_w=(10.2 - a[0]) * .040,
            delta_t_avdd_c=(10.2 - a[0]) * .040 * 167.8,
            delta_t_dvdd_20ma_c=(10.2 - d[0]) * .020 * 167.8,
            hottest_bleed_mw=1e3 * 5.25**2 / (val('R50') * .98),
            min_uf_for_40ma_2mv_us=40 / 2,
            ldoreverse_v_limit=.30, ldoreverse_screen_v=.25,
        ),
        shutdown=dict(
            vref_initial_v=4.55, peak_a=vdrop_i, peak_resistor_w=vdrop_i * 4.55,
            stored_mj=.5 * 56e-3 * 4.55**2, max_tau_us=56 * 10.6,
            delay_assumption_note='25 us is an illustrative screen input only; no proof of 25 us dump delay.',
            bounded_scenario=nominal, sweep=shutdown,
        ),
        digital=dict(
            disabled_15ua_v=io_low, pulldown_25pf_us=rc_time,
            active_ua_at_vcc_minus_200mv=active_ua,
            drdy2_at_2v97_min_v=.9 * 2.97 * 9850 / (9850 + 1015),
            y1_oe_max_us=.1 + 3 / (2.048 * .99995), clock_period_ns=1000 / 2.048,
            pair=timing,
        ),
        detection=dict(
            u18_qualified_hold_ms=[130, 270], u10_qualified_hold_ms=[12, 28],
            local_off_target_us=5, edge_capture_target_us=10, marker_target_us=max_latency,
            escaped_pairs_if_envelope_tested_and_queue_correct=0,
            if_missed_or_unbounded='No finite upper bound. Archive raw only, invalidate epoch, investigate.',
        ),
        johnson_uv_rms_0p5_40={str(r): noise(r) for r in (100, 680, 10000, 200000, 400000, 410714)},
        fixture_matrix=test_grid, static_trip_grid=grid,
    )


def clean(x):
    if isinstance(x, float):
        return round(x, 8)
    if isinstance(x, list):
        return [clean(i) for i in x]
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    return x


if __name__ == '__main__':
    if out.exists():
        out.unlink()  # never leave a stale PASS artifact if model() fails closed
    data = clean(model())
    out.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('Limits screens complete. Pending physical evidence (NONE measured). Margins (mV)', data['margins_mv'])
