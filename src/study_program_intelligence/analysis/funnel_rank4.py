"""Rules version 4, Step 8: which programme, and how sure? (configs/funnel.yaml: ranking, stress_tests, decision with
version_4.verdict, ranking_inputs, new_to_oth_scenarios, decision_first; readings D1-D8 and criteria S1-S7 in
docs/criteria_funnel_v4_step8.md)

Run from the repository root, from committed code on a clean tree, after analysis.funnel_merge run and
analysis.funnel_mark4 verdict:

    python -m study_program_intelligence.analysis.funnel_rank4

The decision set is the first-20 candidates that pass the gate: the firm passers if there is one, else the
conditional passers. They are ranked on six criteria (1-5 values, the project's weights), with a Monte Carlo over the
inputs and the weights and PROMETHEE II as a cross-check; a stress grid counts how often each candidate wins when the
rules are varied. The Informatik control is shown in a separate information ranking. Nothing is edited by hand.
Outputs: data/interim/funnel4_rank_inputs.csv, funnel4_rank.csv, funnel4_stress.csv, funnel4_conditions.csv,
funnel4_step8.json; reports/funnel2/v4_step8.md.
"""

from __future__ import annotations

import itertools
import json

import numpy as np
import pandas as pd
import yaml

from .funnel_common import INTERIM, REPO_ROOT, REPORTS, config, md_table, run_stamp
from .funnel_gate4 import LIST4
from .funnel_merge import CANDIDATES4
from .funnel_rank import BARS, CRITERIA, ONE_PASSER, SINGLE_WIDEN, decide, montecarlo, promethee, score, widened
from .funnel_shortlist import value
from .funnel_types import sha

GATE4, GATE_REFS4 = INTERIM / "funnel4_gate.csv", INTERIM / "funnel4_gate_references.csv"
INPUTS4, RANK4, STRESS4, CONDITIONS4, STEP8_4 = (INTERIM / "funnel4_rank_inputs.csv", INTERIM / "funnel4_rank.csv", INTERIM / "funnel4_stress.csv",
                                                 INTERIM / "funnel4_conditions.csv", INTERIM / "funnel4_step8.json")
COMBOS = ["strict x content", "strict x size", "lenient x content", "lenient x size"]
CONDITIONAL = ["strict x content", "lenient x size", "lenient x content"]      # version_4.verdict: the order in which a condition is named
CENTRAL = "lenient x content"                 # version_4.ranking_inputs: the central value of fit and feasibility
READ_ONE = "lower end overall, upper end on one programme"
BASE = {"combination": None, "min_cohort": 20, "pool_trend": "unprojected", "overlap_band": (0.40, 0.80), "overlap_reading": READ_ONE, "one_programme_max": 0.80,
        "N_cap": np.inf, "references": "both inside", "fit_value": "rising", "feasibility_value": "included", "differentiation": "both halves anchor 10",
        "labour_measure": "median keyword", "value_anchors": "as written", "widenings": "as written"}
FACTORS = {  # D4: the factors of stress_tests.downstream_factorial that can change a set or a central score, plus the combination
    "combination": COMBOS, "min_cohort": [20, 25], "pool_trend": ["unprojected", "projected", "foreign added flat"],
    "overlap_band": [(0.40, 0.80), (0.50, 0.80), (0.30, 0.90)], "overlap_reading": [READ_ONE, "both ends on all EMI modules"],
    "one_programme_max": [0.80, 0.50, "none"], "N_cap": [np.inf, 20.0, 10.0], "references": ["both inside", "primary only"],
    "fit_value": ["rising", "flat"], "feasibility_value": ["included", "left out"], "differentiation": ["both halves anchor 10", "anchor 20", "quotient half left out"],
    "labour_measure": ["median keyword", "largest keyword"], "value_anchors": ["as written", "widened"], "widenings": ["as written", "none"]}
VALUE_KEYS = ("pool_trend", "references", "fit_value", "differentiation", "labour_measure", "value_anchors", "widenings")
GATE_KEYS = ("combination", "min_cohort", "overlap_band", "overlap_reading", "one_programme_max", "N_cap", "references")


def inputs() -> pd.DataFrame:
    """D3: one row per candidate with a module check: low / central / high of every input, and the gate figures of
    every reference under every combination."""
    chk = pd.read_csv(LIST4)
    chk = chk[chk["module check"]]
    C = pd.read_csv(CANDIDATES4, float_precision="round_trip").set_index(["candidate", "level"])
    R, G = pd.read_csv(GATE_REFS4, float_precision="round_trip"), pd.read_csv(GATE4).set_index(["candidate", "level"])
    R["combo"] = R["marking"] + " x " + R["size"]
    R["N share"] = np.where(R["new teaching ECTS"] > 0, R["N ECTS"] / R["new teaching ECTS"], np.nan)
    rows = []
    for k in chk.to_dict("records"):
        key = (int(k["candidate"]), k["level"])
        if key not in G.index:                                # no complete reference: not in the gate, named in R2
            continue
        c, rr = C.loc[key], R[(R["candidate"] == key[0]) & (R["level"] == key[1])].sort_values(["ref", "combo"])
        cen = rr[rr["combo"] == CENTRAL]
        single = rr["ref"].nunique() == 1
        row = {"type": key[0], "level": key[1], "name": k["name"], "gate order": int(k["gate order"]), "control": bool(k["control"]), "verdict": G.at[key, "verdict"],
               "references": int(rr["ref"].nunique()), "ref names": "; ".join(sorted(rr["ref"].unique())),
               "trend low": c["trend low"], "trend central": c["trend"], "trend high": c["trend high"], "trend validated": bool(c["trend validated"]),
               "net-new low": c["net-new low"], "net-new central": c["net_new"], "net-new high": c["net-new high"], "gross central": c["gross central"],
               "foreign share": c["foreign share"], "projection factor": 1.0,       # demand.model_choice: naive, so the projection is the last value
               "labour low": c["ads low"], "labour central": c["ads"], "labour high": c["ads high"],
               "fit low": float(rr["overlap"].min()) - (SINGLE_WIDEN if single else 0.0), "fit central": float(cen["overlap"].mean()),
               "fit high": float(rr["overlap"].max()) + (SINGLE_WIDEN if single else 0.0),
               "feasibility low": float(rr["N share"].min()), "feasibility central": float(cen["N share"].mean()), "feasibility high": float(rr["N share"].max()),
               "offers 90": float(c["similar_150"]), "quotient": float(c["quotient"]) if bool(c["quotient used"]) else np.nan, "quotient used": bool(c["quotient used"]),
               "trend elsewhere": c["trend elsewhere %/yr"],
               "regional low": c["kept low"], "regional central": c["kept"], "regional high": c["kept high"],
               "share from OTH (model)": c["share from OTH (central)"], "break-even share from OTH": c["break-even share from OTH"],
               **{col: c[col] for col in C.columns if col.startswith("net-new at ")},
               "primary fit": float(cen.sort_values("ref")["overlap"].iloc[0]), "primary feasibility": float(cen.sort_values("ref")["N share"].iloc[0])}
        for combo in COMBOS:
            h = rr[rr["combo"] == combo].sort_values("ref")
            for col, name in (("overlap", "overlaps"), ("one-programme share", "one-programme shares"), ("lab rows", "lab rows"), ("X ECTS", "X ECTS"), ("N ECTS", "N ECTS"),
                              ("T ECTS", "T ECTS"), ("new teaching ECTS", "new teaching ECTS"), ("professor-equivalents", "professor-equivalents")):
                row[f"{name} [{combo}]"] = "; ".join(f"{x:.6f}" for x in h[col])
        rows.append(row)
    return pd.DataFrame(rows)


def values4(c: pd.Series, vf: dict, spec: dict) -> dict[str, float]:
    """The central 1-5 value of every criterion under a spec (as funnel_rank.values, with the inputs of D3)."""
    anchors = (lambda a, log=False: widened(a, log)) if spec["value_anchors"] == "widened" else (lambda a, log=False: a)
    v = lambda x, a, log=False: float(value([x], anchors(a, log), log=log)[0])
    trend = v(c["trend central"], vf["trend_pct_per_year"])
    if np.isfinite(c["trend central"]) and not c["trend validated"] and spec["widenings"] == "as written":
        trend = min(trend, 3.0)
    factor = {"unprojected": 1.0, "projected": c["projection factor"], "foreign added flat": 1 / (1 - c["foreign share"]) if np.isfinite(c["foreign share"]) and c["foreign share"] < 1 else 1.0}[spec["pool_trend"]]
    primary = spec["references"] == "primary only"
    fit, feas = (c["primary fit"], c["primary feasibility"]) if primary else (c["fit central"], c["feasibility central"])
    out = {"demand": (trend + v(c["net-new central"] * factor, vf["net_new"])) / 2,
           "labour": v(c[f"labour {'central' if spec['labour_measure'] == 'median keyword' else 'high'}"], vf["labour_ads_within_100km_log"], True),
           "fit": ((5.0 if fit >= 0.40 else 1.0) if np.isfinite(fit) else 1.0) if spec["fit_value"] == "flat" else v(fit, vf["fit_overlap"]),
           "feasibility": v(feas, vf["feasibility_share_of_new_ects_in_N"]),
           "regional": v(c["regional central"], vf["regional_share_of_net_new_kept_in_region"])}
    offers = v(c["offers 90"], {20: 1, 0: 5} if spec["differentiation"] == "anchor 20" else vf["differentiation_similar_offers_within_150km"])
    out["differentiation"] = (offers + v(c["quotient"], vf["differentiation_bavarian_quotient"])) / 2 if c["quotient used"] and spec["differentiation"] != "quotient half left out" else offers
    return out


def passes4(c: pd.Series, spec: dict, combo: str) -> bool:
    """version_4.verdict.passes_a_combination under a spec's gate factors (band, reading, one-programme limit, N cap,
    references, minimum cohort)."""
    split = lambda name: [float(x) for x in str(c[f"{name} [{combo}]"]).split("; ")]
    ov, one, lab, x, n = split("overlaps"), split("one-programme shares"), split("lab rows"), split("X ECTS"), split("N ECTS")
    idx = [0] if spec["references"] == "primary only" else range(len(ov))
    lo, hi = spec["overlap_band"]
    one_max = np.inf if spec["one_programme_max"] == "none" else float(spec["one_programme_max"])
    for i in idx:
        band = ov[i] >= lo if spec["overlap_reading"] == READ_ONE else lo <= ov[i] <= hi
        cap = spec["N_cap"] * (1.0 if c["level"] == "bachelor" else 0.5)             # 20 / 10 for a bachelor, 10 / 5 for a master
        if not (band and one[i] <= one_max and lab[i] == 0 and x[i] <= 1e-9 and n[i] <= cap + 1e-9):
            return False
    return bool(c["gross central"] >= spec["min_cohort"])


def base_set(cands: pd.DataFrame) -> tuple[list, str]:
    """version_4.decision_first, D1, D2: the firm passers of the first 20, else the conditional passers."""
    inside = cands[~cands["control"].astype(bool)]
    firm = [c for c in inside.index if passes4(inside.loc[c], BASE, "strict x size")]
    if firm:
        return firm, "firm"
    cond = [c for c in inside.index if any(passes4(inside.loc[c], BASE, k) for k in CONDITIONAL)]
    return cond, "conditional"


def main() -> None:
    stamp, rules = run_stamp(), config()
    vf = rules["ranking"]["value_functions"]
    aw = yaml.safe_load((REPO_ROOT / "configs" / "analysis.yaml").read_text(encoding="utf-8"))["weights"]
    weights = {k: float(aw[v]) for k, v in CRITERIA.items()}
    cands = inputs()
    cands.to_csv(INPUTS4, index=False)
    cands.index = pd.MultiIndex.from_frame(cands[["type", "level"]])
    idx, inside = list(cands.index), [c for c in cands.index if not cands.at[c, "control"]]
    tie = lambda c, x: (-x, c[0], c[1] != "bachelor")                                  # definitions.ties

    # S5: every condition of the professor for every checked candidate
    cond_rows = []
    for c in idx:
        r = cands.loc[c]
        allv = lambda name, ks=COMBOS: [float(x) for k in ks for x in str(r[f"{name} [{k}]"]).split("; ")]
        ov = {k: [float(x) for x in str(r[f"overlaps [{k}]"]).split("; ")] for k in COMBOS}
        one = allv("one-programme shares")
        cond_rows.append({"candidate": r["name"][:45], "level": c[1], "gate order": int(r["gate order"]), "control": bool(r["control"]),
                          "first-years (central)": round(float(r["gross central"]), 1), "at least 20 first-years": bool(r["gross central"] >= 20),
                          "overlap by content (min-max over the handbooks)": f"{min(ov['lenient x content']):.0%}-{max(ov['lenient x content']):.0%}",
                          "overlap by credit size (min-max)": f"{min(ov['lenient x size']):.0%}-{max(ov['lenient x size']):.0%}",
                          "at least 40 % (content)": bool(min(ov["lenient x content"]) >= 0.40), "at least 40 % (size)": bool(min(ov["lenient x size"]) >= 0.40),
                          "largest share from one OTH programme": f"{max(one):.0%}", "at most 80 % from one programme": bool(max(one) <= 0.80),
                          "at most 80 % overlap with all EMI modules": bool(max(allv("overlaps")) <= 0.80),
                          "no lab EMI lacks": bool(all(x == 0 for x in allv("lab rows"))),
                          "outside teaching X, strict (max ECTS over both size readings)": round(max(allv("X ECTS", COMBOS[:2])), 1),
                          "outside teaching X, lenient (max ECTS over both size readings)": round(max(allv("X ECTS", COMBOS[2:])), 1),
                          "verdict": r["verdict"]})
    chk_all = pd.read_csv(LIST4)
    for k in chk_all[chk_all["module check"]].to_dict("records"):                    # S5: the candidates without a complete public handbook
        if (int(k["candidate"]), k["level"]) not in cands.index:
            cond_rows.append({"candidate": str(k["name"])[:45], "level": k["level"], "gate order": int(k["gate order"]), "control": bool(k["control"]),
                              "verdict": "not checked: no complete public module handbook"})
    conditions = pd.DataFrame(cond_rows).sort_values("gate order").reset_index(drop=True)
    conditions.to_csv(CONDITIONS4, index=False)

    # D4: the stress grid
    names = list(FACTORS)
    total = int(np.prod([len(v) for v in FACTORS.values()]))
    hkey = lambda spec, keys: tuple(str(spec[k]) for k in keys)
    vcache, gcache, wins, by_factor, by_combo = {}, {}, {}, {}, {k: {} for k in COMBOS}
    for levels in itertools.product(*FACTORS.values()):
        spec = dict(zip(names, levels))
        vk, gk = hkey(spec, VALUE_KEYS), hkey(spec, GATE_KEYS)
        if vk not in vcache:
            vcache[vk] = {c: values4(cands.loc[c], vf, spec) for c in inside}
        if gk not in gcache:
            gcache[gk] = [c for c in inside if passes4(cands.loc[c], spec, spec["combination"])]
        members = gcache[gk]
        feas = spec["feasibility_value"] == "included"
        win = min(members, key=lambda c: tie(c, score(vcache[vk][c], weights, feas))) if members else None
        wins[win] = wins.get(win, 0) + 1
        by_combo[spec["combination"]][win] = by_combo[spec["combination"]].get(win, 0) + 1
        w_name = "none" if win is None else f"{win[0]} {win[1]}"
        for f in names:
            by_factor[(f, str(spec[f]), w_name)] = by_factor.get((f, str(spec[f]), w_name), 0) + 1
    assert sum(wins.values()) == total
    # version_4.verdict.existing_resources_set, reported next to D4: without the factor "combination", a spec's set is its
    # firm passers, else its conditional passers
    names2 = [f for f in names if f != "combination"]
    wins2, g2 = {}, {}
    for levels in itertools.product(*[FACTORS[f] for f in names2]):
        spec = dict(zip(names2, levels))
        vk, gk = hkey(spec, VALUE_KEYS), hkey(spec, [k for k in GATE_KEYS if k != "combination"])
        if gk not in g2:
            firm = [c for c in inside if passes4(cands.loc[c], spec, "strict x size")]
            g2[gk] = firm or [c for c in inside if any(passes4(cands.loc[c], spec, k) for k in CONDITIONAL)]
        members = g2[gk]
        feas = spec["feasibility_value"] == "included"
        win = min(members, key=lambda c: tie(c, score(vcache[vk][c], weights, feas))) if members else None
        wins2[win] = wins2.get(win, 0) + 1
    total2 = sum(wins2.values())
    pd.DataFrame([{"factor": f, "level": lv, "winner": w, "specs": n} for (f, lv, w), n in by_factor.items()]).to_csv(STRESS4, index=False)

    # base decision
    members_idx, kind = base_set(cands)
    members = cands.loc[members_idx]
    V = pd.DataFrame({c: values4(cands.loc[c], vf, BASE) for c in members_idx}).T if members_idx else pd.DataFrame()
    central = pd.Series({c: score(V.loc[c].to_dict(), weights) for c in members_idx}, dtype=float)
    top = sorted(central.index, key=lambda c: tie(c, central[c]))[0] if len(central) else None
    ws = wins.get(top, 0) / total if top is not None else None
    mc = S = phi = None
    variants = {}
    if len(members) >= 2:
        mc, S = montecarlo(members, vf, weights)
        phi = promethee(V[list(CRITERIA)], weights)
        for label, kw in (("concentration 10", {"concentration": 10}), ("concentration 200", {"concentration": 200}), ("no widening", {"widen": False}),
                          ("offers half uniform on 1-5", {"offers": "uniform"})):
            m_, S_ = montecarlo(members, vf, weights, **kw)
            d_ = decide(members, central, m_, S_, ws, phi, BARS, ONE_PASSER)
            variants[label] = {"P(rank 1) of the top": d_.get("P(rank 1)"), "P(beats the runner-up)": d_.get("P(beats the runner-up)"), "outcome": d_["outcome"]}
        loo = {}
        for drop in CRITERIA:                                                         # leave one criterion out (central scores)
            w2 = {k: w for k, w in weights.items() if k != drop}
            sc2 = {c: sum(V.loc[c, k] * w for k, w in w2.items()) / sum(w2.values()) for c in members_idx}
            loo[drop] = "{} {}".format(*min(sc2, key=lambda c: tie(c, sc2[c])))
        variants["leave one criterion out: first"] = loo
    decision = decide(members, central, mc, S, ws, phi, BARS, ONE_PASSER) if len(members) else {"outcome": "no candidate passes"}
    if kind == "conditional" and decision.get("outcome") == "recommend":
        decision["outcome"] = "conditional recommendation"
    elif kind == "conditional" and len(members):
        decision["outcome"] += " (conditional passers only)"

    # information ranking with the control (never a recommendation)
    info_idx = members_idx + [c for c in idx if cands.at[c, "control"] and any(passes4(cands.loc[c], BASE, k) for k in COMBOS)]
    info = {}
    if len(info_idx) > len(members_idx):
        Vi = pd.DataFrame({c: values4(cands.loc[c], vf, BASE) for c in info_idx}).T
        ci = pd.Series({c: score(Vi.loc[c].to_dict(), weights) for c in info_idx}, dtype=float)
        mi, _ = montecarlo(cands.loc[info_idx], vf, weights)
        info = {"central scores": {f"{c[0]} {c[1]}": round(float(ci[c]), 3) for c in info_idx},
                "P(rank 1)": {f"{int(r.type)} {r.level}": round(float(r._3), 4) for r in mi.itertuples()}}

    rows = []
    for c in idx:
        vals = values4(cands.loc[c], vf, BASE)
        rows.append({"type": c[0], "level": c[1], "name": cands.at[c, "name"][:45], "gate order": int(cands.at[c, "gate order"]), "control": bool(cands.at[c, "control"]),
                     "verdict": cands.at[c, "verdict"], "in the decision set": c in members_idx, **{f"value {k}": vals[k] for k in CRITERIA},
                     "central score": score(vals, weights),
                     "P(rank 1)": float(mc.set_index(["type", "level"]).loc[c, "P(rank 1)"]) if mc is not None and c in members_idx else np.nan,
                     "PROMETHEE net flow": float(phi[c]) if phi is not None and c in members_idx else np.nan,
                     "specs won (share of the grid)": wins.get(c, 0) / total})
    rank = pd.DataFrame(rows).sort_values(["in the decision set", "central score"], ascending=[False, False])
    rank.to_csv(RANK4, index=False)

    label = lambda c: "none" if c is None else f"{c[0]} {c[1]}"
    name_of = lambda c: cands.at[c, "name"][:45]
    sentences = []
    if top is not None:
        t = cands.loc[top]
        cond = t["verdict"]
        passing = next(k for k in CONDITIONAL if passes4(t, BASE, k)) if kind == "conditional" else "strict x size"
        g = lambda col, combo: [float(x) for x in str(t[f"{col} [{combo}]"]).split("; ")]
        sentences = [
            f"Decision set ({kind} passers of the first 20): {', '.join(name_of(c) for c in members_idx)}.",
            f"Outcome by the decision rule: {decision['outcome']}: {name_of(top)} ({top[1]}), verdict '{cond}'.",
            f"New teaching: {min(g('new teaching ECTS', 'strict x size')):.1f}-{max(g('new teaching ECTS', 'strict x size')):.1f} ECTS under strict x size "
            f"({min(g('professor-equivalents', 'strict x size')):.2f}-{max(g('professor-equivalents', 'strict x size')):.2f} professor-equivalents), "
            f"{min(g('new teaching ECTS', passing)):.1f}-{max(g('new teaching ECTS', passing)):.1f} ECTS under {passing} "
            f"({min(g('professor-equivalents', passing)):.2f}-{max(g('professor-equivalents', passing)):.2f}); outside teaching under strict marking: up to {max(g('X ECTS', 'strict x size')):.1f} ECTS.",
            f"First-years: {t['gross central']:.1f} (central), {t['net-new central']:.1f} new to OTH at the model's share of {t['share from OTH (model)']:.0%} "
            f"(range {t['net-new low']:.1f}-{t['net-new high']:.1f}); below 15 new if more than {t['break-even share from OTH']:.0%} come from OTH's own programmes.",
        ]
    res = {"stamp": stamp, "weights": weights, "candidates checked": len(idx), "decision set kind": kind, "decision set": [label(c) for c in members_idx],
           "central scores": {label(c): round(float(central[c]), 4) for c in members_idx}, "decision": decision, "win share of the top": ws,
           "winners over the grid": {label(w): n / total for w, n in wins.items()}, "specs": total,
           "winners within each combination": {k: {label(w): n / sum(v.values()) for w, n in v.items()} for k, v in by_combo.items()},
           "winners with the set of each spec as its firm, else its conditional passers (no combination factor)": {"specs": total2, **{label(w): n / total2 for w, n in wins2.items()}},
           "decision under other readings": variants, "information ranking with the control": info, "sentences": sentences,
           "inputs": {f.name: sha(f) for f in (CANDIDATES4, GATE4, GATE_REFS4, LIST4)}, "files": {f.name: sha(f) for f in (INPUTS4, RANK4, STRESS4, CONDITIONS4)}}
    STEP8_4.write_text(json.dumps(res, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    REPORTS.mkdir(parents=True, exist_ok=True)
    show = ["name", "level", "gate order", "control", "in the decision set", *[f"value {k}" for k in CRITERIA], "central score", "P(rank 1)", "PROMETHEE net flow", "specs won (share of the grid)"]
    (REPORTS / "v4_step8.md").write_text("\n".join([
        "# Rules version 4, Step 8: decision (generated)", "", f"Code commit {stamp['commit']}, run on {stamp['date']}, tracked files clean: {stamp['clean']}.", "",
        *[f"- {s}" for s in sentences], "", "## The professor's conditions, candidate by candidate", "", md_table(conditions), "",
        "## Values, scores and probabilities", "", md_table(rank[show].round(3)), "",
        "## Winners over the stress grid", "", f"{total} specs: {res['winners over the grid']}", "", f"Within each combination: {res['winners within each combination']}"]) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False, default=float), flush=True)


if __name__ == "__main__":
    main()
