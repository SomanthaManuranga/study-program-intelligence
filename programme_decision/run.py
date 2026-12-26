"""The programme decision: four rules, two scores, four tests (programme_decision/RULES.md).

    python -m programme_decision.run          # from the repository root, about 2 minutes; needs the project's data/ folder

Outputs in programme_decision/results/: ranking.csv, tests.csv, combinations.csv, random_errors.csv, numbers.json.
"""

from __future__ import annotations

import itertools
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from study_program_intelligence.joint import final
from study_program_intelligence.joint import simple_tables as T

from .missed import best_case
from .students import grow, settings, students

HERE = Path(__file__).resolve().parent
JOBS, RES, OCC = HERE / "inputs" / "jobs_2026.csv", HERE / "results", HERE.parent / "docs" / "simple_occupations.csv"
PROF, MIN_STUDENTS, BAR = 45.0, 20, 0.80
MAIN = {"w": .5, "students": "main", "jobs": "main", "low": .4, "high": .8, "staff": PROF, "lab": False, "cohort": MIN_STUDENTS,
        "basis": "offered", "marking": "lenient", "size": "content", "electives": "teachable first"}
WEIGHTS = (.3, .4, .5, .6, .7)
JOB_SETTINGS = ("main", "growth only", "hard to hire only", "AI case A: software does not grow", "AI case B: software falls by 20 %", "AI case C: no IT occupation grows")
COMBO_JOBS = tuple(j for j in JOB_SETTINGS if "case A" not in j)
TESTS = {
    "1 weights": {f"{round(100 * w)} / {round(100 - 100 * w)}": {"w": w} for w in WEIGHTS if w != .5},
    "2 students": {k: {"students": k} for k in ("no trend", "full trend", "German students only", "half of the internationals", "internationals as in Weiden", "internationals as in the last analysis")},
    "3 rules": {"overlap 30-80 %": {"low": .3}, "overlap 40-70 %": {"high": .7}, "overlap 40-90 %": {"high": .9}, "overlap 50-80 %": {"low": .5}, "no new staff": {"staff": 0.}, "half a professor": {"staff": PROF / 2},
                "two professors": {"staff": 2 * PROF}, "missing laboratory allowed": {"lab": True}, "at least 15 students": {"cohort": 15}, "at least 25 students": {"cohort": 25}, "at least 30 students": {"cohort": 30},
                "strict comparison": {"marking": "strict"}, "all handbook courses": {"basis": "all"}},
    "4 jobs": {k: {"jobs": k} for k in JOB_SETTINGS if k != "main"},
}
DRAWS, SEED, FACTORS, GROWTH_ERROR, DAYS_ERROR, Z90 = 10_000, 42, (1.25, 1.5, 2.0), 3.0, 5.0, 1.6449
IT, SOFTWARE = (431, 432, 433, 434), (434,)
# Compared for this analysis: the three kinds that scored above the first place in the first run (RULES.md, section 5)
LINKS = {(425, "master"): "S425 Business Analytics & AI | MA", (189, "master"): "S189 Digital Engineering | MA", (434, "master"): "S434 Umweltinformatik | MA"}


def points(x: np.ndarray) -> np.ndarray:
    return 1 + 4 * (x - x.min()) / (x.max() - x.min())


def job_values(d: pd.DataFrame) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Growth 2025 to 2035 (%) and search time in 2035 (days) of every kind, for the forecast and the three AI cases."""
    j, occ = pd.read_csv(JOBS).set_index("kldb3"), pd.read_csv(OCC)
    base = (100 * (j["jobs_2035"] / j["jobs_2025"] - 1), j["days_2035"].astype(float))
    average = float(j.at[0, "days_2035"])

    def case(groups, growth):
        g, days = base[0].copy(), base[1].copy()
        g[list(groups)] = np.minimum(g[list(groups)], growth)
        days[list(groups)] = np.minimum(days[list(groups)], average)          # an occupation that is easier to fill than the average stays so
        return g, days
    cases = {"main": base, "AI case A: software does not grow": case(SOFTWARE, 0.), "AI case B: software falls by 20 %": case(SOFTWARE, -20.), "AI case C: no IT occupation grows": case(IT, 0.)}
    w = [occ[occ["candidate"] == c].set_index("kldb3")["weight"] for c in d["candidate"]]
    assert all(np.isclose(x.sum(), 1) for x in w)
    return {k: tuple(np.array([(v[x.index] * x).sum() for x in w]) for v in vs) for k, vs in cases.items()}


class Decision:
    def __init__(self) -> None:
        final.link()                                                          # the 26 comparisons and the corrected student table of the last analysis
        T.CHECKED2.update(LINKS)
        self.d, self.attraction = students()
        self.d["programme"] = [T.NAMES.get((c, lv), f"{n.split(';')[0]} {lv[0].upper()}A") for c, lv, n in zip(self.d["candidate"], self.d["level"], self.d["name"])]
        self.students = settings(self.d, self.attraction)
        self.jobs = job_values(self.d)
        self.courses = T.per_programme(T.figures(), self.d)

    def job_points(self, setting: str) -> np.ndarray:
        g, days = self.jobs[setting if setting.startswith("AI") else "main"]
        return {"growth only": points(g), "hard to hire only": points(days)}.get(setting, (points(g) + points(days)) / 2)

    def ranking(self, **change) -> pd.DataFrame:
        s = dict(MAIN, **change)
        a = self.courses[(s["basis"], s["marking"], s["size"], s["electives"])]
        score = s["w"] * points(self.students[s["students"]]) + (1 - s["w"]) * self.job_points(s["jobs"])
        enough = self.students["main"] >= s["cohort"]                         # rule 4 is about the main estimate, German and international together
        ok = ((a["low"] >= s["low"]) & (a["high"] <= s["high"]) & (a["staff"] <= s["staff"] + 1e-9) & (s["lab"] | (a["lab"] <= 1e-9))).to_numpy() & enough
        r = pd.DataFrame({"programme": self.d["programme"], "score": score, "compared": a["low"].notna(), "enough students": enough, "keeps the rules": ok})
        r["place"] = r["score"].where(ok).rank(ascending=False, method="first")
        return r

    def first(self, r: pd.DataFrame) -> tuple[str, str]:
        """The first programme, and the kinds without a course comparison that have enough students and a higher score."""
        one = r[r["place"] == 1]
        if one.empty:
            return "none", ""
        return one["programme"].iloc[0], "; ".join(r.loc[~r["compared"] & r["enough students"] & (r["score"] > one["score"].iloc[0]), "programme"])

    def random_errors(self, keep: np.ndarray) -> pd.DataFrame:
        d, (g, days), rows = self.d, self.jobs["main"], []
        s0 = self.students["main"]
        scale = lambda x, ref: 1 + 4 * (x - ref.min()) / (ref.max() - ref.min())
        for f in FACTORS:
            rng = np.random.default_rng(SEED)
            k, w = rng.uniform(0, 1, DRAWS)[:, None], rng.uniform(.3, .7, DRAWS)[:, None]
            s = (grow(d["G"].to_numpy(), d["g"].to_numpy(), k) + grow(d["I"].to_numpy(), d["i"].to_numpy(), k)) * np.exp(rng.normal(0, np.log(f) / Z90, (DRAWS, len(d))))
            e = lambda size: rng.normal(0, size / Z90, (DRAWS, len(d)))
            score = w * scale(s, s0) + (1 - w) * (scale(g + e(GROWTH_ERROR), g) + scale(days + e(DAYS_ERROR), days)) / 2
            score[:, ~keep] = -np.inf
            share = pd.Series(score.argmax(axis=1)).value_counts(normalize=True)
            rows += [{"error of the student number": f"{round(100 * f - 100)} %", "programme": d["programme"].iloc[i], "first": float(share.get(i, 0.))} for i in np.where(keep)[0]]
        return pd.DataFrame(rows)


def missed_kind(x: Decision) -> dict:
    """The kind the first grouping missed, scored as a best case on the scale of the 66 kinds."""
    m, j = best_case(), pd.read_csv(JOBS).set_index("kldb3")
    g, days = x.jobs["main"]
    p = lambda v, ref: 1 + 4 * (v - ref.min()) / (ref.max() - ref.min())
    growth, search = 100 * (j["jobs_2035"] / j["jobs_2025"] - 1), j["days_2035"]
    s = p(m["students 2032"], x.students["main"])
    out = {"title": m["programme"], "offers in Germany": m["offers in Germany"], "students 2032 (best case)": round(float(m["students 2032"]), 1)}
    for name, w in (("score by the occupation rule (232 only)", 1.0), ("score, best case of the occupation rule (232 and 431)", .6), ("score if every graduate counted as computer scientist (431), against the rule", 0.)):
        job = (p(w * growth[232] + (1 - w) * growth[431], g) + p(w * search[232] + (1 - w) * search[431], days)) / 2
        out[name] = round(float((s + job) / 2), 2)
    return out


def verdict(main: str, combos: pd.Series, draws: pd.Series) -> dict:
    """RULES.md, section 5."""
    a, b = float(combos.get(main, 0.)), float(draws.get(main, 0.))
    if a >= BAR and b >= BAR:
        return {"verdict": "clear winner", "programmes": [main]}
    if combos.idxmax() == main and draws.idxmax() == main:
        return {"verdict": "leading candidate", "programmes": [main]}
    best = pd.concat([combos, draws]).groupby(level=0).max()
    return {"verdict": "no clear winner", "programmes": [main] + [p for p in best[best >= .10].sort_values(ascending=False).index if p != main]}


def main() -> None:
    warnings.simplefilter("ignore")
    RES.mkdir(exist_ok=True)
    x = Decision()
    d, m = x.d, x.ranking()
    a, (g, days) = x.courses[("offered", "lenient", "content", "teachable first")], x.jobs["main"]
    R = pd.concat([m[["place", "programme"]], d[["candidate", "level"]], m[["score"]], pd.DataFrame({
        "points students": points(x.students["main"]), "points jobs": x.job_points("main"), "points growth": points(g), "points hard to hire": points(days),
        "students 2032": x.students["main"], "German students 2032": x.students["German students only"], "international students 2032": x.students["main"] - x.students["German students only"],
        "students 2024": x.students["no trend"], "job growth to 2035 %": g, "days to fill a job 2035": days, "taught min %": 100 * a["low"], "taught max %": 100 * a["high"], "new staff credits": a["staff"], "lab credits": a["lab"],
        "new teaching by existing staff min": a["e_min"], "new teaching by existing staff max": a["e_max"], "handbooks": a["handbooks"], "compared": m["compared"], "keeps the rules": m["keeps the rules"]})], axis=1)
    checks = (("fewer than 20 students", ~m["enough students"]), ("not compared", ~m["compared"]), ("below 40 % taught", a["low"] < .4), ("above 80 % taught", a["high"] > .8),
              ("more than one professor", a["staff"] > PROF + 1e-9), ("laboratory EMI lacks", a["lab"] > 1e-9))
    R["why not"] = ["; ".join(t for t, bad in checks if bad.iloc[i]) for i in range(len(R))]
    R = R.sort_values(["place", "score"], ascending=[True, False], na_position="last")
    R.round(3).to_csv(RES / "ranking.csv", index=False)

    rows = []
    for test, cases in TESTS.items():
        for name, change in cases.items():
            r = x.ranking(**change)
            top, above = x.first(r)
            order = r[r["place"].notna()].sort_values("place")
            rows.append({"test": test, "setting": name, "first": top, "second": order["programme"].iloc[1] if len(order) > 1 else "", "third": order["programme"].iloc[2] if len(order) > 2 else "",
                         "score first": order["score"].iloc[0], "score second": order["score"].iloc[1], "not compared and above the first": above})
    S = pd.DataFrame(rows)
    S.round(3).to_csv(RES / "tests.csv", index=False)

    combos = []
    for w, st, jb, mk, sz, el in itertools.product(WEIGHTS, x.students, COMBO_JOBS, ("lenient", "strict"), ("content", "size"), ("teachable first", "proportional")):
        top, above = x.first(x.ranking(w=w, students=st, jobs=jb, marking=mk, size=sz, electives=el))
        combos.append({"weight of students": w, "students": st, "jobs": jb, "comparison": mk, "credits": sz, "electives": el, "first": top, "not compared and above the first": above})
    C = pd.DataFrame(combos)
    C.to_csv(RES / "combinations.csv", index=False)
    E = x.random_errors(m["keeps the rules"].to_numpy())
    E.round(4).to_csv(RES / "random_errors.csv", index=False)

    top, above = x.first(m)
    share = C["first"].value_counts(normalize=True)
    draws = {k: v.set_index("programme")["first"].sort_values(ascending=False) for k, v in E.groupby("error of the student number", sort=False)}
    listed = R[R["place"].notna()]
    cols = ["place", "programme", "score", "points students", "points jobs", "points growth", "points hard to hire", "students 2032", "German students 2032", "international students 2032", "job growth to 2035 %",
            "days to fill a job 2035", "taught min %", "taught max %", "new staff credits", "new teaching by existing staff min", "new teaching by existing staff max", "handbooks"]
    out = {"first": top, "decision": verdict(top, share, draws["25 %"]), "not compared and above the first (main)": above,
           "missed by the first grouping": missed_kind(x),
           "funnel": {"study offers in Germany": 19872, "full-time": 14902, "kinds": 824, "new to OTH and in EMI's field": len(d), "at least 20 students": int(m["enough students"].sum()),
                      "compared course by course": int(m["compared"].sum()), "keep all four rules": int(m["keeps the rules"].sum())},
           "attraction of OTH for international students": {k: round(float(v), 3) for k, v in x.attraction.items()},
           "ranking": listed[cols].round(2).to_dict("records"),
           "break a rule, higher score than the first": R[R["compared"] & ~R["keeps the rules"] & (R["score"] > listed["score"].max())][["programme", "score", "why not"]].round(2).to_dict("records"),
           "single changes": {"number": len(S), "first in": S["first"].value_counts().to_dict()},
           "combinations": {"number": len(C), "first in": share.round(4).to_dict(), "with a not compared kind above the first": int(C["not compared and above the first"].ne("").sum())},
           "random errors": {k: v[v > 0].round(4).to_dict() for k, v in draws.items()}}
    (RES / "numbers.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    show = lambda t: t.round(2).to_string(index=False, max_colwidth=60)
    print(show(R[["place", "programme", "score", "points students", "points growth", "points hard to hire", "students 2032", "German students 2032", "job growth to 2035 %", "days to fill a job 2035", "taught min %", "taught max %", "new staff credits", "why not"]].head(12)))
    print(show(R[R["place"].isna()].sort_values("score", ascending=False)[["programme", "score", "students 2032", "job growth to 2035 %", "days to fill a job 2035", "why not"]].head(22)))
    print(show(S))
    print(json.dumps({k: out[k] for k in ("first", "decision", "not compared and above the first (main)", "missed by the first grouping", "funnel", "single changes", "combinations", "random errors")}, indent=1, ensure_ascii=False))
    for c in ("weight of students", "students", "jobs", "comparison"):
        print(pd.crosstab(C[c], C["first"], normalize="index").round(2).to_string())
    print(C["not compared and above the first"].str.split("; ").explode().value_counts().to_string())


if __name__ == "__main__":
    main()
