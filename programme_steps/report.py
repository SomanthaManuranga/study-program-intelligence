"""Numbers and figures of the written report (Report/AI_Project_Report), taken from the result files.

    python -m programme_steps.report          # from the repository root; needs the project's data/ folder

Writes Report/AI_Project_Report/numbers.tex (one LaTeX command per number, so no number is typed by hand) and
programme_steps/results/report_similarity.csv (the worked example of section 3).
"""

from __future__ import annotations

import json

import pandas as pd

from .step1 import HERE, INTERIM, RES

OUT = HERE.parent / "Report" / "AI_Project_Report"
LEAD, SECOND, SAFER, MEDIA = "Embedded Systems BA", "Visual Computing MA", "IT-Sicherheit BA", "Online-Medien BA"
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


def numbers() -> dict[str, str]:
    one, two = (json.loads((RES / f"step{i}.json").read_text(encoding="utf-8")) for i in (1, 2))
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
    low, high = teach.loc[LEAD, ["taught today %, lowest", "taught today %, highest"]]
    n = lambda x: f"{x:,.0f}"
    out = {
        "Entries": n(one["catalogue entries"]), "GermanOffers": n(one["bachelor and master in Germany"]), "Repeated": n(one["same university, title and degree removed"]),
        "AllOffers": n(one["all offers"]), "Offers": n(one["full-time offers"]), "Groups": n(one["groups"]), "InGroup": n(one["full-time offers in a group"]), "NoGroup": n(one["full-time offers without a group"]),
        "NoContent": n(one["offers in the group file without course content (title and subject only)"]),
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
    return out


def tex(values: dict[str, str]) -> str:
    return "% Made by programme_steps/report.py from the result files. Do not edit.\n" + "".join(f"\\newcommand{{\\n{k}}}{{{v.replace(',', '{,}')}}}\n" for k, v in values.items())


def main() -> None:
    s = similarity()
    s.to_csv(RES / "report_similarity.csv", index=False, encoding="utf-8", lineterminator="\n")
    values = numbers() | {f"Sim{k}": f"{v:.3f}" for k, v in zip(("A", "B", "C", "D", "E", "F"), s["similarity"])}
    (OUT / "numbers.tex").write_text(tex(values), encoding="utf-8", newline="\n")
    print(s.to_string(), "\n", json.dumps(values, indent=0))


if __name__ == "__main__":
    main()
