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


N3 = json.loads((HERE / "results" / "step3.json").read_text(encoding="utf-8"))
S = pd.read_csv(HERE / "results" / "step3_kinds.csv", keep_default_na=False)


def test_step3_list_is_step2_with_the_agreed_changes():
    before = set(zip(K.loc[K["left at"] == "", "kind"], K.loc[K["left at"] == "", "level"]))
    now = set(zip(S["kind"], S["level"]))
    assert before - now == {(226, "master")} and now - before == {(1001, "master"), (1002, "master"), (1003, "master")}
    assert len(S) == N3["kinds"] == 62 and S["name"].is_unique


def test_step3_kinds_follow_the_rule():
    assert all(N3["checks"].values()) and len(N3["checks"]) == 5
    total = S["students new to OTH"]
    assert ((total >= 20) == S["stays"]).all() and S["stays"].sum() == N3["stay"] == 62 - N3["leave"]
    assert (total - S["German new to OTH"] - S["international new to OTH"]).abs().max() < 0.002
    again = (S["German per Bavarian programme"] * S["place factor"] + S["international per programme"]) * (1 - S["from the closest OTH programme %"] / 100)
    assert ((again - total).abs() < 0.06).all()
    word = pd.cut(total, [0, 16, 20, 25, 1000], right=False, labels=["clearly below", "just below", "just above", "clearly above"])
    assert (word.astype(str) == S["size"]).all()


def test_step3_report_uses_the_counted_numbers():
    text = (HERE / "STEP3.md").read_text(encoding="utf-8")
    for r in S.to_dict("records"):
        assert f"| {r['name']} | {r['German new to OTH']:.1f} | {r['international new to OTH']:.1f} | **{r['students new to OTH']:.1f}** | {r['size']} |" in text
    assert f"{N3['stay']} of the 62 kinds" in text and f"only {N3['stay if the German numbers are 1.6 times too high']} of the 31 kinds stay" in text
    assert f"{N3['stay with thin data']} of the 31 have thin data" in text


N3R = json.loads((HERE / "results" / "step3_related.json").read_text(encoding="utf-8"))
R = pd.read_csv(HERE / "results" / "step3_related.csv", keep_default_na=False)
A, B, C_ = "A related, one place per city", "B related, each on its own", "C related, both sides"


def test_step3_extra_test_follows_the_rule():
    assert all(N3R["checks"].values()) and len(R) == 62
    now = R.merge(S, on=["kind", "level"], validate="1:1")
    assert ((now["step 3"] - now["students new to OTH"]).abs() < 0.002).all() and (now["stays in step 3"] == now["stays"]).all()
    assert (R[A] <= R["step 3"]).all() and (R[B] <= R[A]).all()
    assert (R["below 20 with all related OTH programmes"] == ((R["step 3"] >= 20) & (R[A] < 20))).all()
    assert [int((R[x] >= 20).sum()) for x in (A, B, C_)] == [N3R["stay in A"], N3R["stay in B"], N3R["stay in C"]]


def test_step3_extra_test_report_uses_the_counted_numbers():
    text = (HERE / "STEP3.md").read_text(encoding="utf-8")
    for r in R[(R["step 3"] - R[A]) >= 0.05].to_dict("records"):
        assert f"| {r['name']} | {r['step 3']:.1f} | {r[A]:.1f} | {r[B]:.1f} | {r[C_]:.1f} |" in text
    assert all(name in text for name in N3R["fall below 20 in A"]) and len(N3R["fall below 20 in A"]) == 4


def test_step3_warning_is_on_the_four_kinds_of_the_extra_test():
    text = (HERE / "STEP3.md").read_text(encoding="utf-8")
    table = text.split("## The 31 kinds that stay")[1].split("## The 31 kinds that leave")[0]
    warned = {line.split("|")[1].strip() for line in table.splitlines() if "**warning**" in line}
    assert warned == set(N3R["fall below 20 in A"]) and len(warned) == 4
    rules = (HERE / "RULES.md").read_text(encoding="utf-8").split("### Decision after the test")[1]
    assert all(name in rules for name in warned)
    assert f"{S.set_index('name').loc['Business Analytics & Data Science BA', 'German per Bavarian programme']:.0f} German beginners per programme" in " ".join(text.split())
