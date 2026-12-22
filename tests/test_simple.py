"""Simplified analysis (docs/criteria_simple.md): the committed list and the robustness table follow the rules."""
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parents[1]
D = pd.read_csv(REPO / "results" / "simple" / "order.csv")
V = pd.read_csv(REPO / "results" / "simple" / "robustness.csv").set_index("change")


def test_points_and_order():
    p = lambda c: 1 + 4 * (D[c] - D[c].min()) / (D[c].max() - D[c].min())
    s = 0.6 * p("new students 2032") + 0.4 * p("jobs to 2035 %")
    assert s.to_numpy() == pytest.approx(D["score"].to_numpy())
    assert D["score"].is_monotonic_decreasing


def test_every_kind_above_the_third_passer_is_checked():
    third = D.index[D["feasible"] == True][2]
    assert D.loc[:third, "feasible"].notna().all()


def test_feasible_means_all_limits_met():
    ok = D[D["feasible"] == True]
    assert (ok["taught min %"] >= 40).all() and (ok["taught max %"] <= 80).all()
    assert (ok["new staff credits"] <= 45).all() and (ok["lab credits"] == 0).all()


def test_first_programme_and_robustness():
    assert D.loc[D["feasible"] == True, "candidate"].iloc[0] == 159
    changes = V.drop(index="main")
    assert (changes["first"] == V.loc["main", "first"]).mean() >= 0.8
    assert V["above the first, not checked"].isna().all()


def test_marks_and_occupations_are_complete():
    m, o = pd.read_csv(REPO / "docs" / "simple_marks.csv"), pd.read_csv(REPO / "docs" / "simple_occupations.csv")
    assert len(m) == 175 and set(m["emi_field"]) == {"yes", "partly", "no"}
    assert set(D["candidate"]) <= set(o["candidate"])
    assert (o.groupby("candidate")["weight"].sum().round(6) == 1).all()
