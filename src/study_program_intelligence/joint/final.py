"""Final analysis: one run of everything (docs/criteria_final_analysis.md, F2 to F5).

    python -m study_program_intelligence.joint.final          # after joint.embedding_check group

The method is that of joint/simple_tables.py (fixed rules, two criteria, five robustness tables, 320 combinations). New:
the handbooks of F2, the simulation of the student numbers (F3), the check table for a person (F4) and one file with
every number for the report (F5). Outputs: results/final/.
"""

from __future__ import annotations

import functools
import json
import warnings

import numpy as np
import pandas as pd

from ..analysis import funnel_mark4 as M
from ..analysis.funnel_demand import tables as demand_tables
from ..analysis.funnel_final import reference_figures
from ..analysis.funnel_units import SERIES, SUBJECT_MAP, OFFER_TYPES, pool_series, pool_weights, slope_pct
from . import embedding_check
from . import frame2 as F
from . import simple_tables as T
from .common import REPO
from .demand import CAP, HORIZON, LAST_STATS
from .route_a_total import OUT_T
from .simple import order as simple_order, points

RES = REPO / "results" / "final"
CHECK = REPO / "docs" / "final_person_check.csv"                 # F4, for the two team members
LINKS = {(84, "master"): "S84 Wirtschaftsinformatik | MA", (434, "bachelor"): "S434 Umweltinformatik | BA",
         (150, "bachelor"): "S150 Bioinformatik | BA", (170, "bachelor"): "S170 Film | BA"}                  # F2, new handbooks
LEADER = "IT-Sicherheit BA"
DRAWS, SEED, FACTORS, JOB_ERROR, Z90 = 10_000, 42, (1.25, 1.5, 2.0, 3.0), 3.0, 1.6449


@functools.lru_cache(1)
def _order() -> pd.DataFrame:
    d = simple_order().reset_index(drop=True)
    offers = pd.read_csv(OFFER_TYPES, usecols=["level", "assigned_type", "subjects"], low_memory=False)
    types = pd.read_csv(OUT_T / "order.csv").set_index(["candidate", "level"])["types"]
    smap, foreign, n = pd.read_csv(SUBJECT_MAP).set_index("label")["code"].to_dict(), demand_tables()[("BY", "foreign")], HORIZON - LAST_STATS
    for i, r in d.iterrows():
        kinds, (kind, y0, y1, _) = [int(x) for x in str(types[(r["candidate"], r["level"])]).split("; ")], SERIES[r["level"]]
        x = slope_pct(pool_series(foreign.loc[kind], pool_weights(offers[offers["assigned_type"].isin(kinds) & offers["level"].eq(r["level"])], smap)), y0, y1)
        t = float(np.clip(x, -CAP, CAP)) if np.isfinite(x) else 0.0
        assert len(kinds) > 1 or np.isclose(t, r["international trend %/yr"], atol=1e-6), r["name"]
        if len(kinds) > 1:
            german = r["new students 2032, German only"] / (1 + r["German trend %/yr"] / 200) ** n
            at = lambda k: german * (1 + k * r["German trend %/yr"] / 100) ** n + (r["new students today"] - german) * (1 + k * t / 100) ** n
            d.loc[i, ["international trend %/yr", "new students 2032", "new students 2032, full trend"]] = [t, at(.5), at(1.)]
    return d


def order() -> pd.DataFrame:
    """joint.simple.order with one error corrected: the international trend of a kind merged from several groups comes from
    all of them, not from the first group only (7 of 66 kinds, at most 2 % of the student number; decision log)."""
    return _order().copy()


def link() -> None:
    T.order = order
    T.CHECKED2.update(LINKS)
    T.NAMES.update({(84, "master"): "Wirtschaftsinformatik MA", (150, "bachelor"): "Bioinformatik BA"})
    T.RES = RES


def parts(d: pd.DataFrame) -> dict:
    """German and international students new to OTH today, and their capped trends."""
    n = HORIZON - LAST_STATS
    german = d["new students 2032, German only"] / (1 + d["German trend %/yr"] / 200) ** n
    p = {"G": german.to_numpy(), "I": (d["new students today"] - german).to_numpy(), "g": d["German trend %/yr"].to_numpy(), "i": d["international trend %/yr"].to_numpy(), "n": n}
    assert np.abs(p["g"]).max() <= CAP and np.allclose(students(p, np.array([.5]))[0], d["new students 2032"]) and np.allclose(students(p, np.array([1.]))[0], d["new students 2032, full trend"])
    return p


def students(p: dict, k: np.ndarray) -> np.ndarray:
    """Draws x programmes for a share k of the trend."""
    k = k[:, None]
    return p["G"] * (1 + k * p["g"] / 100) ** p["n"] + p["I"] * (1 + k * p["i"] / 100) ** p["n"]


def simulate(d: pd.DataFrame, keep: np.ndarray) -> pd.DataFrame:
    """F3: how often each programme that keeps the fixed rules is first."""
    p, rows = parts(d), []
    lo_s, hi_s, lo_j, hi_j = d["new students 2032"].min(), d["new students 2032"].max(), d["jobs to 2035 %"].min(), d["jobs to 2035 %"].max()
    for f in FACTORS:
        rng = np.random.default_rng(SEED)
        k, w = rng.uniform(0, 1, DRAWS), rng.uniform(.4, .8, DRAWS)[:, None]
        s = students(p, k) * np.exp(rng.normal(0, np.log(f) / Z90, (DRAWS, len(d))))
        j = d["jobs to 2035 %"].to_numpy() + rng.normal(0, JOB_ERROR / Z90, (DRAWS, len(d)))
        score = w * (1 + 4 * (s - lo_s) / (hi_s - lo_s)) + (1 - w) * (1 + 4 * (j - lo_j) / (hi_j - lo_j))
        score[:, ~keep] = -np.inf
        place = np.argsort(-score, axis=1)
        first = pd.Series(place[:, 0]).value_counts(normalize=True)
        three = pd.Series(place[:, :3].ravel()).value_counts() / DRAWS
        rows += [{"error of the student number (factor, 90 %)": f, "programme": d["programme"].iloc[i], "first": first.get(i, 0.0), "in the first three": three.get(i, 0.0)} for i in np.where(keep)[0]]
    return pd.DataFrame(rows).sort_values(["error of the student number (factor, 90 %)", "first"], ascending=[True, False])


def crossing(sim: pd.DataFrame, bar: float) -> float | str:
    """Error factor at which the leader falls below the bar (linear between the four sizes)."""
    x = sim[sim["programme"] == LEADER].set_index("error of the student number (factor, 90 %)")["first"].sort_index()
    if x.iloc[0] < bar:
        return f"below {x.index[0]}"
    for (a, va), (b, vb) in zip(list(x.items())[:-1], list(x.items())[1:]):
        if vb < bar:
            return round(a + (va - bar) / (va - vb) * (b - a), 2)
    return f"above {x.index[-1]}"


def margins() -> dict:
    """How many course marks have to change before the result changes (main setting; every handbook on its own)."""
    ce, cat = M.cat_ects(), pd.read_csv(M.CAT_TABLE)
    f = F.facts("offered").reset_index()
    f.loc[f["row"].isin(pd.read_csv(T.ONLY)["row"]), "covered"] = "E1"
    spec = {"marking": "lenient", "size": "content", "electives": "teachable first", "assignments": 0.0}
    out = {}
    for ref, name in (("159_bachelor_a", "IT-Sicherheit BA, handbook A"), ("159_bachelor_b", "IT-Sicherheit BA, handbook B")):
        g = f[f["ref"] == ref].reset_index(drop=True)
        big = g[g["covered"].ne("no") & g["kind"].eq("compulsory")].sort_values("ects", ascending=False)["row"]
        for n in range(1, len(big) + 1):                                    # the least favourable order: largest courses first
            h = g.assign(covered=g["covered"].where(~g["row"].isin(big.head(n)), "no"))
            if reference_figures(h, spec, ce, cat)["overlap"] < T.MAIN["low"]:
                out[f"{name}: taught courses to lose before it falls below 40 %"] = n
                break
    g = f[f["ref"] == "342_bachelor_a"].reset_index(drop=True)
    new = g[g["covered"].eq("no") & g["parent_field"].eq("no") & g["topic"].eq("none") & g["general"].eq("no") & g["kind"].eq("compulsory")]["row"]
    for n in range(1, len(new) + 1):
        h = g.assign(covered=g["covered"].where(~g["row"].isin(new.head(n)), "E2"))
        if reference_figures(h, spec, ce, cat)["X ECTS"] <= T.PROF + 1e-9:
            out["Business Analytics & Data Science BA: business courses EMI would have to teach before it keeps the staff rule and comes first"] = n
            break
    return out


def main() -> None:
    warnings.simplefilter("ignore")
    RES.mkdir(parents=True, exist_ok=True)
    link()
    T.main()
    d = order().reset_index(drop=True)
    R = pd.read_csv(RES / "ranking.csv")
    d = d.merge(R[["candidate", "level", "programme", "keeps the rules", "score"]], on=["candidate", "level"], validate="one_to_one")
    assert np.allclose(d["score"], .6 * points(d["new students 2032"]) + .4 * points(d["jobs to 2035 %"]))
    sim = simulate(d, d["keeps the rules"].to_numpy(bool))
    sim.round(4).to_csv(RES / "simulation.csv", index=False)
    S = json.loads((RES / "summary.json").read_text(encoding="utf-8"))
    if (embedding_check.OUT / "group2.json").exists():
        embedding_check.compare()
    E = json.loads((RES / "embedding.json").read_text(encoding="utf-8")) if (RES / "embedding.json").exists() else {}
    C, L = pd.read_csv(RES / "combinations.csv"), pd.read_csv(RES / "robustness_long.csv")
    L = L[~L["setting"].str.contains("main")]                               # the main setting is a column of every table, not a change
    top = R[R["place"].notna()].sort_values("place")
    lead = top.iloc[0]
    cols = ["place", "programme", "score", "points students", "points jobs", "new students today", "new students 2032", "jobs to 2035 %", "taught min %", "taught max %", "new staff credits",
            "new teaching by existing staff min", "new teaching by existing staff max", "handbooks"]
    out = {"first": lead["programme"], "recommended by the rule (first in at least 80 % of the combinations)": bool(S["clear"] and max(S["first in combinations"], key=S["first in combinations"].get) == lead["programme"]),
           "funnel": {"offers in all study forms": 19872, "full-time offers": 14902, "kinds of programmes": 824, "units": 1285, "primary list": 365, "candidates": 175, **d_funnel(),
                      "compared course by course": S["compared course by course"], "keep the fixed rules": S["keep the fixed rules"]},
           "ranking": top[cols].round(3).to_dict("records"),
           "break a fixed rule": R[R["checked"] & ~R["keeps the rules"]].sort_values("score", ascending=False)[["programme", "score", "taught min %", "taught max %", "new staff credits", "lab credits", "broken rule"]].round(3).to_dict("records"),
           "not compared, best scores": R[~R["checked"]].sort_values("score", ascending=False)[["programme", "score"]].head(8).round(3).to_dict("records"),
           "single changes": {"settings": int(L.groupby("table")["setting"].nunique().sum()), "first in": L[L["place"] == 1]["programme"].value_counts().to_dict()},
           "combinations": {"number": len(C), "first in": C["first"].value_counts().to_dict(), "share": S["first in combinations"], "with an unchecked programme above the first": S["combinations with an unchecked programme above the first"]},
           "simulation": {"draws": DRAWS, "first": {str(f): {r["programme"]: round(r["first"], 4) for r in g.to_dict("records") if r["first"] > 0} for f, g in sim.groupby("error of the student number (factor, 90 %)")},
                          "error factor where IT-Sicherheit BA falls below 80 %": crossing(sim, .8), "error factor where IT-Sicherheit BA falls below 50 %": crossing(sim, .5)},
           "margins": margins(), "language model": E}
    (RES / "numbers.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(sim.pivot(index="programme", columns="error of the student number (factor, 90 %)", values="first").sort_values(1.5, ascending=False).round(3).to_string())
    print(json.dumps(out["simulation"], indent=1, ensure_ascii=False)[-260:])


def d_funnel() -> dict:
    f = order().attrs["funnel"]
    return {"in EMI's field": f["in EMI's field"], "new to OTH": f["not the same subject as an OTH programme"]}


if __name__ == "__main__":
    main()
