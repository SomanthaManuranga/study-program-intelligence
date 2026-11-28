"""The final frame (docs/criteria_funnel_final.md, F6): electives are filled first from teachable ones."""

import pandas as pd

from study_program_intelligence.analysis.funnel_final import weights


def frame():
    g = pd.DataFrame({"kind": ["compulsory", "elective", "elective", "elective"], "ects": [100.0, 10.0, 20.0, 30.0]})
    r = pd.DataFrame({"covered": [True, True, False, False], "N": [False, False, True, False], "lab": [False, False, False, False]})
    return g, r


def test_teachable_electives_fill_first():
    g, r = frame()
    w = weights(g, r, 120.0, "teachable first")
    assert w.tolist() == [100.0, 20.0 / 3, 40.0 / 3, 0.0]          # 20 ECTS from the 30 teachable, split by ECTS; none from the other
    assert abs(w.sum() - 120.0) < 1e-9


def test_rest_from_unteachable_when_teachable_are_too_few():
    g, r = frame()
    w = weights(g, r, 150.0, "teachable first")
    assert w.tolist() == [100.0, 10.0, 20.0, 20.0]


def test_proportional_is_the_rule_as_written():
    g, r = frame()
    w = weights(g, r, 130.0, "proportional")
    assert w.tolist() == [100.0, 5.0, 10.0, 15.0]


def test_lab_electives_are_never_teachable():
    g, r = frame()
    r.loc[1, "lab"] = True
    w = weights(g, r, 120.0, "teachable first")
    assert w.tolist() == [100.0, 0.0, 20.0, 0.0]
