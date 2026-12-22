"""Simplified analysis: three filters and two ranking criteria (docs/criteria_simple.md).

    python -m study_program_intelligence.joint.simple        # after joint.route_a_total and the marks

Filters: new at OTH (S1), EMI's field (S2), feasible with existing resources (S6). Ranking: students new to OTH in 2032
(60 %) and change of labour demand 2023 to 2035 (40 %), on the whole list before any module check. The walk goes from
the top down until three programmes pass S6. Outputs: results/simple/.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from . import frame2 as F
from .common import INTERIM, REPO
from .demand import CAP, DEMAND4, HORIZON, LAST_STATS
from .route_a_total import OUT_T

RES = REPO / "results" / "simple"
MARKS, OCC = REPO / "docs" / "simple_marks.csv", REPO / "docs" / "simple_occupations.csv"
STUDENTS, NEEDED = 0.60, 3
CHECKED = {(159, "bachelor"): "IT-Sicherheit | BA", (13, "bachelor"): "Informatik | BA", (13, "master"): "Informatik | MA", (294, "bachelor"): "Technische Informatik | BA",
           (283, "bachelor"): "Datenwissenschaft, Data Science | BA", (342, "bachelor"): "A342 Business Analytics & Data Science | BA", (159, "master"): "IT-Sicherheit | MA",
           (279, "bachelor"): "A279 Systems Engineering | BA", (227, "bachelor"): "A227 Computational Engineering Science | BA", (308, "bachelor"): "A308 Kommunikation und Soziale Medien | BA",
           (235, "bachelor"): "E235 Embedded Systems | BA", (235, "master"): "E235 Embedded Systems | MA", (221, "bachelor"): "E221 Robotik und Automatisierung | BA",
           (757, "bachelor"): "E757 Games Engineering | BA", (527, "bachelor"): "E527 Quantum Engineering | BA", (513, "bachelor"): "E513 Elektromobilität und autonomes Fahren | BA",
           (507, "master"): "E507 Visual Computing | MA", (199, "bachelor"): "E199 Game Design | BA", (189, "bachelor"): "S189 Digital Engineering | BA",
           (290, "bachelor"): "S290 Medizinische Informatik | BA"}
SKIPPED = REPO / "docs" / "simple_skipped.csv"                       # kinds without a usable public handbook, with the reason


def order() -> pd.DataFrame:
    """S1 to S4: the list with students and jobs per kind."""
    o = pd.read_csv(OUT_T / "order.csv", float_precision="round_trip")
    m = pd.read_csv(MARKS).set_index(["candidate", "level"])
    o = o.join(m[["emi_field", "same_subject_at_OTH"]], on=["candidate", "level"])
    funnel = {"kinds related to EMI and not at OTH (Step 3)": len(o), "in EMI's field": int(o["emi_field"].ne("no").sum())}
    o = o[o["emi_field"].ne("no") & o["same_subject_at_OTH"].isna()].copy()
    funnel["not the same subject as an OTH programme"] = len(o)
    foreign = pd.read_csv(DEMAND4).set_index(["type", "level"])["trend foreign BY %/yr"]
    j = pd.read_csv(INTERIM / "joint" / "jobs_occupations.csv").set_index("kldb3")
    future = (j["demand_2035"] / j["demand_base"] - 1) * 100
    history = ((j["employment_last"] / j["employment_first"]) ** (1 / (j["employment_last_year"] - j["employment_first_year"])) - 1) * 100
    occ = pd.read_csv(OCC)
    n = HORIZON - LAST_STATS
    cap = lambda x: float(np.clip(x, -CAP, CAP)) if np.isfinite(x) else 0.0
    rows = []
    for r in o.to_dict("records"):
        G, I, keep = r["German first-years"], r["gross central"] - r["German first-years"], 1 - r["share from OTH (central)"]
        g, f = cap(r["German trend"]), cap(foreign.get((int(str(r["types"]).split("; ")[0]), r["level"]), np.nan))
        at = lambda k: (G * (1 + k * g / 100) ** n + I * (1 + k * f / 100) ** n) * keep
        w = occ[occ["candidate"] == r["candidate"]]
        rows.append({"candidate": r["candidate"], "level": r["level"], "name": "; ".join(dict.fromkeys(str(r["name"]).split("; "))), "offers in Germany": r["assigned offers"],
                     "German trend %/yr": g, "international trend %/yr": f, "first-years today": G + I, "new students today": at(0.0), "new students 2032": at(0.5),
                     "new students 2032, full trend": at(1.0), "new students 2032, German only": G * (1 + g / 200) ** n * keep,
                     "jobs to 2035 %": float((w["kldb3"].map(future) * w["weight"]).sum(min_count=len(w))), "job history %/yr": float((w["kldb3"].map(history) * w["weight"]).sum(min_count=len(w)))})
    d = pd.DataFrame(rows)
    d.attrs["funnel"] = funnel
    assert d["jobs to 2035 %"].notna().all() and np.isclose(d["new students today"], o["net_new"]).all()
    return d


def points(x: pd.Series) -> pd.Series:
    return 1 + 4 * (x - x.min()) / (x.max() - x.min())


def total(d: pd.DataFrame, students: str = "new students 2032", jobs: str = "jobs to 2035 %", w: float = STUDENTS, how=points) -> pd.Series:
    return w * how(d[students]) + (1 - w) * how(d[jobs])


def feasible(R: pd.DataFrame, reg: pd.DataFrame, key: str, **change) -> dict:
    """S6 on every handbook of the programme; the first-year minimum of version 2 is off (L11)."""
    spec = dict(F.BASE, **change)
    h = R[(R["basis"] == spec["basis"]) & (R["marking"] == spec["marking"]) & (R["size"] == spec["size"]) & (R["electives"] == spec["electives"]) & R["ref"].isin(reg.loc[reg["key"] == key, "ref"])]
    if h.empty:
        return {"feasible": None, "why": "not checked"}
    ok = {k: v for k, v in F.check(h, spec, np.inf).items() if not k.startswith("G5")}
    names = {"G1": "below 40 % taught", "G2": "above 80 % taught", "G4": "new lab needed", "L1": "too much new staff"}
    return {"feasible": all(ok.values()), "why": "; ".join(names[k[:2]] for k, v in ok.items() if not v), "handbooks": len(h), "taught min %": 100 * h["overlap"].min(), "taught max %": 100 * h["overlap"].max(),
            "new teaching min": h["N ECTS"].min(), "new teaching max": h["N ECTS"].max(), "new staff credits": h["X ECTS"].max(), "lab credits": h["lab ECTS"].max()}


VARIANTS = {"main": {}, "students 40 %": {"w": 0.4}, "students 50 %": {"w": 0.5}, "students 70 %": {"w": 0.7}, "students 80 %": {"w": 0.8},
            "no trend": {"students": "new students today"}, "full trend": {"students": "new students 2032, full trend"}, "German students only": {"students": "new students 2032, German only"},
            "ranks instead of points": {"how": lambda x: points(x.rank())}, "job history instead of forecast": {"jobs": "job history %/yr"}, "strict marking": {"gate": "strict"}, "no new staff": {"gate": "no new staff"}}


def robustness(d: pd.DataFrame) -> pd.DataFrame:
    """One change at a time: the first kind that passes, and the kinds without a module check that stand above it."""
    rows = []
    for name, change in VARIANTS.items():
        c = dict(change)
        gate = c.pop("gate", "feasible")
        s = d.assign(s=total(d, **c)).sort_values("s", ascending=False).reset_index(drop=True)
        ok = s.index[s[gate] == True]
        short = lambda r: f"{r['name'].split(';')[0]} ({r['level'][0].upper()}A)"
        above = s.iloc[:ok[0]]
        rows.append({"change": name, "first": short(s.loc[ok[0]]), "second": short(s.loc[ok[1]]), "third": short(s.loc[ok[2]]),
                     "above the first, not checked": "; ".join(short(r) for _, r in above[above["feasible"].isna()].iterrows())})
    return pd.DataFrame(rows)


def main() -> None:
    warnings.simplefilter("ignore")
    RES.mkdir(parents=True, exist_ok=True)
    d = order()
    funnel = d.attrs["funnel"]
    d["points students"], d["points jobs"], d["score"] = points(d["new students 2032"]), points(d["jobs to 2035 %"]), total(d)
    d = d.sort_values("score", ascending=False).reset_index(drop=True)
    d.insert(0, "place", np.arange(1, len(d) + 1))
    R, reg = F.ref_figures(), F.registry()
    keys = [CHECKED.get((c, lv), "") for c, lv in zip(d["candidate"], d["level"])]
    d = pd.concat([d, pd.DataFrame([feasible(R, reg, k) for k in keys])], axis=1)
    d["strict"] = [feasible(R, reg, k, marking="strict")["feasible"] for k in keys]
    d["no new staff"] = [feasible(R, reg, k, x_cap=0.0)["feasible"] for k in keys]
    if SKIPPED.exists():
        s = pd.read_csv(SKIPPED).set_index(["candidate", "level"])["reason"]
        d["why"] = [s.get((c, lv), y) for c, lv, y in zip(d["candidate"], d["level"], d["why"])]
    d.to_csv(RES / "order.csv", index=False)
    v = robustness(d)
    v.to_csv(RES / "robustness.csv", index=False)
    passed = d.index[d["feasible"] == True]
    end = passed[NEEDED - 1] if len(passed) >= NEEDED else len(d) - 1
    print(funnel, "| walk ends at place", end + 1)
    print(v.to_string(index=False))
    show = d.assign(name=d["name"].str[:44])[["place", "candidate", "level", "name", "offers in Germany", "new students today", "new students 2032", "new students 2032, full trend", "jobs to 2035 %", "score", "feasible", "why", "taught min %", "taught max %", "new staff credits", "strict", "no new staff"]]
    print(show.head(max(end + 3, 30)).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
