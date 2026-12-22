"""Simplified analysis, version 2 (docs/criteria_simple_v2.md): the committed tables keep the fixed rules."""
import json
from pathlib import Path

import pandas as pd

RES = Path(__file__).resolve().parents[1] / "results" / "simple_v2"
T = pd.read_csv(RES / "ranking.csv")
L = pd.read_csv(RES / "robustness_long.csv")
C = pd.read_csv(RES / "combinations.csv")
S = json.loads((RES / "summary.json").read_text(encoding="utf-8"))


def test_only_programmes_that_keep_the_rules_have_a_place():
    ok = T[T["place"].notna()]
    assert (ok["taught min %"] >= 40).all() and (ok["taught max %"] <= 80).all()
    assert (ok["new staff credits"] <= 45).all() and (ok["lab credits"] == 0).all()
    assert T.loc[T["place"].isna(), "broken rule"].notna().all() and ok["broken rule"].isna().all()


def test_main_ranking_and_every_table_agree():
    assert ok_order() == ["IT-Sicherheit BA", "Informatik BA", "Technische Informatik BA", "Embedded Systems BA"]
    main = L[L["setting"].str.contains("main")]
    assert main["table"].nunique() == 5
    for _, g in main.groupby("table"):
        assert g.sort_values("place")["programme"].tolist() == T[T["place"].notna()].sort_values("place")["programme"].tolist()


def ok_order():
    return T.sort_values("place")["programme"].head(4).tolist()


def test_no_unchecked_programme_above_the_fifth_place():
    assert T.loc[~T["checked"], "score"].max() < T.loc[T["place"] == 5, "score"].iloc[0]


def test_combinations():
    assert len(C) == 320 and not C.duplicated(["weight of students", "students", "jobs", "comparison", "credits", "electives"]).any()
    share = (C["first"] == "IT-Sicherheit BA").mean()
    assert abs(share - S["first in combinations"]["IT-Sicherheit BA"]) < 1e-3 and S["clear"] == (share >= 0.8)
