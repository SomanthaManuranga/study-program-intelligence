"""Numbers and figures of the written report (Report/AI_Project_Report), taken from the result files.

    python -m programme_steps.report          # from the repository root; needs the project's data/ folder

Writes Report/AI_Project_Report/numbers.tex (one LaTeX command per number, so no number is typed by hand) and
three small result files in programme_steps/results/: report_similarity.csv and report_vector.csv (worked example of the
similarity) and report_cleaning.json (what the cleaning of the catalogue removed). The map of all programmes and the
numbers of rounds 1 and 2 (report_round1.json, report_round2.json) come from programme_steps/report_map.py, which takes longer.
"""

from __future__ import annotations

import json

import pandas as pd

from .step1 import HERE, INTERIM, RES, catalogue

OUT = HERE.parent / "Report" / "AI_Project_Report"
LEAD, SECOND, SAFER, MEDIA = "Embedded Systems BA", "Visual Computing MA", "IT-Sicherheit BA", "Online-Medien BA"
READER = {"read": 30, "good": 22, "target": 24}      # AI reader's check of random groups: docs/funnel_run2_notes.md, criterion G9
EXAMPLE = 78846185                      # Embedded Systems Engineering B.Sc., Freiburg
COMPARED = {73424450: "Embedded Systems, master, TU Chemnitz", 73423928: "Embedded Systems Design, master, HS Bremerhaven"}
TITLES = (("Elektrotechnik Bachelor", "Kiel"), ("Elektro- und Informationstechnik Bachelor of Engineering", "Amberg, Oberpfalz"), ("Informatik Bachelor of Science", "Bonn"), ("Soziale Arbeit Bachelor", "Osnabrück"))


def similarity() -> pd.DataFrame:
    """Cosine similarity of the example programme to six other full-time programmes (texts of the grouping)."""
    import numpy as np
    o = pd.read_csv(INTERIM / "funnel2_offer_types.csv", usecols=["programme_id", "title", "institution", "city", "level", "full_time", "type"])
    e = np.load(INTERIM / "funnel2_embeddings.npy")
    o["similarity"] = e @ e[o.index[o["programme_id"] == EXAMPLE][0]]
    f = o[o["full_time"]]
    rows = [f[f["programme_id"] == i].iloc[0] for i in COMPARED] + [f[(f["title"] == t) & (f["city"] == c)].iloc[0] for t, c in TITLES]
    return pd.DataFrame(rows).drop(columns="full_time").sort_values("similarity", ascending=False).round({"similarity": 6})


def vector() -> pd.DataFrame:
    """The sample calculation: five of the 768 numbers of the example and of the first compared programme, and their products."""
    import numpy as np
    ids = pd.read_csv(INTERIM / "funnel2_offer_types.csv", usecols=["programme_id"])["programme_id"]
    e = np.load(INTERIM / "funnel2_embeddings.npy")
    a, b = (e[ids.index[ids == i][0]].astype(float) for i in (EXAMPLE, next(iter(COMPARED))))
    at = [0, 1, 2, 3, e.shape[1] - 1]
    t = pd.DataFrame({"position": [i + 1 for i in at], "example": a[at], "compared": b[at], "product": (a * b)[at]}).round(6)
    return pd.concat([t, pd.DataFrame([{"position": "sum", "product": round(float(a @ b), 6)}])], ignore_index=True)


def cleaning() -> dict[str, int]:
    """What the three rounds of cleaning removed from the catalogue (the rules of step 1)."""
    hits, c = catalogue()
    degree, germany = c["degree"].isin(["Bachelor/Bakkalaureus", "Master"]), c["country"] == "Deutschland"
    o = pd.read_csv(INTERIM / "funnel2_offer_types.csv", usecols=["institution", "level", "study_form", "full_time"])
    f, form = o[o["full_time"]], o["study_form"].value_counts()
    part, distance = int(form["Teilzeitstudium"]), int(form["Fernstudium"])
    return {"search results": hits, "other degree": int((~degree).sum()), "not in Germany": int((degree & ~germany).sum()), "part-time": part, "distance": distance,
            "other form": int((~o["full_time"]).sum()) - part - distance, "universities": int(f["institution"].nunique()), "bachelor": int(f["level"].eq("bachelor").sum()), "master": int(f["level"].eq("master").sum())}


def numbers() -> dict[str, str]:
    one, two = (json.loads((RES / f"step{i}.json").read_text(encoding="utf-8")) for i in (1, 2))
    clean = json.loads((RES / "report_cleaning.json").read_text(encoding="utf-8"))
    entries, german, every, offers = (one[k] for k in ("catalogue entries", "bachelor and master in Germany", "all offers", "full-time offers"))
    assert clean["search results"] == one["catalogue lines"] and clean["other degree"] + clean["not in Germany"] == entries - german and clean["bachelor"] + clean["master"] == offers
    assert clean["part-time"] + clean["distance"] + clean["other form"] == every - offers
    kinds = pd.read_csv(RES / "step3_kinds.csv").set_index("name")
    jobs = pd.read_csv(RES / "step5_programmes.csv").set_index("programme")
    teach = pd.read_csv(RES / "step4_programmes.csv").set_index("programme")
    courses = pd.read_csv(RES / "step4_courses.csv")
    rank = pd.read_csv(RES / "step6_ranking.csv")
    main = rank[rank["students %"] == 50].set_index("programme")
    what_if = pd.read_csv(RES / "step3_whatif.csv").set_index("name").select_dtypes("number").drop(columns="kind")
    left, kinds_left = two["cases left at"], two["kinds left at"]
    after = [two["cases"]]
    for k in ("1 teacher training", "2 far from EMI, by computer", "3 already at OTH, by computer", "4 mixed group"):
        after.append(after[-1] - left[k])
    assert after[-1] == two["cases after point 4"]
    joined = two["kinds after joining"]
    read_field = joined - kinds_left["5 not EMI's field, by reading"]
    read_oth = read_field - kinds_left["6 same subject at OTH, by reading"]
    assert read_oth - kinds_left["7 not full-time at two universities"] == two["kinds"]
    added, merged = int(kinds["change"].eq("added").sum()), int(kinds["change"].eq("joined").sum())
    assert two["kinds"] + added - merged == len(kinds)
    vec = pd.read_csv(RES / "report_vector.csv").set_index("position")
    places = dict(zip(("First", "Second", "Third", "Fourth", "Last"), vec.index[:-1]))
    first = json.loads((RES / "report_round1.json").read_text(encoding="utf-8"))
    repeat = first["repeats"][0]
    assert first["programmes in stable groups"] + first["programmes left for round 2"] == offers
    second = json.loads((RES / "report_round2.json").read_text(encoding="utf-8"))
    start, out_of_reach = "Embedded Systems Engineering, bachelor, Universität Freiburg im Breisgau", second["joins"][-1]
    path = [j for j in second["joins"] if start in j["first"] + j["second"]]      # who joins the programme in Freiburg, in this order
    came = ("Freiburg", "Chemnitz", "Bremerhaven", "Duisburg", "Westsächsische", "Hamm-Lippstadt")
    assert len(path) == len(came) and all(any(c in x for x in j["first"] + j["second"]) for c, j in zip(came, path))
    assert all(j["joined"] for j in path[:-1]) and len(path[2]["single distances"]) == 4
    assert ["Freiburg" in path[2]["second"][0], "Freiburg" in path[2]["second"][1], "Chemnitz" in path[2]["second"][2], "Dortmund" in path[2]["second"][3]] == [True] * 4
    size = one["groups by kind"]
    assert not out_of_reach["joined"] and second["programmes"] == first["programmes left for round 2"] and second["groups"] == size["mid-sized"]["groups"] + size["rare"]["groups"]
    other = json.loads((HERE.parent / "results" / "final" / "embedding.json").read_text(encoding="utf-8"))
    low, high = teach.loc[LEAD, ["taught today %, lowest", "taught today %, highest"]]
    n = lambda x: f"{x:,.0f}"
    out = {
        "Entries": n(one["catalogue entries"]), "GermanOffers": n(one["bachelor and master in Germany"]), "Repeated": n(one["same university, title and degree removed"]),
        "AllOffers": n(one["all offers"]), "Offers": n(one["full-time offers"]), "Groups": n(one["groups"]), "InGroup": n(one["full-time offers in a group"]), "NoGroup": n(one["full-time offers without a group"]),
        "NoContent": n(one["offers in the group file without course content (title and subject only)"]),
        "SearchHits": n(clean["search results"]), "OtherDegree": n(clean["other degree"]), "Abroad": n(clean["not in Germany"]), "NotGerman": n(entries - german), "NotFullTime": n(every - offers),
        "PartTime": n(clean["part-time"]), "Distance": n(clean["distance"]), "OtherForm": n(clean["other form"]), "Universities": n(clean["universities"]),
        "OffersBachelor": n(clean["bachelor"]), "OffersMaster": n(clean["master"]), "Hidden": n(one["possible hidden doubles, full-time"]),
        "BarGerman": f"{german / entries:.3f}", "BarAll": f"{every / entries:.3f}", "BarOffers": f"{offers / entries:.3f}",
        "Cases": n(two["cases"]), "OutTeacher": n(left["1 teacher training"]), "AfterTeacher": n(after[1]), "OutFar": n(left["2 far from EMI, by computer"]), "AfterFar": n(after[2]),
        "OutOth": n(left["3 already at OTH, by computer"]), "AfterOth": n(after[3]), "OutMixed": n(left["4 mixed group"]), "AfterMixed": n(after[4]), "Joined": n(joined),
        "OutField": n(kinds_left["5 not EMI's field, by reading"]), "AfterField": n(read_field), "OutSame": n(kinds_left["6 same subject at OTH, by reading"]), "AfterSame": n(read_oth),
        "OutFullTime": n(kinds_left["7 not full-time at two universities"]), "AfterFullTime": n(two["kinds"]), "Added": n(added), "Merged": n(merged),
        "Kinds": n(len(kinds)), "KindsBachelor": n(kinds["level"].eq("bachelor").sum()), "KindsMaster": n(kinds["level"].eq("master").sum()), "KindsProgrammes": n(kinds["full-time programmes"].sum()),
        "GoodKinds": n(two["reading R1"]["good"]), "MixedKinds": n(two["reading R1"]["mixed"]),
        "Stay": n(kinds["stays"].sum()), "StayAtFifteen": n(kinds["students new to OTH"].ge(15).sum()), "StayAtTwentyFive": n(kinds["students new to OTH"].ge(25).sum()),
        "Taught": n(teach["answer"].eq("yes").sum()), "Courses": n(len(courses)), "Handbooks": n(courses["handbook"].nunique()),
        "LeadStudents": f"{kinds.at[LEAD, 'students new to OTH']:.1f}", "LeadJobs": f"{jobs.at[LEAD, 'job growth 2025 to 2035 %']:.1f}", "LeadLow": n(low), "LeadHigh": n(high), "LeadScore": f"{main.at[LEAD, 'score']:.2f}",
        "SecondStudents": f"{kinds.at[SECOND, 'students new to OTH']:.1f}", "SecondScore": f"{main.at[SECOND, 'score']:.2f}", "GapScore": f"{main.at[LEAD, 'score'] - main.at[SECOND, 'score']:.2f}",
        "SaferStudents": f"{kinds.at[SAFER, 'students new to OTH']:.1f}", "SaferScore": f"{main.at[SAFER, 'score']:.2f}", "MediaScore": f"{main.at[MEDIA, 'score']:.2f}",
        "Tests": n(what_if.shape[1] - 1),
    }
    out |= {"RoundOne": n(first["groups of round 1"]), "Stable": n(first["stable groups"]), "InStable": n(first["programmes in stable groups"]), "RoundTwo": n(first["programmes left for round 2"]),
            "OldGroup": n(repeat["old group"]), "NewGroup": n(repeat["new group"]), "InBoth": n(repeat["in both"]), "InEither": n(repeat["in at least one"]),
            "Agreement": n(100 * repeat["agreement"]), "MeanAgreement": n(100 * first["mean agreement"])}
    out |= {"Limit": f"{second['limit']:.3f}", "LimitExact": f"{second['limit']:.4f}",
            "LeadSize": n(second["size"]), "LeadUniversities": n(second["universities"]), "Middle": n(size["mid-sized"]["groups"]), "InMiddle": n(size["mid-sized"]["full-time offers"]),
            "Small": n(size["rare"]["groups"]), "InSmall": n(size["rare"]["full-time offers"]), "ShareInGroup": n(100 * one["full-time offers in a group"] / offers),
            "GroupsRead": n(READER["read"]), "GroupsGood": n(READER["good"]), "GroupsTarget": n(READER["target"]), "SecondModelKinds": n(other["kinds compared"]), "SecondModelFound": n(other["found again"])}
    out |= {f"Join{k}": f"{j['distance']:.4f}" for k, j in zip(("A", "B", "C", "D", "E", "F"), path)}
    out |= {f"Dist{k}": f"{v:.4f}" for k, v in zip(("A", "B", "C", "D"), path[2]["single distances"])}
    out |= {f"Near{k}": f"{1 - v:.4f}" for k, v in zip(("A", "B", "C", "D"), path[2]["single distances"])}
    for k, i in places.items():
        out |= {f"Vec{k}": f"{vec.at[i, 'example']:.3f}", f"Other{k}": f"{vec.at[i, 'compared']:.3f}", f"Product{k}": f"{vec.at[i, 'product']:z.4f}"}
    out["Numbers"] = places["Last"]
    return out


def tex(values: dict[str, str]) -> str:
    return "% Made by programme_steps/report.py from the result files. Do not edit.\n" + "".join(f"\\newcommand{{\\n{k}}}{{{v.replace(',', '{,}')}}}\n" for k, v in values.items())


def main() -> None:
    s = similarity()
    s.to_csv(RES / "report_similarity.csv", index=False, encoding="utf-8", lineterminator="\n")
    vector().to_csv(RES / "report_vector.csv", index=False, encoding="utf-8", lineterminator="\n")
    (RES / "report_cleaning.json").write_text(json.dumps(cleaning(), indent=1) + "\n", encoding="utf-8", newline="\n")
    values = numbers() | {f"Sim{k}": f"{v:.3f}" for k, v in zip(("A", "B", "C", "D", "E", "F"), s["similarity"])}
    (OUT / "numbers.tex").write_text(tex(values), encoding="utf-8", newline="\n")
    print(s.to_string(), "\n", json.dumps(values, indent=0))


if __name__ == "__main__":
    main()
