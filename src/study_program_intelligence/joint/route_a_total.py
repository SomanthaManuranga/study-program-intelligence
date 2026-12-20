"""Route A with international students from Step 1 (docs/criteria_route_a_total.md, T1 to T3).

    python -m study_program_intelligence.joint.route_a_total

Takes the funnel's candidates (funnel4_candidates.csv) and replaces the German student numbers by German plus
international ones: the trend and its validation, the screen's trend line, the first-years and the students new to OTH.
Everything else keeps its stored value. Output: data/interim/joint_a_total/order.csv and list.csv.
"""

from __future__ import annotations

import json
import warnings

import numpy as np
import pandas as pd
import yaml

from ..analysis.funnel_demand import tables
from ..analysis.funnel_gate4 import emi_marks
from ..analysis.funnel_merge import CALIBRATION, SUBJECT_MAP, pool_weights, slope_pct
from ..analysis.funnel_shortlist import scores
from ..analysis.funnel_units import SERIES, STEP3, backtest, config, pool_series
from .common import FIRST_A, INTERIM, LEVELS, MIN_COHORT, REPO
from .walk import OFFERS, ORDER4

OUT_T = INTERIM / "joint_a_total"


def main() -> None:
    warnings.simplefilter("ignore")
    OUT_T.mkdir(parents=True, exist_ok=True)
    rules = config()
    vf = rules["ranking"]["value_functions"]
    weights = yaml.safe_load((REPO / "configs" / "analysis.yaml").read_text(encoding="utf-8"))["weights"]
    cal = pd.read_csv(CALIBRATION, float_precision="round_trip")
    bar = float(json.loads(STEP3.read_text(encoding="utf-8"))["calibration"]["bar"])
    top = float(cal.loc[cal["emi"].astype(bool), "score"].quantile(0.9))
    c = pd.read_csv(ORDER4, float_precision="round_trip")
    inputs = ["trend", "trend validated", "net_new", "ads", "similar_150", "quotient used", "quotient", "kept", "emi score"]
    old = scores(c[inputs], vf, weights, bar, top)["pre-gate score"]
    assert np.allclose(old, c["pre-gate score"]) and (old.rank(ascending=False, method="first") == c["gate order"]).all()      # reproduces the stored order

    d = pd.read_csv(OFFERS, low_memory=False, dtype={"programme_id": str})
    smap = pd.read_csv(SUBJECT_MAP).set_index("label")["code"].to_dict()
    tab = tables()
    g, f = tab[("BY", "German")], tab[("BY", "foreign")]
    n = c.copy()
    for i, r in c.iterrows():
        kind, y0, y1, last = SERIES[r["level"]]
        a = d[d["assigned_type"].isin([int(t) for t in str(r["types"]).split("; ")]) & (d["level"] == r["level"])]
        w = pool_weights(a, smap)
        ger = pool_series(g.loc[kind], w)
        assert np.isclose(slope_pct(ger, y0, y1), r["trend"], equal_nan=True)
        y = ger.add(pool_series(f.loc[kind], w).reindex(ger.index).fillna(0.0))
        bt = backtest(y, last, rules["demand"])
        share = r["foreign share"] if np.isfinite(r["foreign share"]) and r["foreign share"] < 1 else 0.0      # f = 1: no German student, nothing to scale
        n.loc[i, ["trend", "gross central", "net_new"]] = [slope_pct(y, y0, y1), r["gross central"] / (1 - share), r["net_new"] / (1 - share)]
        n.loc[i, "trend validated"] = bool(bt["validated"])
    n["German trend"], n["German first-years"], n["place with German students only"] = c["trend"], c["gross central"], c["gate order"]
    n["dropped by the trend"] = (n["trend"] < rules["screen"]["trend"]["drop_if_below"]) & n["trend validated"].astype(bool)
    new = scores(n[inputs], vf, weights, bar, top)
    n[new.columns] = new
    n = n[~n["dropped by the trend"]].assign(lv=lambda x: x["level"].map({"bachelor": 0, "master": 1}))
    n = n.sort_values(["pre-gate score", "candidate", "lv"], ascending=[False, True, True]).drop(columns="lv").reset_index(drop=True)
    n["gate order"] = np.arange(1, len(n) + 1)
    n.to_csv(OUT_T / "order.csv", index=False)

    marks = emi_marks().drop_duplicates(["type", "level"], keep="last").set_index(["type", "level"])["label"]
    rows = []
    for r in n.head(FIRST_A).to_dict("records"):
        types = [int(t) for t in str(r["types"]).split("; ")]
        lab = [marks.get((t, r["level"]), "not marked") for t in types]
        field = True if any(x in ("yes", "partly") for x in lab) else (None if "not marked" in lab else False)
        small, mixed = r["gross central"] < MIN_COHORT, bool(r["mixed"])
        rows.append({"place": r["gate order"], "before": r["place with German students only"], "candidate": r["candidate"], "level": LEVELS[r["level"]], "name": r["name"],
                     "first-years": round(r["gross central"], 1), "trend": round(r["trend"], 1), "validated": r["trend validated"], "marks": "; ".join(lab), "field": field,
                     "reason": "; ".join(x for x, bad in (("outside EMI's field", field is False), ("field not marked", field is None), ("mixed type", mixed), ("below 20 first-years", small)) if bad)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT_T / "list.csv", index=False)
    print("on the list:", len(n), "| dropped by the trend:", int(len(c) - len(n)))
    print(out.assign(name=out["name"].str[:60]).to_string())


if __name__ == "__main__":
    main()
