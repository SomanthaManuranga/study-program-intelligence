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
