"""Simplified analysis, version 2: fixed rules, ranking of the programmes that keep them, robustness tables
(docs/criteria_simple_v2.md).

    python -m study_program_intelligence.joint.simple_tables        # after joint.simple

Fixed rules: new to OTH and EMI's field (the list of joint.simple), 40-80 % taught by courses in the timetables, at most
one professorship of new staff, no laboratory EMI lacks. Outputs: results/simple_v2/.
"""

from __future__ import annotations

import itertools
import json
import warnings

import numpy as np
import pandas as pd

from ..analysis import funnel_mark4 as M
from ..analysis.funnel_final import reference_figures
from . import frame2 as F
from .common import REPO
from .simple import CHECKED, STUDENTS, order, points

RES = REPO / "results" / "simple_v2"
ONLY = REPO / "docs" / "simple_timetable_only.csv"
PROF = F.PROF
CHECKED2 = {**CHECKED, (527, "master"): "E527 Quantum Engineering | MA", (195, "master"): "E195 Game Design | MA"}       # compared for the joint analysis, not linked in version 1
NAMES = {(159, "bachelor"): "IT-Sicherheit BA", (13, "bachelor"): "Informatik BA", (294, "bachelor"): "Technische Informatik BA", (235, "bachelor"): "Embedded Systems BA",
         (342, "bachelor"): "Business Analytics & Data Science BA", (189, "bachelor"): "Digital Engineering BA", (757, "bachelor"): "Games Engineering BA",
         (290, "bachelor"): "Medizinische Informatik BA", (283, "bachelor"): "Data Science BA", (507, "master"): "Visual Computing MA", (227, "bachelor"): "Computational Engineering BA",
         (279, "bachelor"): "Systems Engineering BA", (221, "bachelor"): "Robotik und Automatisierung BA", (513, "bachelor"): "Elektromobilität und autonomes Fahren BA",
         (308, "bachelor"): "Kommunikation und Soziale Medien BA", (527, "bachelor"): "Quantum Engineering BA", (199, "bachelor"): "Game Design BA", (159, "master"): "IT-Sicherheit MA",
         (13, "master"): "Informatik MA", (527, "master"): "Quantum Engineering MA", (195, "master"): "Game Design MA", (235, "master"): "Embedded Systems MA"}
STUDENT = {"no trend": "new students today", "half the trend": "new students 2032", "full trend": "new students 2032, full trend", "German students only": "new students 2032, German only"}
JOBS = {"forecast": "jobs to 2035 %", "past growth": "job history %/yr"}
MAIN = {"w": STUDENTS, "students": "half the trend", "jobs": "forecast", "low": 0.40, "high": 0.80, "staff": PROF, "lab": False,
        "basis": "offered", "marking": "lenient", "size": "content", "electives": "teachable first"}
TABLES = {
    "A weights": {"40 / 60": {"w": .4}, "50 / 50": {"w": .5}, "60 / 40 (main)": {}, "70 / 30": {"w": .7}, "80 / 20": {"w": .8}},
    "B overlap": {"30-80 %": {"low": .3}, "40-70 %": {"high": .7}, "40-80 % (main)": {}, "40-90 %": {"high": .9}, "50-80 %": {"low": .5}},
    "C new staff": {"none": {"staff": 0.}, "half a professorship": {"staff": PROF / 2}, "one professorship (main)": {}, "two professorships": {"staff": 2 * PROF}},
    "D students": {"no trend": {"students": "no trend"}, "half the trend (main)": {}, "full trend": {"students": "full trend"}, "German students only": {"students": "German students only"}},
    "E comparison and data": {"main": {}, "strict comparison": {"marking": "strict"}, "all handbook courses": {"basis": "all"}, "past job growth": {"jobs": "past growth"}, "missing laboratory allowed": {"lab": True}},
}


def figures() -> pd.DataFrame:
    """Overlap, new staff and lab per handbook; timetable courses without a handbook entry count (rule R2)."""
    ce, cat, only = M.cat_ects(), pd.read_csv(M.CAT_TABLE), pd.read_csv(ONLY)
    out = []
    for basis in ("offered", "all"):
        f = F.facts(basis)
        rows = only["row"]
        assert rows.isin(f.index).all() and (f.loc[rows, "covered"] == "no").all() and f.loc[rows].groupby("ref")["topic"].nunique().sum() == len(rows)     # a course covers one module per handbook
        f.loc[rows, "covered"] = "E1"
        for ref, g in f.reset_index().groupby("ref"):
            for mk, sz, el in itertools.product(("lenient", "strict"), ("content", "size"), ("teachable first", "proportional")):
                r = reference_figures(g.reset_index(drop=True), {"marking": mk, "size": sz, "electives": el, "assignments": 0.0}, ce, cat)
                out.append({"ref": ref, "basis": basis, "marking": mk, "size": sz, "electives": el, "overlap": r["overlap"], "existing staff": r["N ECTS"],
                            "new staff": r["X ECTS"] - r["lab ECTS"], "lab": r["lab ECTS"]})
    return pd.DataFrame(out)


def per_programme(R: pd.DataFrame, d: pd.DataFrame) -> dict:
    """(basis, marking, size, electives) -> one row per checked programme, worst case over its handbooks."""
    reg = F.registry()
    key_of = {v: k for k, v in CHECKED2.items()}
    ref_key = {r: key_of[k] for r, k in zip(reg["ref"], reg["key"]) if k in key_of}
    R = R[R["ref"].isin(ref_key)].assign(id=lambda x: x["ref"].map(ref_key))
    ids = pd.MultiIndex.from_arrays([d["candidate"], d["level"]])
    out = {}
    for spec, h in R.groupby(["basis", "marking", "size", "electives"]):
        a = h.groupby("id").agg(low=("overlap", "min"), high=("overlap", "max"), staff=("new staff", "max"), lab=("lab", "max"), e_min=("existing staff", "min"), e_max=("existing staff", "max"), handbooks=("ref", "size"))
        a.index = pd.MultiIndex.from_tuples(a.index)
        out[spec] = a.reindex(ids).reset_index(drop=True)
    return out


def ranking(d: pd.DataFrame, P: dict, **change) -> pd.DataFrame:
    s = dict(MAIN, **change)
    a = P[(s["basis"], s["marking"], s["size"], s["electives"])]
    score = s["w"] * points(d[STUDENT[s["students"]]]) + (1 - s["w"]) * points(d[JOBS[s["jobs"]]])
    ok = (a["low"] >= s["low"]) & (a["high"] <= s["high"]) & (a["staff"] <= s["staff"] + 1e-9) & (s["lab"] | (a["lab"] <= 1e-9))
    return pd.DataFrame({"score": score, "keeps the rules": ok, "checked": a["low"].notna(), "place": score.where(ok).rank(ascending=False, method="first")})


def main() -> None:
    warnings.simplefilter("ignore")
    RES.mkdir(parents=True, exist_ok=True)
    d = order().reset_index(drop=True)
    d["programme"] = [NAMES.get((c, lv), f"{n.split(';')[0]} {lv[0].upper()}A") for c, lv, n in zip(d["candidate"], d["level"], d["name"])]
    P = per_programme(figures(), d)
    m, a = ranking(d, P), P[("offered", "lenient", "content", "teachable first")]
    T = pd.concat([d[["programme", "candidate", "level", "new students today", "new students 2032", "new students 2032, full trend", "new students 2032, German only", "jobs to 2035 %"]],
                   pd.DataFrame({"points students": points(d["new students 2032"]), "points jobs": points(d["jobs to 2035 %"])}), m,
                   pd.DataFrame({"taught min %": 100 * a["low"], "taught max %": 100 * a["high"], "new staff credits": a["staff"], "lab credits": a["lab"],
                                 "new teaching by existing staff min": a["e_min"], "new teaching by existing staff max": a["e_max"], "handbooks": a["handbooks"]})], axis=1)
    why = lambda r: "not compared" if not r["checked"] else "; ".join(t for t, bad in (("below 40 % taught", r["taught min %"] < 40), ("above 80 % taught", r["taught max %"] > 80),
                    ("more than one professorship of new staff", r["new staff credits"] > PROF + 1e-9), ("laboratory EMI lacks", r["lab credits"] > 1e-9)) if bad)
    T["broken rule"] = T.apply(why, axis=1)
    T = T.sort_values(["place", "score"], ascending=[True, False], na_position="last")
    T.to_csv(RES / "ranking.csv", index=False)

    rows = []
    for tname, settings in TABLES.items():
        for sname, change in settings.items():
            r = ranking(d, P, **change).assign(programme=d["programme"])
            top = r.loc[r["place"] == 1, "score"].iloc[0]
            above = r.loc[~r["checked"] & (r["score"] > top), "programme"]
            rows += [{"table": tname, "setting": sname, "programme": x["programme"], "place": int(x["place"]), "score": x["score"], "unchecked above the first": "; ".join(above)}
                     for x in r[r["place"].notna()].sort_values("place").to_dict("records")]
    L = pd.DataFrame(rows)
    L.to_csv(RES / "robustness_long.csv", index=False)
    lines = ["# Robustness tables (place, score in brackets; - = breaks a fixed rule)", ""]
    for tname, settings in TABLES.items():
        x = L[L["table"] == tname]
        show = x[x["place"] <= 5].groupby("programme")["place"].min().sort_values().index
        cell = x.assign(c=x["place"].astype(str) + " (" + x["score"].map("{:.2f}".format) + ")").pivot(index="programme", columns="setting", values="c").reindex(index=show, columns=list(settings)).fillna("-")
        lines += [f"## {tname}", "", "| Programme | " + " | ".join(cell.columns) + " |", "|" + "---|" * (len(cell.columns) + 1)] + ["| " + " | ".join([i, *v]) + " |" for i, v in zip(cell.index, cell.to_numpy())] + [""]
    combos = []
    for w, st, jb, mk, sz, el in itertools.product((.4, .5, .6, .7, .8), STUDENT, JOBS, ("lenient", "strict"), ("content", "size"), ("teachable first", "proportional")):
        r = ranking(d, P, w=w, students=st, jobs=jb, marking=mk, size=sz, electives=el).assign(programme=d["programme"])
        one = r[r["place"] == 1]
        combos.append({"weight of students": w, "students": st, "jobs": jb, "comparison": mk, "credits": sz, "electives": el, "first": one["programme"].iloc[0] if len(one) else "none",
                       "second": r.loc[r["place"] == 2, "programme"].iloc[0] if (r["place"] == 2).any() else "", "unchecked above the first": bool(len(one) and (r.loc[~r["checked"], "score"] > one["score"].iloc[0]).any())})
    C = pd.DataFrame(combos)
    C.to_csv(RES / "combinations.csv", index=False)
    share = C["first"].value_counts(normalize=True)
    lines += [f"## All {len(C)} combinations inside the fixed rules", "", "| Programme | First in |", "|---|---|"] + [f"| {k} | {100 * v:.1f} % |" for k, v in share.items()]
    (RES / "robustness.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    summary = {"kinds on the list": len(d), "compared course by course": int(T["checked"].sum()), "keep the fixed rules": int(T["keeps the rules"].sum()), "first in combinations": share.round(4).to_dict(),
               "clear": bool(share.iloc[0] >= 0.80), "combinations with an unchecked programme above the first": int(C["unchecked above the first"].sum()),
               "best unchecked": T[~T["checked"]].sort_values("score", ascending=False)[["programme", "score"]].head(3).round(3).to_dict("records")}
    (RES / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(T[T["checked"]][["place", "programme", "taught min %", "taught max %", "new staff credits", "new students 2032", "jobs to 2035 %", "score", "broken rule"]].round(2).to_string(index=False))
    print("\n".join(lines))
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    for c in ("weight of students", "students", "jobs", "comparison", "credits", "electives"):
        print(pd.crosstab(C[c], C["first"], normalize="index").round(2).to_string())
    print(L.groupby(["table", "setting"])["unchecked above the first"].first().loc[lambda x: x != ""])


if __name__ == "__main__":
    main()
