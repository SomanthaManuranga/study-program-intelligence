"""The final frame: the decision under Soma's answers (configs/funnel.yaml, version_4.deviations, sixth entry;
readings G1-G5 and criteria H1-H6 in docs/criteria_funnel_final.md)

Run from the repository root, from committed code on a clean tree, after analysis.funnel_mark4 verdict and
analysis.funnel_rank4:

    python -m study_program_intelligence.analysis.funnel_final

Every module of a new programme needs a suitable existing EMI lecturer (no new and no hired lecturers); suitable means
the same field (lenient marking); content counts (two 5-ECTS EMI modules may cover one module); the overlap with all
EMI modules lies between 40 % and 80 %; at least 20 first-years; electives are filled first from those an EMI lecturer
can teach. Each condition is shown for every candidate, with one-at-a-time sensitivities.
Outputs: data/interim/funnel5_frame.csv (reference x variant), funnel5_candidates.csv (candidate x variant),
funnel5_decision.json; reports/funnel2/final_frame.md.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import yaml

from .funnel_common import INTERIM, REPO_ROOT, REPORTS, md_table, run_stamp
from .funnel_gate4 import LIST4
from .funnel_mark4 import CAT_TABLE, FAMILY, TAUGHT, cat_ects, final_facts, numbers, readings
from .funnel_merge import CANDIDATES4
from .funnel_types import sha

FRAME, CANDS5, DECISION5 = INTERIM / "funnel5_frame.csv", INTERIM / "funnel5_candidates.csv", INTERIM / "funnel5_decision.json"
SWS_PER_ECTS, SWS_A_YEAR = 0.8, 36.0
ONE_PASSER, MIN_COHORT = 15.0, 20.0
BASE = {"marking": "lenient", "size": "content", "electives": "teachable first", "assignments": 0.0, "min_cohort": MIN_COHORT, "upper": "all EMI modules"}
VARIANTS = {                                                   # G3: one at a time
    "final frame": {},
    "electives split as all listed electives (rule as written)": {"electives": "proportional"},
    "credit-size reading": {"size": "size"},
    "strict marking (topic must exist at EMI)": {"marking": "strict"},
    "teaching assignments up to 10 ECTS allowed": {"assignments": 10.0},
    "minimum cohort 25": {"min_cohort": 25.0},
    "80 % end on one existing programme": {"upper": "one programme"},
}


def weights(g: pd.DataFrame, r: pd.DataFrame, taught: float, electives: str) -> pd.Series:
    """F6: the ECTS each counted row contributes. Compulsory rows count in full; the elective ECTS needed up to the
    taught ECTS are filled from the electives, first from the teachable ones (covered or N, no lab) when electives =
    "teachable first", split by ECTS inside each pool; with "proportional" from all listed electives (feasibility_gate
    .references.electives)."""
    w = pd.Series(0.0, index=g.index)
    comp, elec = g["kind"] == "compulsory", g["kind"] == "elective"
    w[comp] = g.loc[comp, "ects"]
    c, e = float(g.loc[comp, "ects"].sum()), float(g.loc[elec, "ects"].sum())
    fill = min(max(taught - c, 0.0), e)
    if fill <= 0 or e <= 0:
        return w
    if electives == "proportional":
        w[elec] = g.loc[elec, "ects"] * fill / e
        return w
    teach = elec & (r["covered"] | r["N"]) & ~r["lab"]
    rest = elec & ~teach
    et, eu = float(g.loc[teach, "ects"].sum()), float(g.loc[rest, "ects"].sum())
    ft = min(fill, et)
    if et > 0:
        w[teach] = g.loc[teach, "ects"] * ft / et
    if fill - ft > 0 and eu > 0:
        w[rest] = g.loc[rest, "ects"] * (fill - ft) / eu
    return w


def reference_figures(g: pd.DataFrame, spec: dict, ce: dict, cat: pd.DataFrame) -> dict:
    """One reference handbook under a spec: overlap, N / T / X ECTS, lab, one-programme share."""
    lv = g["level"].iloc[0]
    r = readings(g, spec["marking"], spec["size"], ce)
    gen = float(g.loc[r["general"], "ects"].sum()) if spec["size"] == "size" else 0.0      # general modules leave the size base (computed before they are dropped)
    keep = r["counts"]
    g, r = g[keep], r[keep]
    taught = TAUGHT[lv] - gen
    w = weights(g, r, taught, spec["electives"])
    counted = float(w.sum())
    share = lambda flag: float(w[flag].sum()) / counted if counted else np.nan
    cov, n_, new, lab = share(r["covered"]), share(r["N"]), share(r["new"]), share(r["lab"])
    new_ects = (1 - cov) * taught
    t_ects = min(new * taught, spec["assignments"])
    x_ects = new * taught - t_ects + lab * taught
    tag = "_ba_" if lv == "bachelor" else "_ma_"
    progs_of = {k: {FAMILY.get(p, p) for p in str(ps).split("; ")} for k, ps in zip(cat["number"], cat["programmes"])}
    best, name = 0.0, ""
    for p in sorted({FAMILY.get(p, p) for ps in cat["programmes"] for p in str(ps).split("; ") if tag in p}):
        hit = pd.Series([bool(cv and not gn and any(p in progs_of.get(x, set()) for x in numbers(cg)))
                         for cv, gn, cg in zip(r["covered"], r["general"], g["covering"])], index=g.index)
        s = share(hit)
        if s > best:
            best, name = s, p
    beyond = g.index[(r["new"] | r["lab"]) & (w > 0)]
    return {"overlap": cov, "N ECTS": n_ * taught, "T ECTS": t_ects, "X ECTS": x_ects, "new teaching ECTS": new_ects,
            "professor-equivalents": new_ects * SWS_PER_ECTS / SWS_A_YEAR, "lab ECTS": lab * taught, "taught base": taught,
            "one-programme share": best, "programme": name,
            "modules no EMI lecturer is suitable for": "; ".join(f"{g.at[i, 'module']} ({g.at[i, 'kind']}, {g.at[i, 'ects']:g} ECTS)" for i in beyond)}


def main() -> None:
    stamp = run_stamp()
    f, ce, cat = final_facts(), cat_ects(), pd.read_csv(CAT_TABLE)
    chk = pd.read_csv(LIST4)
    chk = chk[chk["module check"] & ((chk["gate order"] <= 20) | chk["control"])]      # G1: the first 20 and the control
    C = pd.read_csv(CANDIDATES4, float_precision="round_trip").set_index(["candidate", "level"])
    rows, cands = [], []
    for vname, change in VARIANTS.items():
        spec = dict(BASE, **change)
        for (ref), g in f.groupby("ref"):
            g = g.reset_index()
            rows.append({"variant": vname, "ref": ref, "candidate": int(g["candidate"].iloc[0]), "level": g["level"].iloc[0], **reference_figures(g, spec, ce, cat)})
    F = pd.DataFrame(rows)
    F.to_csv(FRAME, index=False)
    for vname, change in VARIANTS.items():
        spec = dict(BASE, **change)
        for k in chk.to_dict("records"):
            key = (int(k["candidate"]), k["level"])
            h = F[(F["variant"] == vname) & (F["candidate"] == key[0]) & (F["level"] == key[1])]
            out = {"variant": vname, "candidate": key[0], "level": key[1], "name": str(k["name"])[:45], "gate order": int(k["gate order"]), "control": bool(k["control"])}
            if h.empty:
                cands.append({**out, "passes": False, "reason": "not checked: no complete public module handbook"})
                continue
            gross = float(C.at[key, "gross central"])
            upper_ok = (h["one-programme share"] <= 0.80).all() if spec["upper"] == "one programme" else (h["overlap"] <= 0.80).all()
            checks = {"at least 40 % already taught": bool((h["overlap"] >= 0.40).all()), "not above 80 %": bool(upper_ok),
                      "every module has a suitable EMI lecturer": bool((h["X ECTS"] <= 1e-9).all()), "no lab EMI lacks": bool((h["lab ECTS"] <= 1e-9).all()),
                      f"at least {spec['min_cohort']:g} first-years": bool(gross >= spec["min_cohort"])}
            reason = "; ".join(k_ for k_, ok in checks.items() if not ok)
            cands.append({**out, **checks, "passes": all(checks.values()), "reason": ("fails: " + reason) if reason else "passes",
                          "overlap (min-max)": f"{h['overlap'].min():.3f}-{h['overlap'].max():.3f}", "largest share from one programme": round(float(h["one-programme share"].max()), 3),
                          "beyond existing resources (max ECTS)": round(float(h["X ECTS"].max()), 1), "teaching assignments (max ECTS)": round(float(h["T ECTS"].max()), 1),
                          "new teaching ECTS (min-max)": f"{h['new teaching ECTS'].min():.1f}-{h['new teaching ECTS'].max():.1f}",
                          "professor-equivalents (min-max)": f"{h['professor-equivalents'].min():.2f}-{h['professor-equivalents'].max():.2f}",
                          "first-years": round(gross, 1), "new to OTH": round(float(C.at[key, "net_new"]), 1),
                          "modules no EMI lecturer is suitable for": " | ".join(x for x in h["modules no EMI lecturer is suitable for"] if x)})
    K = pd.DataFrame(cands)
    K.to_csv(CANDS5, index=False)

    # G1, G2: the decision under the final frame
    base = K[K["variant"] == "final frame"]
    inside = base[~base["control"] & base["passes"]]
    control = base[base["control"]]
    if len(inside) == 0:
        near = base[~base["control"] & base["reason"].str.startswith("fails")].sort_values("beyond existing resources (max ECTS)")
        decision = {"outcome": "no candidate passes", "closest": near.iloc[0][["name", "level", "reason"]].to_dict() if len(near) else None}
    elif len(inside) == 1:
        c = inside.iloc[0]
        key = (int(c["candidate"]), c["level"])
        nn, gross = float(C.at[key, "net_new"]), float(C.at[key, "gross central"])
        decision = {"outcome": "recommend" if nn >= ONE_PASSER else "shortlist", "rule": "decision.rule.one: one passer, recommend if new to OTH >= 15",
                    "candidate": c["name"], "level": c["level"], "first-years": round(gross, 1), "new to OTH": round(nn, 1),
                    "new to OTH range": [round(float(C.at[key, "net-new low"]), 1), round(float(C.at[key, "net-new high"]), 1)],
                    "share from OTH (model)": round(float(C.at[key, "share from OTH (central)"]), 3), "break-even share from OTH": round(float(C.at[key, "break-even share from OTH"]), 3),
                    "new to OTH at 35 % / 50 % from OTH": [round(float(C.at[key, "net-new at 35% from OTH"]), 1), round(float(C.at[key, "net-new at 50% from OTH"]), 1)],
                    **{k: c[k] for k in ("overlap (min-max)", "largest share from one programme", "new teaching ECTS (min-max)", "professor-equivalents (min-max)")}}
    else:
        decision = {"outcome": "two or more passers: rank with funnel_rank4 (not expected by this code)", "passers": inside["name"].tolist()}
    sens = {v: {r["name"]: ("passes" if r["passes"] else r["reason"]) for r in K[(K["variant"] == v) & (K["reason"] != "not checked: no complete public module handbook")].to_dict("records")}
            for v in VARIANTS}
    res = {"stamp": stamp, "frame": BASE, "decision": decision, "control (Informatik, 25th, never in the set)": control.iloc[0][["passes", "reason"]].to_dict() if len(control) else None,
           "passers by variant": {v: K[(K["variant"] == v) & K["passes"] & ~K["control"]]["name"].tolist() for v in VARIANTS}, "verdicts by variant": sens,
           "inputs": {p.name: sha(p) for p in (CANDIDATES4, LIST4, CAT_TABLE)}, "files": {p.name: sha(p) for p in (FRAME, CANDS5)}}
    DECISION5.write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    show = ["name", "level", "gate order", "control", "reason", "overlap (min-max)", "beyond existing resources (max ECTS)", "first-years", "new to OTH"]
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "final_frame.md").write_text("\n".join([
        "# The final frame (generated)", "", f"Code commit {stamp['commit']}, run on {stamp['date']}, tracked files clean: {stamp['clean']}.", "",
        f"Decision: {json.dumps(decision, ensure_ascii=False, default=str)}", "", "## Final frame", "", md_table(base[show].fillna("")), "",
        "## Passers by variant", "", *[f"- {v}: {', '.join(p) or 'none'}" for v, p in res["passers by variant"].items()]]) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False, default=str), flush=True)


if __name__ == "__main__":
    main()
