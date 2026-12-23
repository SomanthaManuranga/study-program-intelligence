"""Final analysis (docs/criteria_final_analysis.md): checks on the committed outputs and the simulation."""

import json

import numpy as np
import pandas as pd
import pytest

from study_program_intelligence.joint import final as L
from study_program_intelligence.joint.common import REPO

RES = REPO / "results" / "final"
N = json.loads((RES / "numbers.json").read_text(encoding="utf-8"))
R = pd.read_csv(RES / "ranking.csv")
SIM = pd.read_csv(RES / "simulation.csv")
E = "error of the student number (factor, 90 %)"


def test_ranking_keeps_the_fixed_rules():
    k = R[R["keeps the rules"]]
    assert len(k) == N["funnel"]["keep the fixed rules"] and (k["taught min %"] >= 40).all() and (k["taught max %"] <= 80).all()
    assert (k["new staff credits"] <= 45).all() and (k["lab credits"] <= 1e-9).all()
    assert k.sort_values("score", ascending=False)["programme"].tolist() == [x["programme"] for x in N["ranking"]]


def test_no_unchecked_programme_above_the_first():
    first = R.loc[R["place"] == 1, "score"].iloc[0]
    assert (R.loc[~R["checked"], "score"] < first).all()


def test_recommendation_rule():
    share = N["combinations"]["share"]
    assert N["combinations"]["number"] == 320 and sum(N["combinations"]["first in"].values()) == 320
    assert N["recommended by the rule (first in at least 80 % of the combinations)"] == (share[N["first"]] >= 0.8)


def test_simulation_shares():
    assert SIM.groupby(E)["first"].sum().round(3).eq(1).all() and SIM.groupby(E)["in the first three"].sum().round(3).eq(3).all()
    x = SIM[SIM["programme"] == L.LEADER].set_index(E)["first"].sort_index()
    assert x.is_monotonic_decreasing                                        # a larger error makes the first place less certain


def test_simulation_without_errors_gives_the_ranking(monkeypatch):
    d = pd.DataFrame({"programme": list("abc"), "new students 2032": [10., 20., 30.], "new students 2032, German only": [10., 20., 30.], "new students today": [10., 20., 30.],
                      "new students 2032, full trend": [10., 20., 30.], "German trend %/yr": 0., "international trend %/yr": 0., "jobs to 2035 %": [1., 2., 3.]})
    monkeypatch.setattr(L, "FACTORS", (1.0001,))
    monkeypatch.setattr(L, "JOB_ERROR", 1e-6)
    s = L.simulate(d, np.array([True, True, False])).set_index("programme")["first"]
    assert s["b"] == 1 and "c" not in s.index


def test_crossing():
    s = pd.DataFrame({"programme": L.LEADER, E: [1.25, 1.5, 2., 3.], "first": [.9, .7, .5, .4]})
    assert L.crossing(s, .8) == pytest.approx(1.38, abs=.01) and L.crossing(s, .3) == "above 3.0" and L.crossing(s, .95) == "below 1.25"


def test_person_check_table():
    c = pd.read_csv(L.CHECK, encoding="utf-8-sig")
    assert c["row"].is_unique and c[["content in English", "our mark", "reason"]].notna().all().all()
    f = L.F.facts("offered")
    taught = f.loc[c["row"], "covered"].ne("no").to_numpy()
    assert ((c["our mark"] == "taught today").to_numpy() == taught).all()
