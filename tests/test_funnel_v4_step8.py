"""Rules version 4, Step 8 (docs/criteria_funnel_v4_step8.md): the gate under a spec and the decision set."""

import numpy as np
import pandas as pd

from study_program_intelligence.analysis.funnel_rank4 import BASE, COMBOS, FACTORS, GATE_KEYS, VALUE_KEYS, base_set, passes4


def cand(control=False, gross=30.0, **combo_rows):
    """A candidate with two references; combo_rows: combo -> (overlaps, one-programme shares, lab rows, X, N)."""
    row = {"type": 1, "level": "bachelor", "control": control, "gross central": gross}
    default = ([0.6, 0.6], [0.3, 0.3], [0, 0], [0.0, 0.0], [30.0, 30.0])
    for k in COMBOS:
        ov, one, lab, x, n = combo_rows.get(k, default)
        for name, vals in (("overlaps", ov), ("one-programme shares", one), ("lab rows", lab), ("X ECTS", x), ("N ECTS", n)):
            row[f"{name} [{k}]"] = "; ".join(f"{v:.4f}" for v in vals)
    return pd.Series(row)


def test_pass_needs_every_reference_inside_the_band_without_lab_or_outside_teaching():
    assert passes4(cand(), BASE, "strict x size")
    assert not passes4(cand(**{"strict x size": ([0.6, 0.39], [0.3, 0.3], [0, 0], [0, 0], [30, 30])}), BASE, "strict x size")       # one reference below 40 %
    assert not passes4(cand(**{"strict x size": ([0.6, 0.6], [0.3, 0.81], [0, 0], [0, 0], [30, 30])}), BASE, "strict x size")       # more than 80 % from one programme
    assert not passes4(cand(**{"strict x size": ([0.6, 0.6], [0.3, 0.3], [0, 1], [0, 0], [30, 30])}), BASE, "strict x size")        # a lab EMI lacks
    assert not passes4(cand(**{"strict x size": ([0.6, 0.6], [0.3, 0.3], [0, 0], [0, 2.5], [30, 30])}), BASE, "strict x size")      # outside teaching


def test_minimum_cohort_and_stress_factors():
    assert not passes4(cand(gross=19.9), BASE, "strict x size")
    assert passes4(cand(gross=20.0), BASE, "strict x size")
    assert not passes4(cand(gross=24.0), dict(BASE, min_cohort=25), "strict x size")
    assert not passes4(cand(), dict(BASE, N_cap=20.0), "strict x size")                                                               # 30 ECTS of new modules over a cap of 20
    high = cand(**{"strict x size": ([0.85, 0.6], [0.3, 0.3], [0, 0], [0, 0], [10, 10])})
    assert passes4(high, BASE, "strict x size")                                                                                       # upper end on one programme only
    assert not passes4(high, dict(BASE, overlap_reading="both ends on all EMI modules"), "strict x size")
    assert passes4(cand(**{"strict x size": ([0.6, 0.2], [0.3, 0.3], [0, 0], [0, 0], [30, 30])}), dict(BASE, references="primary only"), "strict x size")


def test_decision_set_is_firm_first_then_conditional_and_never_the_control():
    lenient_only = {"strict x content": ([0.6, 0.6], [0.3, 0.3], [0, 0], [5, 5], [30, 30]), "strict x size": ([0.6, 0.6], [0.3, 0.3], [0, 0], [5, 5], [30, 30])}
    rows = {(1, "bachelor"): cand(), (2, "bachelor"): cand(**lenient_only), (3, "bachelor"): cand(control=True)}
    df = pd.DataFrame(rows).T
    members, kind = base_set(df)
    assert kind == "firm" and members == [(1, "bachelor")]
    members, kind = base_set(df.drop(index=[(1, "bachelor")]))
    assert kind == "conditional" and members == [(2, "bachelor")]


def test_every_factor_is_in_a_cache_key_or_handled_in_the_loop():
    handled = set(VALUE_KEYS) | set(GATE_KEYS) | {"feasibility_value"}      # feasibility_value is applied when the score is formed
    assert set(FACTORS) == handled
    assert np.prod([len(v) for v in FACTORS.values()]) == 248_832
