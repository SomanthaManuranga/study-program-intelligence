"""Programme steps (programme_steps/RULES.md): checks on the committed outputs."""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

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
R = pd.read_csv(HERE / "results" / "step3_first_run" / "step3_related.csv", keep_default_na=False)
S2 = pd.read_csv(HERE / "results" / "step3_second_run" / "step3_kinds.csv", keep_default_na=False).set_index("name")
WI = json.loads((HERE / "results" / "step3_whatif.json").read_text(encoding="utf-8"))
V = pd.read_csv(HERE / "results" / "step3_whatif.csv").set_index("name")
EX = json.loads((HERE / "results" / "step3_example.json").read_text(encoding="utf-8"))
LAST, LATER = "would come to OTH anyway %", "exams after a first degree"
SUBJECT, GROUP = pd.read_csv(HERE / "step3_exams_subjects.csv").set_index("code"), pd.read_csv(HERE / "step3_exams_groups.csv").set_index("group")


def test_step3_list_is_step2_with_the_agreed_changes():
    before = set(zip(K.loc[K["left at"] == "", "kind"], K.loc[K["left at"] == "", "level"]))
    now = set(zip(S["kind"], S["level"]))
    assert before - now == {(226, "master")} and now - before == {(1001, "master"), (1002, "master"), (1003, "master")}
    assert len(S) == N3["kinds"] == 62 and S["name"].is_unique


def test_step3_kinds_follow_the_rule():
    assert all(N3["checks"].values()) and len(N3["checks"]) == 7
    total = S["students new to OTH"]
    assert ((total >= 20) == S["stays"]).all() and S["stays"].sum() == N3["stay"] == 62 - N3["leave"]
    assert (total - S["German new to OTH"] - S["international new to OTH"]).abs().max() < 0.002
    again = (S["German per Bavarian programme"] * S["place factor"] + S["international per programme"]) * (1 - S[LAST] / 100)
    assert ((again - total).abs() < 0.06).all()
    word = pd.cut(total, [0, 16, 20, 25, 1000], right=False, labels=["clearly below", "just below", "just above", "clearly above"])
    assert (word.astype(str) == S["size"]).all()


def test_step3_against_the_earlier_runs():
    now = S.merge(R, on=["kind", "level"], validate="1:1")
    assert len(now) == 62 and ((now["first run"] - now["step 3"]).abs() < 0.002).all()
    x = S.set_index("name")
    assert ((x["second run"] - S2["students new to OTH"].reindex(x.index)).abs() < 0.002).all()
    ba = x["level"] == "bachelor"                                          # the third run changed only the masters
    assert ba.sum() == 25 and ((x["students new to OTH"] - x["second run"])[ba].abs() < 0.002).all()
    for run in ("first", "second"):
        was = x[f"{run} run"] >= 20
        assert set(x.index[was & ~x["stays"]]) == set(N3[f"leave since the {run} run"]) and not (~was & x["stays"]).any() and was.sum() == N3[f"stay in the {run} run"]


def test_step3_germans_who_start_a_master():
    assert len(SUBJECT) == 55 and set(SUBJECT["group"]) == set(GROUP.index) and not (SUBJECT[LATER] > SUBJECT["exams"]).any()
    assert (GROUP[LATER] < GROUP["exams"]).all() and (GROUP["German master exams"] < GROUP["German exams"]).all() and (GROUP["German exams"] < GROUP["exams"]).all()
    part = (GROUP["German master exams"] / GROUP["German exams"]) / (GROUP[LATER] / GROUP["exams"])
    start = 100 * SUBJECT[LATER] / SUBJECT["exams"] * SUBJECT["group"].map(part) / 0.93
    assert round(start["SF079"], 1) == 44.8 and round(start["SF277"], 1) == 23.6        # the two examples of RULES.md, section 11
    assert abs(start["SF079"] - 100 * 2210 / 4075 * (6330 / 17227) / (10989 / 22973) / 0.93) < 1e-9
    ma, col = S[S["level"] == "master"].set_index("name"), "start a master per 100 German exams"
    assert pd.to_numeric(ma[col]).between(start.min(), start.max()).all() and (S.loc[S["level"] == "bachelor", col] == "").all()
    for name, subject in (("Informatik MA", "SF079"), ("Wirtschaftsinformatik MA", "SF277")):
        e = EX[name]
        assert abs(e["start a master per 100 German exams, main subject"] - start[subject]) < 0.06
        assert (e["exams of the subject in Bavaria 2024, everybody"], e["of these after a first degree"]) == tuple(SUBJECT.loc[subject, ["exams", LATER]])
    e = EX["Informatik MA"]                                                # nearly only Informatik, so one subject is enough
    assert abs(e["German final exams of the subject in Bavaria"] * start["SF079"] / 100 / e["Bavarian master programmes of the subject"] - e["German per Bavarian programme"]) < 0.5


def test_step3_split_of_the_international_students():
    # Germany, study year 2024: beginners from abroad who want a bachelor or a master (Wissenschaft weltoffen 2026, page 42) per programme in the catalogue
    ba, ma, n_ba, n_ma = 33017, 53794, 9703, 10169
    factor = {"bachelor": ba / n_ba / ((ba + ma) / (n_ba + n_ma)), "master": ma / n_ma / ((ba + ma) / (n_ba + n_ma))}
    other = S["students new to OTH"] + S["international new to OTH"] * (S["level"].map(factor) - 1)
    assert ((other >= 20) == S["stays"]).all()


def test_step3_what_if_is_consistent():
    x = S.set_index("name")
    assert (V["rule"] - x["students new to OTH"].reindex(V.index)).abs().max() < 0.002
    for name in V.columns[3:]:
        assert int((V[name] >= 20).sum()) == WI[name]["stay"], name
    assert WI["limit: 15"]["stay"] == (S["students new to OTH"] >= 15).sum() and WI["limit: 25"]["stay"] == (S["students new to OTH"] >= 25).sum()
    cases = [c for c in WI if isinstance(WI[c], dict) and c != "the rule"]
    assert len(cases) == 18 and [c for c in cases if "IT-Sicherheit BA" in WI[c]["leave"]] == ["German numbers: 1.6 times lower"]
    assert sum("Informatik BA" in WI[c]["stay too"] for c in cases) == 5
    group = WI["start a master: one number per subject group"]
    assert (group["stay"], group["leave"], group["stay too"]) == (20, ["Business Analytics & AI MA"], ["Wirtschaftsinformatik MA"])
    assert (V["start a master: 50 per 100 exams in every subject"] - S2["students new to OTH"].reindex(V.index)).abs().max() < 0.002


def test_step3_examples_can_be_calculated_by_hand():
    x = S.set_index("name")
    for name, e in EX.items():
        assert e["students new to OTH"] == x.loc[name, "students new to OTH"]
        place = e["young people for OTH"] / e["young people for an average similar place"]
        assert abs(place - e["place factor"]) < 0.001
        assert abs((e["German per Bavarian programme"] * place + e["international per programme"]) * (1 - e[LAST] / 100) - e["students new to OTH"]) < 0.05
        assert abs(e["of the young people for OTH, would be at OTH anyway"] / e["young people for OTH"] * 100 - e[LAST]) < 0.05
        campus = (e["foreign students at the campus Amberg"] / e["programmes at the campus Amberg"]) / (e["foreign students in Germany"] / e["programmes in Germany"])
        assert abs(campus - e["campus factor"]) < 0.001
        assert abs(e["foreign beginners of the subject in Germany"] / e["programmes of the subject in Germany"] * campus - e["international per programme"]) < 0.2
        assert len(e["the similar places in Bavaria"]) == e["similar places in Bavaria"]
    e = EX["Informatik BA"]
    assert abs(e["German beginners of the subject in Bavaria"] / e["Bavarian bachelor programmes of the subject"] - e["German per Bavarian programme"]) < 0.5


def test_step3_distance_model_on_a_small_case():
    pytest.importorskip("pypdf")                                           # imported by the data modules behind step 3
    from programme_steps.step3 import distance_model
    people = pd.DataFrame({"mass": [100.0, 300.0], "lat": [49.0, 50.0], "lon": [11.0, 12.0]})
    places, pull, oth, new = np.array([[49.0, 11.0], [50.0, 11.0]]), np.array([1.0, 0.5]), np.array([False, True]), (49.5, 11.5)

    def reach(a, b, w):
        p = math.pi / 180
        h = math.sin((b[0] - a[0]) * p / 2) ** 2 + math.cos(a[0] * p) * math.cos(b[0] * p) * math.sin((b[1] - a[1]) * p / 2) ** 2
        return w * max(2 * 6371 * math.asin(math.sqrt(h)), 5) ** -1.6
    chosen = anyway = 0.0
    for r in people.itertuples():
        f, own = [reach((r.lat, r.lon), q, w) for q, w in zip(places, pull)], reach((r.lat, r.lon), new, 1.0)
        chosen += r.mass * own / (sum(f) + own)
        anyway += r.mass * own / (sum(f) + own) * f[1] / sum(f)
    m = distance_model(people, places, pull, oth, [new], 1.6, 5.0)
    assert abs(m["new"] - chosen) < 1e-6 and abs(m["from OTH"] - anyway / chosen) < 1e-9
    assert abs(m["new"] + m["places"].sum() - 400) < 1e-6                  # everybody chooses exactly one place


def test_step3_report_uses_the_counted_numbers():
    text = (HERE / "STEP3.md").read_text(encoding="utf-8")
    flat = " ".join(text.split())
    stay, leave = text.split("programmes that stay\n")[1].split("programmes that leave\n")
    for r in S.to_dict("records"):
        line = f"| {r['name']} | {r['German new to OTH']:.1f} | {r['international new to OTH']:.1f} | **{r['students new to OTH']:.1f}** | {r['second run']:.1f} | {r['size']} |"
        assert line in (stay if r["stays"] else leave), r["name"]
    assert f"{N3['stay']} of the 62 programmes" in flat and f"{N3['leave']} leave" in flat and f"and {N3['stay with thin data']} of the {N3['stay']}." in flat
    assert f"only {N3['stay if the German numbers are 1.6 times too high']} programmes stay" in flat
    for name in N3["leave since the first run"]:
        x, old = S.set_index("name").loc[name], S2.loc[name]
        if x["level"] == "master":
            assert f"| {name} | 50 | {float(x['start a master per 100 German exams']):.1f} | {old['German per Bavarian programme']:.1f} | {x['German per Bavarian programme']:.1f} | {old['students new to OTH']:.1f} | **{x['students new to OTH']:.1f}** |" in text
            continue
        assert f"| {name} | {x['first run']:.1f} | {V.loc[name, 'OTH programmes: only the closest']:.1f} | {V.loc[name, 'place: Amberg or Weiden, whichever is nearer']:.1f} | **{x['students new to OTH']:.1f}** |" in text
    for case in (c for c in WI if isinstance(WI[c], dict) and c != "the rule"):
        n = [f"{(V.loc[p, case] if case in V.columns else V.loc[p, 'rule']):.1f}" for p in ("IT-Sicherheit BA", "Informatik BA")]
        assert f"| {WI[case]['stay']} | {n[0]} | {n[1]} |" in text, case
    for e in EX.values():
        assert f"**{e['students new to OTH']:.1f}** (" in text and f"x {e['place factor']:.2f} |" in text and f"| + {e['international per programme']:.1f} |" in text


def test_step3_rule_was_written_before_the_run():
    rules = (HERE / "RULES.md").read_text(encoding="utf-8")
    assert "## 10. Corrected rule of step 3 (this one counts)" in rules and "## 11. Corrected number for masters" in rules and "with and without" not in rules.split("## 5.")[0]
