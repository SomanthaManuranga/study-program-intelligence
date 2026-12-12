"""The joint decision under rules version 2 (docs/criteria_joint_v2.md, with Soma's answers).

    python -m study_program_intelligence.joint.frame2          # after joint.walk, joint.demand (with 2032), joint.jobs and the marks

Gates: G1 at least 40 % taught by offered courses, G2 at most 80 %, G3 EMI field (the candidate set), G4 no lab EMI
lacks, G5 at least 20 first-years, L1 new-expertise teaching (X) at most 45 credits. Main result per candidate: the new
teaching needed, N (a current lecturer could teach it) and X (new staff), with professor-equivalents.
Ranking of the passers: demand (new to OTH in 2032), labour (future job demand), fit, feasibility (N + 2 X),
differentiation, regional; 10,000 weight draws; a second ranking in the professor's picture; one-at-a-time
sensitivities and a 2,000-draw rule sweep. Outputs: data/interim/joint/v2_*.csv, v2_decision.json; results/joint_v2/.
"""

from __future__ import annotations

import itertools
import json
import re
import shutil

import numpy as np
import pandas as pd

from ..analysis import funnel_mark4 as M
from ..analysis.funnel_final import reference_figures
from . import mark as J
from .common import OUT, REPO, write_json
from .refs import registry

RESULTS2 = REPO / "results" / "joint_v2"
JOBS = OUT / "jobs.csv"
WEIGHTS = {"demand": 0.30, "labour": 0.20, "fit": 0.20, "feasibility": 0.15, "differentiation": 0.10, "regional": 0.05}
SWS_PER_ECTS, SWS_A_YEAR = 0.8, 36.0
PROF = SWS_A_YEAR / SWS_PER_ECTS                       # 45 credits of teaching a year = one professorship
CLEAR, DRAWS, RUNS, SEED, CONC = 0.80, 10000, 2000, 2026, 20.0
BASE = {"basis": "offered", "marking": "lenient", "size": "content", "electives": "teachable first", "x_cap": PROF, "band_low": 0.40, "band_high": 0.80,
        "upper": "all EMI modules", "min_cohort": 20.0, "german_only": False, "demand": "2032", "labour": "future", "x_weight": 2.0}
VARIANTS = {
    "version 2 (main)": {},
    "all handbook modules (version 1 basis)": {"basis": "all"},
    "current staff only (no new staff, version 1 rule)": {"x_cap": 0.0},
    "new staff up to two professorships": {"x_cap": 2 * PROF},
    "new expertise counted once in feasibility": {"x_weight": 1.0},
    "strict marking": {"marking": "strict"},
    "electives as listed": {"electives": "proportional"},
    "credit-size reading": {"size": "size"},
    "demand without trend (naive)": {"demand": "naive"},
    "demand with half the trend": {"demand": "half"},
    "demand trend capped at 5 %/yr": {"demand": "cap5"},
    "demand trend without a cap": {"demand": "nocap"},
    "German students only": {"german_only": True},
    "labour: historical trend instead of projection": {"labour": "history"},
    "labour: one-day job ads": {"labour": "ads"},
    "minimum class 15": {"min_cohort": 15.0},
    "minimum class 25": {"min_cohort": 25.0},
    "80 % end on one existing programme": {"upper": "one programme"},
    "version 1 rules together": {"basis": "all", "x_cap": 0.0, "demand": "naive", "labour": "ads", "x_weight": 1.0},
}
SPECS = list(itertools.product(("offered", "all"), ("lenient", "strict"), ("content", "size"), ("teachable first", "proportional")))


def facts(basis: str) -> pd.DataFrame:
    """Module facts. "all": the marks as read (version 1). "offered": rows whose cover rests on a module not offered take
    the re-mark (docs/joint_marks_o_*); a topic on an EMI module not offered counts as none."""
    from .offered import offered_set
    f4 = M.final_facts().rename_axis("row").reset_index()
    fj = J.final_facts().rename_axis("row").reset_index()
    rows_of = pd.read_csv(J.KEY).groupby("ref").size()
    done = fj.groupby("ref").size()
    fj = fj[fj["ref"].isin([r for r in done.index if done[r] == rows_of[r]])]
    cols = ["row", "ref", "level", "module", "ects", "kind", "covered", "covering", "topic", "parent_field", "lab", "general"]
    F = pd.concat([f4[cols], fj[cols]], ignore_index=True).set_index("row")
    if basis == "all":
        return F
    off = offered_set()
    if J.MARKS("o"):
        o = J.read_marks("o")
        o = o[o.index.isin(F.index)]
        F.loc[o.index, ["covered", "covering", "topic", "parent_field", "lab", "general"]] = o[["covered", "covering", "topic", "parent_field", "lab", "general"]]
    num = lambda c: [x for x in re.split(r"[+;, ]+", str(c)) if x]
    still = F["covered"].isin(["E1", "E2"]) & F["covering"].map(lambda c: any(x not in off for x in num(c)))
    F.loc[still, "covered"] = "no"                                   # not re-marked yet: the cautious reading
    F.loc[still, "covering"] = ""
    bad_topic = F["topic"].map(lambda t: str(t).startswith("E") and t not in off)
    F.loc[bad_topic, "topic"] = "none"
    return F


def ref_figures() -> pd.DataFrame:
    ce, cat = M.cat_ects(), pd.read_csv(M.CAT_TABLE)
    out = []
    for basis in ("offered", "all"):
        F = facts(basis).reset_index()
        for ref, g in F.groupby("ref"):
            g = g.reset_index(drop=True)
            for _, mk, sz, el in [s for s in SPECS if s[0] == basis]:
                f = reference_figures(g, {"marking": mk, "size": sz, "electives": el, "assignments": 0.0}, ce, cat)
                x = f["X ECTS"] - f["lab ECTS"]
                out.append({"ref": ref, "basis": basis, "marking": mk, "size": sz, "electives": el, "overlap": f["overlap"], "N ECTS": f["N ECTS"], "X ECTS": x,
                            "lab ECTS": f["lab ECTS"], "new teaching ECTS": f["new teaching ECTS"], "one-programme share": f["one-programme share"],
                            "programme": f["programme"], "modules needing new staff": f["modules no EMI lecturer is suitable for"]})
    return pd.DataFrame(out)


def labour_values(d: pd.DataFrame) -> pd.DataFrame:
    """Future job demand per candidate (joint.jobs); history and ads as alternatives."""
    j = pd.read_csv(JOBS) if JOBS.exists() else pd.DataFrame(columns=["programme"])
    norm = lambda k: re.sub(r"^A\d+\s+", "", str(k)).strip().lower()             # route-A keys carry the funnel candidate number
    j = j.assign(n=j["programme"].map(norm)).set_index("n")
    j = j.reindex([norm(k) for k in d.index])
    j.index = d.index
    out = pd.DataFrame(index=d.index)
    out["future"] = j["projected change %"].reindex(d.index) if "projected change %" in j else np.nan
    out["history"] = j["employment trend %/yr"].reindex(d.index) if "employment trend %/yr" in j else np.nan
    out["ads"] = d["jobs within 100 km"]
    return out


def check(h: pd.DataFrame, spec: dict, size: float) -> dict:
    upper = (h["one-programme share"] <= spec["band_high"]).all() if spec["upper"] == "one programme" else (h["overlap"] <= spec["band_high"]).all()
    return {"G1 at least 40 % taught by offered courses": bool((h["overlap"] >= spec["band_low"]).all()), "G2 at most 80 %": bool(upper),
            "G4 no lab EMI lacks": bool((h["lab ECTS"] <= 1e-9).all()), "G5 minimum class": bool(size >= spec["min_cohort"]),
            "L1 new staff within the limit": bool((h["X ECTS"] <= spec["x_cap"] + 1e-9).all())}


def demand_value(r: pd.Series, spec: dict) -> float:
    if spec["german_only"]:                                            # review fix: German first-years grow by the German trend only
        return r["new to OTH 2032, German only"] if spec["demand"] == "2032" else r["new to OTH, German only"]
    return {"2032": r["new to OTH 2032"], "half": r["new to OTH 2032, half trend"], "naive": r["new to OTH"],
            "cap5": r["new to OTH 2032, cap 5"], "nocap": r["new to OTH 2032, no cap"]}[spec["demand"]]


def scores(c: pd.DataFrame, spec: dict) -> pd.DataFrame:
    raw = pd.DataFrame({"demand": c["demand value"], "labour": c["labour value"], "fit": c["overlap mean"],
                        "feasibility": -(c["N mean"] + spec["x_weight"] * c["X mean"]), "differentiation": -c["offers within 150 km (full-time)"], "regional": c["south gap"]}, index=c.index)
    s = pd.DataFrame(index=c.index)
    for k in WEIGHTS:
        x = raw[k].astype(float)
        lo, hi = x.min(), x.max()
        s[k] = (1 + 4 * (x - lo) / (hi - lo)).fillna(3.0) if hi > lo else 3.0
    return s


def evaluate(R: pd.DataFrame, cands: pd.DataFrame, reg: pd.DataFrame, D: pd.DataFrame, L: pd.DataFrame, spec: dict) -> pd.DataFrame:
    rows = []
    h_all = R[(R["basis"] == spec["basis"]) & (R["marking"] == spec["marking"]) & (R["size"] == spec["size"]) & (R["electives"] == spec["electives"])]
    for key in cands:
        refs = [x for x in reg.loc[reg["key"] == key, "ref"] if x in set(h_all["ref"])]
        r = D.loc[key]
        rec = {"key": key, "level": r["level"], "references marked": len(refs)}
        if not refs:
            rows.append({**rec, "passes": False, "reason": "no marked reference"})
            continue
        h = h_all[h_all["ref"].isin(refs)]
        size = r["German first-years"] if spec["german_only"] else r["first-years"]
        ok = check(h, spec, size)
        if all(bool(reg.set_index("ref").at[x, "part-time"]) for x in refs):
            ok["a full-time reference"] = False
        why = "; ".join(k for k, v in ok.items() if not v)
        rows.append({**rec, **ok, "passes": all(ok.values()), "reason": ("fails: " + why) if why else "passes",
                     "overlap min": h["overlap"].min(), "overlap max": h["overlap"].max(), "overlap mean": h["overlap"].mean(),
                     "N min": h["N ECTS"].min(), "N max": h["N ECTS"].max(), "N mean": h["N ECTS"].mean(),
                     "X min": h["X ECTS"].min(), "X max": h["X ECTS"].max(), "X mean": h["X ECTS"].mean(), "lab max": h["lab ECTS"].max(),
                     "current-staff load (prof.-eq., max)": h["N ECTS"].max() / PROF, "new staff (prof.-eq., max)": h["X ECTS"].max() / PROF,
                     "largest share from one programme": h["one-programme share"].max(),
                     "modules needing new staff": " | ".join(x for x in h["modules needing new staff"] if isinstance(x, str) and x),
                     "first-years": r["first-years"], "German first-years": r["German first-years"], "new to OTH": r["new to OTH"],
                     "new to OTH 2032": r["new to OTH 2032"], "new to OTH 2032 low": r["new to OTH 2032 low"], "new to OTH 2032 high": r["new to OTH 2032 high"],
                     "demand value": demand_value(r, spec), "labour value": L.at[key, spec["labour"]], "offers within 150 km (full-time)": r["within 150 km without part-time"],
                     "offers in Germany (full-time)": r["full-time offers in Germany"] - r["of them part-time by study model"],
                     "south gap": r["south gap (offers per first-year, rest of Germany / south)"] if np.isfinite(r["south gap (offers per first-year, rest of Germany / south)"]) else np.nan})
    return pd.DataFrame(rows)


def rank(C: pd.DataFrame, spec: dict, rng, draws: int = DRAWS, conc: float = 50.0) -> tuple[pd.Series, pd.Series]:
    ok = C[C["passes"] == True].set_index("key")
    if len(ok) == 0:
        return pd.Series(dtype=float), pd.Series(dtype=float)
    sc = scores(ok, spec)
    base = (sc[list(WEIGHTS)] * pd.Series(WEIGHTS)).sum(axis=1).sort_values(ascending=False)
    if len(ok) == 1:
        return base, pd.Series({ok.index[0]: 1.0})
    w = rng.dirichlet(np.array(list(WEIGHTS.values())) * conc, draws)
    tot = w @ sc[list(WEIGHTS)].to_numpy().T
    first = pd.Series(np.bincount(tot.argmax(axis=1), minlength=len(sc)) / draws, index=sc.index).sort_values(ascending=False)
    return base, first


def professor_ranking(C: pd.DataFrame) -> pd.DataFrame:
    """Q1: "many universities offer it, none near Amberg": equal-weight ranks of offers in Germany (more first) and offers
    within 150 km (fewer first); demand breaks ties."""
    ok = C[C["passes"] == True].set_index("key").copy()
    if ok.empty:
        return ok
    ok["rank: offered widely"] = ok["offers in Germany (full-time)"].rank(ascending=False)
    ok["rank: none near Amberg"] = ok["offers within 150 km (full-time)"].rank(ascending=True)
    ok["professor's score"] = ok["rank: offered widely"] + ok["rank: none near Amberg"]
    return ok.sort_values(["professor's score", "demand value"], ascending=[True, False])[["offers in Germany (full-time)", "offers within 150 km (full-time)",
                                                                                            "rank: offered widely", "rank: none near Amberg", "professor's score", "demand value"]]


def main() -> None:
    R = ref_figures()
    R.to_csv(OUT / "v2_refs.csv", index=False)
    w = pd.read_csv(OUT / "walk.csv", keep_default_na=False)
    cands = w.loc[w["status"] == "checked", "key"].tolist()
    reg = registry()
    D = pd.read_csv(OUT / "demand.csv").set_index("key")
    L = labour_values(D)
    rng = np.random.default_rng(SEED)
    allC, firsts = [], {}
    for vname, change in VARIANTS.items():
        spec = dict(BASE, **change)
        C = evaluate(R, cands, reg, D, L, spec).assign(variant=vname)
        allC.append(C)
        base, first = rank(C, spec, rng)
        firsts[vname] = {"passers": C.loc[C["passes"] == True, "key"].tolist(), "score": base.round(3).to_dict(), "first in draws": first.round(3).to_dict()}
    A = pd.concat(allC, ignore_index=True)
    main_ = A[A["variant"] == "version 2 (main)"]
    main_.to_csv(OUT / "v2_candidates.csv", index=False)
    A.to_csv(OUT / "v2_sensitivities.csv", index=False)
    _, first20 = rank(allC[0], dict(BASE), np.random.default_rng(SEED), conc=CONC)        # review: the sweep's concentration 20 as a check
    firsts["version 2 (main)"]["first in draws, concentration 20"] = first20.round(3).to_dict()
    m = firsts["version 2 (main)"]
    first = pd.Series(m["first in draws"])
    if first.empty:
        near = main_[main_["reason"].str.startswith("fails")].sort_values("X max")
        decision = {"outcome": "no candidate passes", "closest": near.iloc[0][["key", "reason"]].to_dict() if len(near) else None}
    else:
        top = first.index[0]
        r = main_.set_index("key").loc[top]
        f20 = float(m["first in draws, concentration 20"].get(top, 0.0))
        decision = {"outcome": "recommend" if first.iloc[0] >= CLEAR else "shortlist", "rule": "first in at least 80 % of 10,000 weight draws (Dirichlet concentration 50, as in the cross-check's agreed Monte Carlo)", "candidate": top,
                    "first in draws": float(first.iloc[0]), "first in draws, concentration 20": f20, "robust at both concentrations": bool(first.iloc[0] >= CLEAR and f20 >= CLEAR),
                    "passers": m["passers"], "score": m["score"],
                    **{k: r[k] for k in ("first-years", "German first-years", "new to OTH", "new to OTH 2032", "new to OTH 2032 low", "new to OTH 2032 high", "overlap min", "overlap max",
                                         "N min", "N max", "X min", "X max", "current-staff load (prof.-eq., max)", "new staff (prof.-eq., max)", "largest share from one programme")}}
    prof = professor_ranking(main_)
    prof.to_csv(OUT / "v2_professor_ranking.csv")
    # sweep: all rules at once
    sw_rng = np.random.default_rng(SEED)
    wins, passes = [], {k: 0 for k in cands}
    for _ in range(RUNS):
        spec = dict(BASE, basis=sw_rng.choice(["offered", "all"]), marking=sw_rng.choice(["lenient", "strict"]), size=sw_rng.choice(["content", "size"]),
                    electives=sw_rng.choice(["teachable first", "proportional"]), x_cap=float(sw_rng.choice([0.0, PROF, 2 * PROF])), min_cohort=float(sw_rng.choice([15.0, 20.0, 25.0])),
                    german_only=bool(sw_rng.random() < 0.5), band_low=float(sw_rng.choice([0.30, 0.40, 0.50])), band_high=float(sw_rng.choice([0.75, 0.80, 0.85])),
                    upper=sw_rng.choice(["all EMI modules", "one programme"]), demand=sw_rng.choice(["2032", "half", "naive"]),
                    labour=sw_rng.choice(["future", "history", "ads"]), x_weight=float(sw_rng.choice([1.0, 2.0])))
        C = evaluate(R, cands, reg, D, L, spec)
        for k in C.loc[C["passes"] == True, "key"]:
            passes[k] += 1
        ok = C[C["passes"] == True].set_index("key")
        if ok.empty:
            wins.append("no passer")
            continue
        ok["demand value"] = [sw_rng.triangular(min(a, b), b, max(c_, b)) if c_ > a else b for a, b, c_ in zip(ok["new to OTH 2032 low"], ok["demand value"], ok["new to OTH 2032 high"])] \
            if spec["demand"] == "2032" else ok["demand value"]
        sc = scores(ok, spec)
        wt = sw_rng.dirichlet(np.array(list(WEIGHTS.values())) * CONC)
        wins.append(ok.index[int((sc[list(WEIGHTS)].to_numpy() @ wt).argmax())])
    Wn = pd.Series(wins).value_counts(normalize=True)
    sweep = pd.DataFrame({"pass share": pd.Series(passes) / RUNS, "win share": Wn.reindex(cands).fillna(0.0)}).sort_values(["win share", "pass share"], ascending=False)
    sweep.loc["no passer", "win share"] = float(Wn.get("no passer", 0.0))
    sweep.to_csv(OUT / "v2_sweep.csv")
    res = {"decision": decision, "by variant": firsts, "professor's ranking (top 5)": prof.head(5).round(2).to_dict(orient="index"),
           "sweep (top 8)": sweep.head(8).round(3).to_dict(orient="index"), "labour measure available": {k: int(L[k].notna().sum()) for k in L.columns},
           "candidates": len(cands)}
    write_json(OUT / "v2_decision.json", res)
    RESULTS2.mkdir(parents=True, exist_ok=True)
    for f in ("v2_candidates.csv", "v2_sensitivities.csv", "v2_sweep.csv", "v2_professor_ranking.csv", "v2_decision.json", "demand.csv", "walk.csv", "offered.csv"):
        if (OUT / f).exists():
            shutil.copy(OUT / f, RESULTS2 / f)
    R.drop(columns=["modules needing new staff"]).to_csv(RESULTS2 / "v2_refs.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 60)
    print(main_[["key", "reason", "overlap min", "overlap max", "N max", "X max", "first-years", "new to OTH 2032"]].round(2).to_string())
    print(json.dumps({k: v for k, v in res.items() if k != "by variant"}, indent=1, default=str, ensure_ascii=False))
    print({k: v["passers"][:6] for k, v in firsts.items()})


if __name__ == "__main__":
    main()
