"""Programme steps (programme_steps/RULES.md): checks on the committed outputs."""

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1] / "programme_steps"
N = json.loads((HERE / "results" / "step1.json").read_text(encoding="utf-8"))
G = pd.read_csv(HERE / "results" / "step1_groups.csv")


def test_step1_counts_add_up():
    assert all(N["checks"].values()) and len(N["checks"]) == 4
    assert N["bachelor and master in Germany"] - N["same university, title and degree removed"] == N["all offers"] == 19872
    assert N["full-time offers in a group"] + N["full-time offers without a group"] == N["full-time offers"] == 14902


def test_step1_groups():
    assert len(G) == N["groups"] == 824 and G["type"].is_unique
    assert G["full-time offers"].sum() == N["full-time offers in a group"]
    assert G["universities"].min() == N["fewest universities in a group"] >= 2
    assert (G["AI reader"] == "mixed").sum() == N["groups judged by an AI reader"]["mixed"]


def test_step1_report_uses_the_counted_numbers():
    text = (HERE / "STEP1.md").read_text(encoding="utf-8")
    for key in ("catalogue entries", "bachelor and master in Germany", "all offers", "full-time offers", "full-time offers in a group", "full-time offers without a group"):
        assert f"{N[key]:,}" in text, key


N2 = json.loads((HERE / "results" / "step2.json").read_text(encoding="utf-8"))
K = pd.read_csv(HERE / "results" / "step2_kinds.csv", keep_default_na=False)
C = pd.read_csv(HERE / "results" / "step2_cases.csv", keep_default_na=False)


def test_step2_counts_add_up():
    assert all(N2["checks"].values()) and len(N2["checks"]) == 4
    assert len(C) == N2["cases"] == 1285 and not C.duplicated(["group", "level"]).any()
    assert N2["cases"] - sum(list(N2["cases left at"].values())[:4]) == N2["cases after point 4"]
    assert N2["kinds after joining"] - sum(N2["kinds left at"].values()) == N2["kinds"] == (K["left at"] == "").sum()


def test_step2_kinds_follow_the_rule():
    left = K[K["left at"] == ""]
    assert (left["universities, full-time"] >= 2).all() and (left["OTH programmes in the groups"] == 0).all()
    assert set(left["EMI's field (AI mark)"]) == {"yes", "partly"} and (left["same subject at OTH"] == "").all()
    share = left["belong to the kind %"].astype(float)
    assert ((share >= 80) == (left["reading R1"] == "good")).all() and (left["reading R1"] == "mixed").sum() == N2["reading R1"]["mixed"]


def test_step2_report_uses_the_counted_numbers():
    text = (HERE / "STEP2.md").read_text(encoding="utf-8")
    rest = N2["cases"]
    for n in list(N2["cases left at"].values())[:4]:
        rest -= n
        assert f"| {n:,} | {rest:,}" in text
    assert f"{N2['kinds']} kinds are left" in text and f"{N2['reading R1']['good']} of {N2['kinds']} kinds are good" in text
