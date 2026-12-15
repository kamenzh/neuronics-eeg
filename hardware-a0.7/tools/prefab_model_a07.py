#!/usr/bin/env python3
"""A0.7 pre-fab corners and bench envelope. These are models, not waveform measurements."""
import itertools
import json
import math
from pathlib import Path

from a07_common import A07


def two_ends(value, tolerance):
    return value * (1 - tolerance), value * (1 + tolerance)


def threshold_corners(pg):
    return [
        (reference + offset) * (1 + upper / lower + upper / feedback) - level * upper / feedback
        for upper, lower, feedback, reference, offset, level in itertools.product(
            two_ends(33_200, .001), two_ends(11_500, .001), two_ends(4_700_000, .01),
            two_ends(1.25, .0045), (-.003, .003), pg
        )
    ]


def main():
    fall = threshold_corners((3.0, 3.34))
    rise = threshold_corners((0.0, .30))
    max_delay_us = 5.0
    slope_v_per_us = .005
    arrival_v = min(fall) - max_delay_us * slope_v_per_us
    release_margin = 5.0 * (1 - .0125) - .015 - max(rise)
    charge_cap_f = 52.8e-6
    dump_tau_s = (10.5 + .1) * charge_cap_f
    avdd_tau_s = .8e-3
    dump_delay_s = 25e-6
    initial_ref = 4.55
    start_avdd = min(fall) * math.exp(-dump_delay_s / avdd_tau_s)
    samples = [(
        initial_ref * math.exp(-max(t - dump_delay_s, 0) / dump_tau_s)
        - min(fall) * math.exp(-t / avdd_tau_s)
    ) for t in (i / 1e6 for i in range(5001))]
    peak_difference = max(samples)
    ready = {
        str(n): round(3.26 * (47_000 / n) / (1000 + 47_000 / n), 4)
        for n in (1, 2, 3)
    }
    fault_profiles = [
        dict(plateau_us=hold, plateau_avdd_v=v, fall_slew_v_per_us=slew,
             floor_before_last_edge_v=round(max(v, min(fall) - max_delay_us * slew), 5),
             strict_floor_in_model=min(fall) - max_delay_us * slew >= 4.75)
        for hold, v, slew in itertools.product((20, 50, 200, 2000), (4.55, 4.70), (.005, .050))
    ]
    battery = [
        vt * (1 + upper / lower) + ib * upper
        for vt, upper, lower, ib in itertools.product(two_ends(.405,.02), two_ends(140_000,.001),
                                                       two_ends(10_000,.001), (-25e-9,25e-9))
    ]
    checks = {
        'strict_floor_on_bounded_slew': arrival_v > 4.75,
        'healthy_rail_above_release_corner': release_margin > 0,
        'reference_dump_faster_than_modeled_avdd': dump_tau_s < avdd_tau_s and start_avdd > initial_ref,
        'modeled_reference_differential_under_target': peak_difference <= .25,
        'base_pilot_high_at_three_loads': ready['3'] > 2.0,
    }
    report = {
        'evidence': 'Calculated using assumed worst timing and capacitance envelopes. Validate on a dummy fixture.',
        'avdd_falling_v': [min(fall), max(fall)], 'avdd_rising_v': [min(rise), max(rise)],
        'release_margin_v': release_margin, 'strict_slew_v_per_us': slope_v_per_us,
        'last_edge_budget_us_after_falling_trip': max_delay_us,
        'worst_modeled_avdd_at_clock_stop_v': arrival_v,
        'Y1_oe_max_us': .100 + 3 / 2.048,
        'profiles': fault_profiles,
        'vbat_falling_v': [min(battery), max(battery)],
        'vbat_release_upper_v': max(battery) * 1.03,
        'estimated_dump_energy_joules': .5 * charge_cap_f * initial_ref**2,
        'dump_tau_us': dump_tau_s * 1e6, 'max_vrefp_minus_avdd_v': peak_difference,
        'base_pilot_v_by_population': ready,
        'physical_gates_pending': ['P-03', 'P-04', 'P-05', 'P-09'],
        'checks': checks,
    }
    (A07 / 'validation' / 'prefab-model-a07.json').write_text(
        json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n'
    )
    print(f"Pre-fab model {sum(checks.values())}/{len(checks)} checks. "
          f"Trip {min(fall):.3f}–{max(fall):.3f} V, release {min(rise):.3f}–{max(rise):.3f} V, "
          f"modeled last edge {arrival_v:.3f} V. Physical gates pending.")
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
