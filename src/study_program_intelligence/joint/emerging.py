"""Side analysis: emerging technologies (docs/criteria_joint_v2.md, last section). Same tests as the main set; reported
apart from the main decision.

    python -m study_program_intelligence.joint.emerging        # after the marks of rounds r6-r7 and joint.frame2

Outputs: data/interim/joint/emerging_candidates.csv, emerging.json; results/joint_v2/emerging_*.
"""

from __future__ import annotations

import json
import shutil

import numpy as np
import pandas as pd

from . import demand as DM
from . import frame2 as F2
from .common import OUT, write_json
from .refs import registry, status

NOMINEES = OUT / "emerging_nominees.csv"


def main() -> None:
    nom = pd.read_csv(NOMINEES)
    st = status()
    walk = pd.DataFrame([{"key": r["key"], "level": "BA" if r["level"] == "bachelor" else "MA", "a candidate": int(r["candidate"]),
                          "status": st.get(r["key"], "no handbook"), "found by": "emerging-technology check"} for r in nom.to_dict("records")])
    walk.to_csv(OUT / "emerging_walk.csv", index=False)
    D, _ = DM.demand(walk[walk["status"] == "checked"])
    D = DM.horizon(D).set_index("key")
    main_cols = pd.read_csv(OUT / "demand.csv", nrows=1).columns
    for c in main_cols:
        if c not in D.columns and c != "key":
            D[c] = np.nan                                              # the cross-check's columns (south gap and others) do not exist for funnel-only candidates
    D.to_csv(OUT / "emerging_demand.csv")
    L = F2.labour_values(D)
    R = F2.ref_figures()                                               # all marked references, the emerging ones included
    keys = list(D.index)
    reg = registry()
    C = F2.evaluate(R, keys, reg, D, L, dict(F2.BASE))
    C = pd.concat([C, pd.DataFrame([{"key": k, "passes": False, "reason": "no complete full-time handbook"} for k in walk.loc[walk["status"] != "checked", "key"]])], ignore_index=True)
    C.to_csv(OUT / "emerging_candidates.csv", index=False)
    # for information: the emerging passers added to the main passers, same ranking
    main_ = pd.read_csv(OUT / "v2_candidates.csv")
    both = pd.concat([main_, C[C["passes"] == True]], ignore_index=True)
    base, first = F2.rank(both, dict(F2.BASE), np.random.default_rng(F2.SEED))
    res = {"nominees": len(nom), "with a handbook": int((walk["status"] == "checked").sum()), "passers": C.loc[C["passes"] == True, "key"].tolist(),
           "fails": dict(zip(C.loc[C["passes"] != True, "key"], C.loc[C["passes"] != True, "reason"])),
           "if added to the main passers (information only)": {"score": base.round(3).to_dict(), "first in draws": first.round(3).to_dict()}}
    write_json(OUT / "emerging.json", res)
    for f in ("emerging_candidates.csv", "emerging.json", "emerging_demand.csv"):
        shutil.copy(OUT / f, F2.RESULTS2 / f)
    pd.set_option("display.width", 250)
    print(C[["key", "reason", "overlap min", "overlap max", "N max", "X max", "lab max", "first-years", "new to OTH 2032", "labour value"]].round(2).to_string())
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
