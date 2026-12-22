"""The joint decision: the final frame's conditions for every candidate of the joint set (docs/criteria_joint.md).

    python -m study_program_intelligence.joint.frame            # after joint.walk, joint.demand and the marks

Module facts: the funnel's final facts (funnel_mark4.final_facts, 642 rows) for its references, the joint marking
(joint.mark.final_facts) for the new and the cross-check's references. Figures per reference under a spec come from
funnel_final.reference_figures (the same code as the final frame). Class size from data/interim/joint/demand.csv.
Outputs: data/interim/joint/frame_refs.csv, frame_candidates.csv, sweep.csv, decision.json; results/joint/ copies.
"""

from __future__ import annotations

import itertools
import json
import shutil

import numpy as np
import pandas as pd

from ..analysis import funnel_mark4 as M
from ..analysis.funnel_final import BASE, reference_figures
from . import mark as J
from .common import CROSSCHECK_PART_TIME, INTERIM, LONG, OUT, RESULTS, write_json
from .refs import registry

CC_RESULTS = INTERIM / "crosscheck" / "verification" / "handbook_results.csv"
WEIGHTS = {"demand": 0.30, "labour": 0.20, "fit": 0.20, "feasibility": 0.15, "differentiation": 0.10, "regional": 0.05}
ONE_PASSER, MIN_COHORT, CLEAR = 15.0, 20.0, 0.80
SWEEP_RUNS, SWEEP_SEED, MC_DRAWS, CONC = 2000, 2026, 10000, 20.0
SPECS = list(itertools.product(("lenient", "strict"), ("content", "size"), ("teachable first", "proportional"), (0.0, 5.0, 10.0)))
VARIANTS = {                                                                     # one rule at a time
    "joint frame": {},
    "German students only": {"german_only": True},
    "hired teaching up to 5 credits": {"assignments": 5.0},
    "hired teaching up to 10 credits": {"assignments": 10.0},
    "strict marking": {"marking": "strict"},
    "electives as listed": {"electives": "proportional"},
    "credit-size reading": {"size": "size"},
    "minimum class 15": {"min_cohort": 15.0},
    "minimum class 25": {"min_cohort": 25.0},
    "80 % end on one existing programme": {"upper": "one programme"},
}
BASE_J = dict(BASE, german_only=False, band_low=0.40, band_high=0.80)


def facts() -> pd.DataFrame:
    """All module facts, one table: ref, level (long), module, ects, kind, the facts, basis, team."""
    f4 = M.final_facts().rename_axis("row").reset_index()
    fj = J.final_facts().rename_axis("row").reset_index()
    rows_of = pd.read_csv(J.KEY).groupby("ref").size()
    done = fj.groupby("ref").size()
    fj = fj[fj["ref"].isin([r for r in done.index if done[r] == rows_of[r]])]          # a reference counts only when every row has facts
    cols = ["row", "ref", "level", "module", "ects", "kind", "covered", "covering", "topic", "parent_field", "lab", "general", "basis"]
    return pd.concat([f4[cols].assign(source="funnel marking"), fj[cols].assign(source="joint marking")], ignore_index=True)


def ref_figures(F: pd.DataFrame) -> pd.DataFrame:
    """Figures of every marked reference under every spec of the sweep."""
    ce, cat = M.cat_ects(), pd.read_csv(M.CAT_TABLE)
    out = []
    for ref, g in F.groupby("ref"):
        g = g.reset_index(drop=True)
        for mk, sz, el, asg in SPECS:
            spec = {"marking": mk, "size": sz, "electives": el, "assignments": asg}
            f = reference_figures(g, spec, ce, cat)
            out.append({"ref": ref, "marking": mk, "size": sz, "electives": el, "assignments": asg, "rows": len(g), **{k: f[k] for k in (
                "overlap", "N ECTS", "T ECTS", "X ECTS", "new teaching ECTS", "professor-equivalents", "lab ECTS", "one-programme share", "programme",
                "modules no EMI lecturer is suitable for")}})
    return pd.DataFrame(out)


def candidates() -> tuple[pd.DataFrame, pd.DataFrame]:
    w = pd.read_csv(OUT / "walk.csv", keep_default_na=False)
    reg = registry()
    d = pd.read_csv(OUT / "demand.csv").set_index("key")
    return w, reg, d


def check(h: pd.DataFrame, spec: dict, size: dict) -> dict:
    """The conditions of one candidate under one spec; h = its marked references under the spec's marking etc."""
    upper = (h["one-programme share"] <= spec["band_high"]).all() if spec["upper"] == "one programme" else (h["overlap"] <= spec["band_high"]).all()
    fy = size["German first-years"] if spec["german_only"] else size["first-years"]
    return {"at least 40 % already taught": bool((h["overlap"] >= spec["band_low"]).all()), "not above 80 %": bool(upper),
            "every module has a suitable EMI lecturer": bool((h["X ECTS"] <= 1e-9).all()), "no lab EMI lacks": bool((h["lab ECTS"] <= 1e-9).all()),
            "minimum class": bool(fy >= spec["min_cohort"])}


def scores(c: pd.DataFrame) -> pd.DataFrame:
    """Values 1-5 scaled over the checked set (min-max); a missing value takes 3."""
    raw = pd.DataFrame({"demand": c["new to OTH"], "labour": c["jobs within 100 km"], "fit": c["overlap mean"], "feasibility": -c["new teaching mean"],
                        "differentiation": -c["offers within 150 km (full-time)"], "regional": c["south gap"]}, index=c.index)
    s = pd.DataFrame(index=c.index)
    for k in WEIGHTS:
        x = raw[k].astype(float)
        lo, hi = x.min(), x.max()
        s[k] = (1 + 4 * (x - lo) / (hi - lo)).fillna(3.0) if hi > lo else 3.0
    return s


def main() -> None:
    F = facts()
    R = ref_figures(F)
    R.to_csv(OUT / "frame_refs.csv", index=False)
    w, reg, d = candidates()
    regi = reg.set_index("ref")
    marked = set(R["ref"])
    cc = pd.read_csv(CC_RESULTS).set_index("ref")
    rows, sens = [], []
    keys = w[w["status"] == "checked"]
    for r in keys.to_dict("records"):
        key = r["key"]
        refs = [x for x in reg.loc[reg["key"] == key, "ref"] if x in marked]
        size = d.loc[key]
        info = {"key": key, "level": r["level"], "found by": r["found by"], "references marked": len(refs),
                "references": "; ".join(f"{regi.at[x, 'institution']} ({regi.at[x, 'programme']})" + (" [part-time]" if regi.at[x, "part-time"] else "") for x in refs),
                "only part-time references": bool(refs) and all(bool(regi.at[x, "part-time"]) for x in refs),
                "first-years": float(size["first-years"]), "German first-years": float(size["German first-years"]), "international first-years": float(size["international first-years"]),
                "first-years low": float(size["first-years low"]), "first-years high": float(size["first-years high"]), "new to OTH": float(size["new to OTH"]),
                "new to OTH, German only": float(size["new to OTH, German only"]), "share from OTH": float(size["share from OTH"]), "class size from": size["class size from"],
                "jobs within 100 km": float(size["jobs within 100 km"]) if pd.notna(size["jobs within 100 km"]) else np.nan,
                "offers within 150 km (full-time)": float(size["within 150 km without part-time"]),
                "south gap": float(size["south gap (offers per first-year, rest of Germany / south)"]) if pd.notna(size["south gap (offers per first-year, rest of Germany / south)"]) and np.isfinite(size["south gap (offers per first-year, rest of Germany / south)"]) else np.nan,
                "rare": bool(size["rare (at most 5 full-time offers)"]),
                "cross-check overlap (its own marks)": "; ".join(f"{x}: {cc.at[x, 'overlap']:.0%}" for x in reg.loc[reg["key"] == key, "ref"] if x in cc.index)}
        if not refs:
            rows.append({**info, "passes": False, "reason": "no marked reference yet"})
            continue
        for vname, change in VARIANTS.items():
            spec = dict(BASE_J, **change)
            h = R[R["ref"].isin(refs) & (R["marking"] == spec["marking"]) & (R["size"] == spec["size"]) & (R["electives"] == spec["electives"]) & (R["assignments"] == spec["assignments"])]
            ok = check(h, spec, size)
            if info["only part-time references"]:
                ok["a full-time reference"] = False
            reason = "; ".join(k for k, v in ok.items() if not v)
            rec = {**info, "variant": vname, **ok, "passes": all(ok.values()), "reason": ("fails: " + reason) if reason else "passes",
                   "overlap min": float(h["overlap"].min()), "overlap max": float(h["overlap"].max()), "overlap mean": float(h["overlap"].mean()),
                   "no suitable lecturer (max credits)": float(h["X ECTS"].max()), "lab credits (max)": float(h["lab ECTS"].max()),
                   "hired teaching (max credits)": float(h["T ECTS"].max()), "new teaching min": float(h["new teaching ECTS"].min()), "new teaching max": float(h["new teaching ECTS"].max()),
                   "new teaching mean": float(h["new teaching ECTS"].mean()), "professor-equivalents max": float(h["professor-equivalents"].max()),
                   "largest share from one programme": float(h["one-programme share"].max()),
                   "modules no EMI lecturer is suitable for": " | ".join(x for x in h["modules no EMI lecturer is suitable for"] if isinstance(x, str) and x)}
            (rows if vname == "joint frame" else sens).append(rec)
    C = pd.DataFrame(rows)
    S = pd.DataFrame(sens)
    C.to_csv(OUT / "frame_candidates.csv", index=False)
    S.to_csv(OUT / "frame_sensitivities.csv", index=False)

    # decision (unchanged rule of the final frame, applied to the joint set)
    ok = C[C["passes"] == True].set_index("key")
    if len(ok) == 0:
        near = C[C["reason"].str.startswith("fails")].sort_values(["no suitable lecturer (max credits)", "lab credits (max)"])
        decision = {"outcome": "no candidate passes", "closest": near.iloc[0][["key", "reason", "no suitable lecturer (max credits)"]].to_dict() if len(near) else None}
    elif len(ok) == 1:
        k = ok.index[0]
        decision = {"outcome": "recommend" if ok.at[k, "new to OTH"] >= ONE_PASSER else "shortlist", "rule": "one passer: recommend if new to OTH >= 15", "candidate": k,
                    **{c: ok.at[k, c] for c in ("first-years", "German first-years", "new to OTH", "overlap min", "overlap max", "new teaching min", "new teaching max")}}
    else:
        sc = scores(C.set_index("key").loc[ok.index])
        rng = np.random.default_rng(SWEEP_SEED)
        wts = rng.dirichlet(np.array(list(WEIGHTS.values())) * 50, MC_DRAWS)
        tot = wts @ sc[list(WEIGHTS)].to_numpy().T
        first = pd.Series(np.bincount(tot.argmax(axis=1), minlength=len(sc)) / MC_DRAWS, index=sc.index).sort_values(ascending=False)
        base = (sc[list(WEIGHTS)] * pd.Series(WEIGHTS)).sum(axis=1).sort_values(ascending=False)
        top = first.index[0]
        decision = {"outcome": "recommend" if first.iloc[0] >= CLEAR else "shortlist", "rule": "two or more passers: first in at least 80 % of 10,000 weight draws",
                    "passers": list(ok.index), "score": base.round(3).to_dict(), "first in draws": first.round(3).to_dict(), "candidate": top,
                    **{c: ok.at[top, c] for c in ("first-years", "German first-years", "new to OTH", "overlap min", "overlap max", "new teaching min", "new teaching max")}}

    # sweep: all rules at once
    rng = np.random.default_rng(SWEEP_SEED)
    cand = C[C["references marked"] > 0].set_index("key")
    Rk = R.set_index(["marking", "size", "electives", "assignments"]).sort_index()
    wins, passes = [], {k: 0 for k in cand.index}
    for i in range(SWEEP_RUNS):
        spec = {"marking": rng.choice(["lenient", "strict"]), "size": rng.choice(["content", "size"]), "electives": rng.choice(["teachable first", "proportional"]),
                "assignments": float(rng.choice([0.0, 5.0, 10.0])), "min_cohort": float(rng.choice([15.0, 20.0, 25.0])), "german_only": bool(rng.random() < 0.5),
                "band_low": float(rng.choice([0.30, 0.40, 0.50])), "band_high": float(rng.choice([0.75, 0.80, 0.85])), "upper": rng.choice(["all EMI modules", "one programme"])}
        h_all = Rk.loc[(spec["marking"], spec["size"], spec["electives"], spec["assignments"])]
        ok_keys = []
        draw = {}
        for k in cand.index:
            refs = [x for x in reg.loc[reg["key"] == k, "ref"] if x in marked]
            h = h_all[h_all["ref"].isin(refs)]
            row = cand.loc[k]
            lo, mid, hi = row["first-years low"], row["first-years"], row["first-years high"]
            if spec["german_only"]:
                lo, mid, hi = lo, row["German first-years"], max(row["German first-years"], lo)
            fy = rng.triangular(min(lo, mid), mid, max(hi, mid)) if hi > lo else mid
            draw[k] = fy * (1 - row["share from OTH"])
            c = check(h, spec, {"first-years": fy, "German first-years": fy})
            if all(c.values()) and not row["only part-time references"]:
                ok_keys.append(k)
                passes[k] += 1
        if ok_keys:
            sub = cand.loc[ok_keys].copy()
            sub["new to OTH"] = [draw[k] for k in ok_keys]
            sc = scores(sub) if len(sub) > 1 else pd.DataFrame({k_: [3.0] for k_ in WEIGHTS}, index=sub.index)
            wt = rng.dirichlet(np.array(list(WEIGHTS.values())) * CONC)
            wins.append(sub.index[int((sc[list(WEIGHTS)].to_numpy() @ wt).argmax())])
        else:
            wins.append("no passer")
    Wn = pd.Series(wins).value_counts(normalize=True)
    sweep = pd.DataFrame({"pass share": pd.Series(passes) / SWEEP_RUNS, "win share": Wn.reindex(cand.index).fillna(0.0)}).sort_values(["win share", "pass share"], ascending=False)
    sweep.loc["no passer", "win share"] = float(Wn.get("no passer", 0.0))
    sweep.to_csv(OUT / "sweep.csv")

    # reader agreement and calibration
    key = pd.read_csv(J.KEY).set_index("row")
    first = J.split(J.read_marks("1"))[0]
    second_ = J.split(J.read_marks("2"))[0] if J.MARKS("2") else first.iloc[:0]
    ce = M.cat_ects()
    both = [r for r in second_.index if r in first.index]
    agree = pd.Series({r: not M.differs(first.loc[r], second_.loc[r], key.at[r, "ects"], ce) for r in both}, dtype=bool)
    agreement = agree.groupby(key.loc[agree.index, "ref"]).mean().round(3).to_dict() if len(agree) else {}
    cal = J.split(J.read_marks("1"))[1]
    cal_res = {}
    if len(cal):
        ck = pd.read_csv(J.CAL_KEY).set_index("row")
        f4 = M.final_facts()
        old = f4.loc[ck.loc[cal.index, "earlier row"]]
        status = lambda f: M.readings(f, "lenient", "content", ce).apply(lambda r: next(n for n in ("lab", "general", "covered", "N", "new") if r[n]), axis=1)
        a = status(cal.assign(ects=old["ects"].to_numpy()).reset_index(drop=True))
        b = status(old.reset_index(drop=True))
        cal_res = {"rows": len(cal), "same status (lenient, content)": float((a.to_numpy() == b.to_numpy()).mean()), "target": 0.85}

    res = {"decision": decision, "passers by variant": {v: S.loc[(S["variant"] == v) & S["passes"], "key"].tolist() for v in VARIANTS if v != "joint frame"},
           "sweep (top)": sweep.head(8).round(3).to_dict(orient="index"), "reader agreement (second reader, per reference)": agreement,
           "calibration": cal_res, "basis of the facts": F["basis"].value_counts().to_dict(), "candidates": int(len(C)), "with marked references": int((C["references marked"] > 0).sum())}
    write_json(OUT / "decision.json", res)
    RESULTS.mkdir(parents=True, exist_ok=True)
    for f in ("frame_candidates.csv", "frame_sensitivities.csv", "sweep.csv", "decision.json", "demand.csv", "walk.csv", "north_laender.csv", "north_subjects.csv", "demand.json"):
        shutil.copy(OUT / f, RESULTS / f)
    R.drop(columns=["modules no EMI lecturer is suitable for"]).to_csv(RESULTS / "frame_refs.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 70)
    show = ["key", "found by", "references marked", "reason", "overlap min", "overlap max", "no suitable lecturer (max credits)", "first-years", "new to OTH"]
    print(C[show].round(2).to_string())
    print(json.dumps({k: v for k, v in res.items() if k != "sweep (top)"}, indent=1, ensure_ascii=False, default=str))
    print(sweep.round(3).head(10).to_string())


if __name__ == "__main__":
    main()
