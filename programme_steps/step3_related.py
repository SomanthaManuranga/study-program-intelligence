"""Extra test of step 3: all related OTH programmes count, not only the closest one (programme_steps/RULES.md, section 9).

    python -m programme_steps.step3_related        # from the repository root; needs the project's data/ folder

The list and the rule of step 3 are not changed. Outputs in programme_steps/results/: step3_related.json, step3_related.csv.
"""

from __future__ import annotations

import json
import warnings

import pandas as pd

from .step1 import RES
from .step3 import ADDED, LIMIT, Count, the_list


def main() -> None:
    warnings.simplefilter("ignore")
    c, k = Count(), the_list()
    now = pd.read_csv(RES / "step3_kinds.csv").set_index(["kind", "level"])
    rows = []
    for r in k.to_dict("records"):
        groups = [int(g) for g in r["groups"].split("; ")] if r["groups"] else []
        titled = c.titled(ADDED[r["kind"]][1]) if r["kind"] in ADDED else None
        x = {v: c.of(r["level"], groups, titled, v) for v in ("step 3", "A", "B", "C")}
        s = {v: x[v]["students new to OTH"] for v in x}
        rows.append({"kind": r["kind"], "level": r["level"], "name": r["name"], "step 3": s["step 3"], "A related, one place per city": s["A"], "B related, each on its own": s["B"], "C related, both sides": s["C"],
                     "from OTH %, step 3": x["step 3"]["from the closest OTH programme %"], "from OTH %, A": x["A"]["from the closest OTH programme %"], "place factor, A": x["A"]["place factor"],
                     "stays in step 3": bool(s["step 3"] >= LIMIT), "below 20 with all related OTH programmes": bool(s["step 3"] >= LIMIT > s["A"]),
                     "closest": x["step 3"]["closest OTH programme by text"], "related": x["A"]["related"], "related programmes": len(x["A"]["related"].split("; "))})
    t = pd.DataFrame(rows)
    a, b, cc = t["A related, one place per city"], t["B related, each on its own"], t["C related, both sides"]
    stay = t[t["stays in step 3"]]
    gap = max(abs(x - now.loc[(kd, lv), "students new to OTH"]) for x, kd, lv in zip(t["step 3"], t["kind"], t["level"]))
    checks = {"A the code gives the numbers of step 3": bool(gap <= 0.001), "B never higher": bool((a <= t["step 3"] + 1e-9).all() and (b <= a + 1e-9).all()),
              "C the closest programme is among the related": bool(all(near in rel for near, rel in zip(t["closest"], t["related"])))}
    names = lambda m: t.loc[m, "name"].tolist()
    out = {"kinds": len(t), "stay in step 3": len(stay), "stay in A": int((a >= LIMIT).sum()), "stay in B": int((b >= LIMIT).sum()), "stay in C": int((cc >= LIMIT).sum()),
           "fall below 20 in A": names(t["stays in step 3"] & (a < LIMIT)), "fall below 20 in B": names(t["stays in step 3"] & (b < LIMIT)), "fall below 20 in C": names(t["stays in step 3"] & (cc < LIMIT)),
           "new above 20 in C": names(~t["stays in step 3"] & (cc >= LIMIT)), "kinds with the same number in A": int(((t["step 3"] - a).abs() < 0.05).sum()), "largest difference to step 3": round(gap, 5), "checks": checks}
    num = t.select_dtypes("float").columns
    t[num] = t[num].round(3)
    t.sort_values("step 3", ascending=False).to_csv(RES / "step3_related.csv", index=False, encoding="utf-8", lineterminator="\n")
    (RES / "step3_related.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
