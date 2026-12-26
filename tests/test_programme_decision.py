"""Programme decision (programme_decision/RULES.md): checks on the committed outputs and the decision rule."""

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1] / "programme_decision"
N = json.loads((HERE / "results" / "numbers.json").read_text(encoding="utf-8"))
R = pd.read_csv(HERE / "results" / "ranking.csv")
C = pd.read_csv(HERE / "results" / "combinations.csv")
S = pd.read_csv(HERE / "results" / "tests.csv")
E = pd.read_csv(HERE / "results" / "random_errors.csv")
J = pd.read_csv(HERE / "inputs" / "jobs_2026.csv").set_index("kldb3")
OCC = pd.read_csv(HERE.parent / "docs" / "simple_occupations.csv")
points = lambda x: 1 + 4 * (x - x.min()) / (x.max() - x.min())


def test_four_rules():
    k = R[R["keeps the rules"]]
    assert len(R) == 66 and len(k) == N["funnel"]["keep all four rules"]
    assert (k["students 2032"] >= 20).all() and (k["taught min %"] >= 40).all() and (k["taught max %"] <= 80).all()
    assert (k["new staff credits"] <= 45).all() and (k["lab credits"] <= 1e-9).all()
    assert R.loc[~R["keeps the rules"], "why not"].notna().all()


def test_score_from_students_and_jobs():
    w = OCC.merge(J, left_on="kldb3", right_index=True)
    w["growth"] = 100 * (w["jobs_2035"] / w["jobs_2025"] - 1)
    v = w.groupby("candidate").apply(lambda g: pd.Series({"growth": (g["weight"] * g["growth"]).sum()}), include_groups=False)
    growth = R["candidate"].map(v["growth"])
    assert np.allclose(R["job growth to 2035 %"], growth, atol=.01)
    assert np.allclose(R["students 2032"], R["German students 2032"] + R["international students 2032"], atol=.01)
    assert np.allclose(R["score"], .5 * points(R["students 2032"]) + .5 * points(growth), atol=.01)


def test_no_uncompared_kind_above_the_first():
    first = R.loc[R["place"] == 1, "score"].iloc[0]
    assert (R.loc[~R["compared"] & (R["students 2032"] >= 20), "score"] < first).all()
    assert N["missed by the first grouping"]["score, best case of the occupation rule (232 and 431)"] < first


def test_tests_and_combinations_are_complete():
    assert len(C) == 840 and len(S) == 26 and not C.drop(columns=["first", "not compared and above the first"]).duplicated().any()
    assert np.allclose(E.groupby("error of the student number")["first"].sum(), 1, atol=.001)


def test_decision_follows_the_rule():
    top = R.loc[R["place"] == 1, "programme"].iloc[0]
    combos, draws = C["first"].value_counts(normalize=True), E[E["error of the student number"] == "25 %"].set_index("programme")["first"]
    assert N["first"] == top and N["decision"]["verdict"] == "no clear winner"
    assert combos.idxmax() != top                                                  # most often first in only one of the two tests
    best = pd.concat([combos, draws]).groupby(level=0).max()
    assert set(N["decision"]["programmes"]) == {top} | set(best[best >= .10].index)


def test_result_page_shows_the_numbers():
    text = (HERE / "RESULT.md").read_text(encoding="utf-8")
    assert "not a clear winner" in text
    for r in [r for r in N["ranking"] if r["place"] <= 8 or r["programme"] in ("IT-Sicherheit BA", "Film BA")]:
        line = next(x for x in text.splitlines() if x.startswith(f"| {int(r['place'])} | {r['programme']} |"))
        assert f"| {r['score']:.2f} |" in line and f"| {r['students 2032']:.0f} ({r['German students 2032']:.0f} + {r['international students 2032']:.0f}) |" in line
        assert abs(float(line.split("|")[5].replace("%", "")) - r["job growth to 2035 %"]) <= .0551


def test_result_page_shows_the_combinations():
    text = " ".join((HERE / "RESULT.md").read_text(encoding="utf-8").split())
    for p, share in C["first"].value_counts(normalize=True).head(6).items():
        shown = re.search(r"[|,] " + re.escape(p) + r"\s(\d+) %", text.split("| All 840 combinations ")[1])
        assert shown and abs(int(shown.group(1)) - 100 * share) <= .51, p


def test_health_check():
    h = json.loads((HERE / "results" / "health.json").read_text(encoding="utf-8"))
    assert [k[:2] for k, v in h.items() if "good" in v and not v["good"]] == ["H5", "H8"]       # reported in RESULT.md
    text = (HERE / "RESULT.md").read_text(encoding="utf-8")
    assert sum(line.startswith("| H") and "**no**" in line for line in text.splitlines()) == 2
    old = {r["programme"]: int(r["place"]) for r in json.loads((HERE / "results" / "first_version" / "numbers.json").read_text(encoding="utf-8"))["ranking"]}
    for line in text.splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) == 10 and cells[1].isdigit():
            assert int(cells[8]) == old[cells[2]], cells[2]
