"""Programme steps (programme_steps/RULES.md): checks on the committed outputs."""

import itertools
import json
import math
import re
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


# ---------------------------------------------------------------------------------------------- step 4

P4 = pd.read_csv(HERE / "results" / "step4_programmes.csv", keep_default_na=False).set_index("programme")
C4 = pd.read_csv(HERE / "results" / "step4_courses.csv", keep_default_na=False)
BEFORE4 = HERE / "results" / "step4_before_check"
D4 = pd.read_csv(BEFORE4 / "step4_to_decide.csv", keep_default_na=False)
H4 = pd.read_csv(HERE / "results" / "step4_person_check.csv", keep_default_na=False)
W4 = pd.read_csv(HERE / "results" / "step4_what_if.csv", keep_default_na=False).set_index("assumption")
N4 = json.loads((HERE / "results" / "step4_result.json").read_text(encoding="utf-8"))
O4 = json.loads((BEFORE4 / "step4_result.json").read_text(encoding="utf-8"))
RESULTS4 = ["taught today", "an existing lecturer could teach it", "needs a new professor", "needs a laboratory EMI lacks"]


def by_hand(g, column):
    """Share taught today, credits for a new professor and for a laboratory, from the committed list of courses only (RULES.md, section 12)."""
    size = 165 if g["level"].iloc[0] == "bachelor" else 60
    must = g[g["kind"].eq("compulsory")].groupby(column)["ects"].sum().reindex(RESULTS4, fill_value=0.0)
    free = g[g["kind"].eq("elective")].groupby(column)["ects"].sum().reindex(RESULTS4, fill_value=0.0)
    left = max(size - must.sum(), 0)
    for pool in (RESULTS4[:2], RESULTS4[2:]):
        take = min(left, free[pool].sum())
        if take > 0:
            must[pool] += free[pool] * take / free[pool].sum()
            left -= take
    share = must / must.sum()
    return 100 * share.iloc[0], share.iloc[2] * size, share.iloc[3] * size


def test_step4_is_about_the_20_programmes_of_step3():
    assert set(P4.index) == set(S.loc[S["stays"], "name"]) and len(P4) == 20
    now = S.set_index("name").loc[P4.index, "students new to OTH"]
    assert (P4["students new to OTH"].astype(float) - now).abs().max() < 0.06


def test_step4_checks():
    c = N4["checks"]
    assert c["A earlier numbers again, largest difference"] <= 0.05 and c["B errors in the answers"] == 0 and c["C new handbooks add up and are described"]
    assert c["E names of universities in the sheets"] == 0 and c["F simple code, largest difference"] <= 0.05


def test_step4_every_course_is_read_twice():
    assert len(C4) == N4["courses"] == 906 and C4["handbook"].nunique() == N4["handbooks"] == 25 and C4["course no."].is_unique
    assert set(C4["reading 1"]) | set(C4["reading 2"]) <= set(RESULTS4)
    assert ((C4["reading 1"] == C4["reading 2"]) == C4["agree"].astype(str).eq("True")).all()
    assert N4["courses where the readings differ"] == (C4["reading 1"] != C4["reading 2"]).sum()
    assert round(100 * (C4["reading 1"] == C4["reading 2"]).mean(), 1) == N4["checks"]["D readings agree %"]


def test_step4_numbers_again_from_the_list_of_courses():
    """All numbers and all answers once more, only from the committed list of courses, with every mix of the two readings: before the check and with the answers of the person."""
    person = C4["answer of the person"]
    checked = C4.assign(**{k: C4[k].where(person.eq(""), person) for k in ("reading 1", "reading 2")})
    before = pd.read_csv(BEFORE4 / "step4_programmes.csv", dtype=str, keep_default_na=False).set_index("programme")
    for name, g, r in [(n, g, t.loc[n]) for c, t in ((C4, before), (checked, P4)) for n, g in c.groupby("programme")]:
        v, mixes = {k: [by_hand(x, k) for _, x in g.groupby("handbook")] for k in ("reading 1", "reading 2")}, []
        for _, x in g.groupby("handbook"):
            differ = x.index[x["reading 1"] != x["reading 2"]]
            mixes.append([by_hand(x.assign(mix=x["reading 1"].where(~x.index.isin(pick), x["reading 2"])), "mix") for n in range(len(differ) + 1) for pick in itertools.combinations(differ, n)])
        for k in ("reading 1", "reading 2"):
            shown = [float(x) for x in str(r[f"taught today %, {k}"]).split(" to ")]
            assert abs(shown[0] - min(x[0] for x in v[k])) < 0.06 and abs(shown[-1] - max(x[0] for x in v[k])) < 0.06, name
            assert abs(float(r[f"new professor credits, {k}"]) - max(x[1] for x in v[k])) < 0.06 and abs(float(r[f"laboratory credits, {k}"]) - max(x[2] for x in v[k])) < 0.06, name
        share = [x[0] for m in mixes for x in m]
        assert abs(float(r["taught today %, lowest"]) - min(share)) < 0.06 and abs(float(r["taught today %, highest"]) - max(share)) < 0.06, name
        good = [[39.99999 < x[0] < 80.00001 and x[1] < 45.00001 and x[2] == 0 for x in m] for m in mixes]
        assert r["answer"] == ("yes" if all(map(all, good)) else "open" if all(map(any, good)) else "no"), name


def test_step4_courses_to_decide_belong_to_open_programmes():
    assert set(D4["programme"]) == set(O4["open"]) and len(D4) == O4["courses to decide"] and (D4["reading 1"] != D4["reading 2"]).all()


def test_step4_answers_of_the_person():
    asked = pd.read_csv(HERE / "results" / "step4_check_courses.csv")
    assert H4["course no."].tolist() == asked["course no."].tolist() and (H4["name"] == "Soma").all() and H4["answer"].isin(["yes", "no"]).all()
    means = {"content": {"yes": RESULTS4[0], "no": RESULTS4[1]}, "lecturer": {"yes": RESULTS4[1], "no": RESULTS4[2]}, "laboratory": {"no": RESULTS4[3]}}
    c = C4.set_index("course no.")
    assert (c["answer of the person"] != "").sum() == 39 == N4["courses checked by a person"]
    for r in H4.itertuples():
        x = c.loc[r[4]]
        assert x["answer of the person"] == means[r.question][r.answer] and x["answer of the person"] in (x["reading 1"], x["reading 2"])
        assert r.part == 1 or x["reading 1"] == x["reading 2"] == x["answer of the person"]                 # part 2, and part 3 with 10 of 10
    one = c.loc[H4.loc[H4["part"] == 1, "course no."]]
    assert ((one["answer of the person"] == one["reading 2"]).sum(), (one["answer of the person"] == one["reading 1"]).sum()) == (20, 5)
    assert not N4["open"] and {p: P4.at[p, "answer"] for p in O4["open"]} == {"IT-Sicherheit BA": "yes", "Embedded Systems BA": "yes", "Game Design BA": "no", "Technische Informatik BA": "no",
                                                                            "Elektromobilität und autonomes Fahren BA": "no", "Business Analytics & AI MA": "no"}
    assert set(O4["yes"]) <= set(N4["yes"]) and set(O4["no"]) <= set(N4["no"])


def test_step4_how_firm_the_answers_of_the_person_are():
    """The table of STEP4.md: which answers turn a programme, tried on the list of courses."""
    person = C4["answer of the person"]
    used, row = C4["reading 2"].where(person.eq(""), person), H4.set_index("check no.")["course no."]
    other = {RESULTS4[0]: RESULTS4[1], RESULTS4[1]: RESULTS4[0]}
    def taught(handbook, turned, to=None):
        g = C4[C4["handbook"] == handbook]
        u = used[g.index].where(~g["course no."].isin(row[turned]), used[g.index].map(lambda x: to or other.get(x, x)))
        return by_hand(g.assign(mix=u), "mix")[0]
    assert abs(taught("159_bachelor_a", []) - 79.92) < 0.01 and all(abs(taught("159_bachelor_a", [i], RESULTS4[2]) - 80.04) < 0.01 for i in ("A7", "A8"))
    assert all(abs(taught("e235_embedded_systems_ba_b", [i]) - 81.2) < 0.06 for i in ("A23", "A24"))
    assert all(taught("e513_elektromobilitaet_und_autonomes_fahren_ba_a", [i]) < 79.45 for i in ("A11", "A13", "A14", "A16", "C3"))
    assert abs(taught("s425_business_analytics_ai_ma_a", ["A25"]) - 42.9) < 0.06
    assert max(taught("e199_game_design_ba_a", [i]) for i in ("A1", "A2")) < 40 < taught("e199_game_design_ba_a", ["A1", "A2"])
    assert min(taught("technische_informatik_ba_b", [i]) for i in ("A20", "A21", "C2")) > 80 and taught("technische_informatik_ba_b", ["A20", "A21"]) < 80 < min(taught("technische_informatik_ba_a", []), 81)


def test_step4_what_if_starts_with_the_rule():
    assert [int(W4.loc["the rule", k]) for k in ("yes", "open", "no")] == [len(N4[k]) for k in ("yes", "open", "no")]
    assert (W4[["yes", "open", "no"]].astype(int).sum(axis=1) == 20).all() and len(W4) == 12


def test_step4_report_uses_the_counted_numbers():
    text = (HERE / "STEP4.md").read_text(encoding="utf-8")
    thin = S.set_index("name")["thin data"]
    parts = dict(zip(("yes", "no"), re.split("### (?:Yes|No):", text)[1:]))
    for name, r in P4.iterrows():
        low, high = float(r["taught today %, lowest"]), float(r["taught today %, highest"])
        line = f"| {name}{' *' if thin[name] else ''} | {float(r['students new to OTH']):.1f} | {r['taught today %, reading 1']} | {r['taught today %, reading 2']} | {low:.1f}{'' if low == high else f' to {high:.1f}'} |"
        assert line in parts[r["answer"]], name
    for a, r in W4.iterrows():
        assert f"| {a} | {r['yes']} | {r['open']} | {r['no']} |" in text, a
    n, d = len(C4), N4["courses where the readings differ"]
    assert f"{n - d} of {n} courses ({N4['checks']['D readings agree %']} %)" in text and f"all {O4['mixes tried']:,} were" in " ".join(text.split())
    assert f"better for EMI in {N4['better for EMI in reading 2']} and worse in {N4['better for EMI in reading 1']}" in text
    assert f"{len(N4['yes'])} of the 20 programmes keep all three rules" in text and f"it was {len(O4['yes'])} yes, {len(O4['open'])} open and {len(O4['no'])} no" in text
    assert f"| 1 | {O4['courses to decide']} | they decided the {len(O4['open'])} open programmes |" in text and f"{N4['courses checked by a person']} of {n} courses" in text


def test_step4_list_for_the_check_by_a_person():
    k = pd.read_csv(HERE / "results" / "step4_check_courses.csv")
    assert k["part"].value_counts().to_dict() == {1: 25, 3: 10, 2: 4} and k["course no."].is_unique
    assert set(k.loc[k["part"] == 1, "course no."]) == set(D4["course no."])
    agree = C4.set_index("course no.").loc[k.loc[k["part"] == 3, "course no."]]
    assert (agree["reading 1"] == agree["reading 2"]).all()
    assert not any(w in " ".join(k.columns) for w in ("programme", "reading", "answer"))      # the page does not show them


def test_step4_rule_was_written_before_the_reading():
    rules = (HERE / "RULES.md").read_text(encoding="utf-8")
    assert "## 12. Exact rule of step 4" in rules and "### Correction after the first calculation" in rules


L5, J5 = pd.read_csv(HERE / "step5_links.csv"), pd.read_csv(HERE / "step5_jobs.csv").set_index("job group")
P5, T5 = (pd.read_csv(HERE / "results" / f).set_index("programme") for f in ("step5_programmes.csv", "step5_ten.csv"))


B5, C5 = pd.read_csv(HERE / "results" / "step5_before_check" / "step5_links.csv"), pd.read_csv(HERE / "results" / "step5_person_check.csv")


def test_step5_links_follow_the_check():
    def link(d, group="job group", share="weight"):
        return {n: list(zip(g[group], g[share].round(2))) for n, g in d.groupby("programme")}

    before, now = link(B5), link(L5)
    assert {n for n in now if now[n] != before[n]} == {"Visual Computing BA", "Visual Computing MA", "Online-Medien BA"}
    assert now["Visual Computing BA"] == now["Visual Computing MA"]
    kept = C5[C5["share in the new link %"].notna()].sort_values("place in the new link")
    answers = link(kept.assign(share=kept["share in the new link %"] / 100), share="share")
    assert {n for n in answers if answers[n] != now[n]} == {"Digital Engineering MA"}                       # close decision, not used (RULES.md, section 15)
    assert len(C5) == 57 and C5["mark in the file"].str.contains("NOT checked by a person").all() and C5["how"].str.contains("filled by an AI").all()


def test_step5_links_cover_all_kinds_with_the_fixed_weights():
    assert set(L5["programme"]) == set(S["name"]) and len(P5) == 62
    fixed = {1: [1.0], 2: [0.6, 0.4], 3: [0.5, 0.3, 0.2]}
    assert all(list(g["weight"]) == fixed[len(g)] for _, g in L5.groupby("programme", sort=False))
    named = L5[L5["job title"].notna()]
    assert set(named["programme"]) == set(T5.index) == set(N4["yes"])
    assert all(str(int(c))[:3] == str(g) and str(int(c))[4] in "34" for c, g in zip(named["code of the title"], named["job group"]))


def test_step5_growth_points_and_words():
    a, b = J5["forecast 2026: 2025"], J5["forecast 2026: 2035"]
    assert (J5[["forecast 2026: read twice", "forecast 2024: read twice"]] == "same").all().all()
    growth = {n: sum(w * (b[g] / a[g] - 1) * 100 for g, w in zip(d["job group"], d["weight"])) for n, d in L5.groupby("programme")}
    low, high, everyone = min(growth.values()), max(growth.values()), (b[0] / a[0] - 1) * 100
    for n, r in P5.iterrows():
        assert abs(r["job growth 2025 to 2035 %"] - growth[n]) < 1e-3 and abs(r["job points"] - (1 + 4 * (growth[n] - low) / (high - low))) < 1e-3
        assert r["word"] == ("strong" if growth[n] > 0 else "medium" if growth[n] > everyone else "weak"), n
    assert T5["word"].value_counts().to_dict() == {"strong": 6, "medium": 3, "weak": 1}


def test_step5_same_forecast_as_the_earlier_version():
    earlier = pd.read_csv(HERE.parent / "programme_decision" / "inputs" / "jobs_2026.csv").set_index("kldb3")
    both = J5.index.intersection(earlier.index)
    assert len(both) == 19
    assert (J5.loc[both, "forecast 2026: 2025"] == earlier.loc[both, "jobs_2025"]).all() and (J5.loc[both, "forecast 2026: 2035"] == earlier.loc[both, "jobs_2035"]).all()


def test_step5_report_uses_the_calculated_numbers():
    text = (HERE / "STEP5.md").read_text(encoding="utf-8")
    for n, r in T5.iterrows():
        growth = f"{r['job growth 2025 to 2035 %']:+.1f} %".replace("-", "−")
        assert f"| {n} | {growth} | {r['job points']:.2f} | **{r['word']}**{'' if r['firm'] == 'yes' else ' (not firm)'} |" in text, n


def test_step5_check_page_covers_the_ten_programmes_and_hides_the_result():
    x = json.loads((HERE / "step5_check_texts.json").read_text(encoding="utf-8"))
    assert sorted(p["name"] for p in x["programmes"]) == sorted(T5.index)
    for p in x["programmes"]:
        now, more = set(B5.loc[B5["programme"] == p["name"], "job group"].astype(str)), {g for g, _ in p["more"]}
        assert len(p["says"]) == 2 and not now & more and now | more <= set(x["groups"])
    shown = json.dumps(x, ensure_ascii=False) + (HERE / "step5_check.html").read_text(encoding="utf-8").split("<body>")[1]
    assert not re.search(r"[+−-]\d+[.,]\d+ ?%|2035|\b(strong|weak)\b", re.sub(r"</?strong>", "", shown))


R6, N6 = pd.read_csv(HERE / "results" / "step6_ranking.csv"), json.loads((HERE / "results" / "step6.json").read_text(encoding="utf-8"))


def test_step6_scores_and_places():
    students = S.set_index("name")["students new to OTH"]
    low, high = students.min(), students.max()
    assert len(R6) == 50 and set(R6["programme"]) == set(T5.index) and set(R6["students %"]) == {30, 40, 50, 60, 70}
    for _, t in R6.groupby("students %"):
        for r in t.to_dict("records"):
            points = 1 + 4 * (students[r["programme"]] - low) / (high - low)
            assert abs(r["student points"] - points) < 1e-3 and abs(r["job points"] - T5.at[r["programme"], "job points"]) < 1e-3
            assert abs(r["score"] - (r["students %"] * points + r["jobs %"] * r["job points"]) / 100) < 1e-3
        ranked = t[t["programme"] != "Film BA"].sort_values("score", ascending=False)
        assert t.loc[t["programme"] == "Film BA", "place"].isna().all() and ranked["place"].tolist() == list(range(1, 10))


def test_step6_word_follows_the_rule():
    first = R6[R6["place"] == 1].set_index("students %")["programme"].to_dict()
    assert {int(k): v for k, v in N6["first in each table (weight of the students)"].items()} == first and N6["first place, main table"] == first[50]
    assert N6["word"] == ("clear winner" if len(set(first.values())) == 1 else "leading option")
    main = R6[(R6["students %"] == 50) & R6["place"].notna()].sort_values("place")["score"].tolist()
    assert N6["too close to call"] == (main[0] - main[1] < 0.10)


def test_step6_report_uses_the_calculated_numbers():
    text = (HERE / "STEP6.md").read_text(encoding="utf-8")
    for r in R6.to_dict("records"):
        place = "no place" if pd.isna(r["place"]) else int(r["place"])
        assert f"| {place} | {r['programme']}{' *' if r['thin data'] else ''} | {r['student points']:.2f} | {r['job points']:.2f} | **{r['score']:.2f}** |" in text


def test_report_numbers_come_from_the_result_files():
    """Report: every number in numbers.tex is the number of the result files, and every number command in the text exists."""
    import re
    from programme_steps import report
    made = dict(re.findall(r"\\newcommand\{\\n(\w+)\}\{(.*)\}", (report.OUT / "numbers.tex").read_text(encoding="utf-8")))
    sims = pd.read_csv(report.RES / "report_similarity.csv")["similarity"]
    want = report.numbers() | {f"Sim{k}": f"{v:.3f}" for k, v in zip("ABCDEF", sims)}
    assert {k: v.replace("{,}", ",") for k, v in made.items()} == want
    text = "".join(f.read_text(encoding="utf-8") for f in sorted(report.OUT.glob("[0-9]_*.tex")))
    used = {m for m in re.findall(r"\\n([A-Z]\w*)", text)}
    assert used and used <= set(made)
    vec = pd.read_csv(report.RES / "report_vector.csv").set_index("position")["product"]
    assert abs(vec["sum"] - sims.iloc[0]) < 1e-5
    first = json.loads((report.RES / "report_round1.json").read_text(encoding="utf-8"))
    shares = [r["in both"] / r["in at least one"] for r in first["repeats"]]
    assert len(shares) == 10 and abs(sum(shares) / 10 - first["mean agreement"]) < 1e-3
    assert all(r["old group"] + r["new group"] - r["in both"] == r["in at least one"] for r in first["repeats"])
    second = json.loads((report.RES / "report_round2.json").read_text(encoding="utf-8"))
    for j in second["joins"]:
        assert abs(sum(j["single distances"]) / len(j["single distances"]) - j["distance"]) < 2e-4 and j["joined"] == (j["distance"] <= second["limit"])
