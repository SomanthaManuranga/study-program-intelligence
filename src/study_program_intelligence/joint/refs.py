"""The reference handbooks of the joint set: one registry over the funnel's, the cross-check's and the new ones.

    python -m study_program_intelligence.joint.refs            # prints the registry; writes docs/joint_references.csv

A reference is one programme's module handbook as a table (module, ects, kind, content). The funnel's tables are in
data/interim/funnel4_refs, the cross-check's in data/interim/crosscheck/verification/handbook_modules.csv, the new ones
in data/interim/joint/refs (<slug>_<a|b>.csv with <slug>_<a|b>.json; tries_<slug>.json records the offers tried).
The registry holds names, links and sizes only; module text is never committed.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .common import CROSSCHECK_PART_TIME, CROSSCHECK_REFS, CROSSCHECK_TOTAL, DOCS, FUNNEL_NO_HANDBOOK, INTERIM, LEVELS, OUT, PART_TIME, REFS

F4 = INTERIM / "funnel4_refs"
CC_MODULES = INTERIM / "crosscheck" / "verification" / "handbook_modules.csv"
LEFT_OUT = ("thesis", "internship", "practical semester")
COMPLETE = 0.8


def a_keys() -> dict:
    """funnel candidate and level -> joint key (from the walk's crosswalk)."""
    n = pd.read_csv(OUT / "nominees.csv", keep_default_na=False)
    return {(int(r["a candidate"]), r["level"]): r["key"] for r in n[n["route"] == "A"].to_dict("records")}


def listed_share(t: pd.DataFrame, meta: dict) -> float:
    e = pd.to_numeric(t["ects"], errors="coerce")
    listed = float(e[t["kind"] != "elective"].sum()) + min(float(e[t["kind"] == "elective"].sum()), float(meta.get("elective_ects_required") or 0.0))
    return listed / float(meta["programme_ects"])


def registry() -> pd.DataFrame:
    keys, rows = a_keys(), []
    for f in sorted(F4.glob("*_[ab].json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        t = pd.read_csv(f.with_suffix(".csv"))
        lv = LEVELS[m["level"]]
        rows.append({"ref": f.stem, "key": keys[(int(m["candidate"]), lv)], "level": lv, "team": "funnel", "institution": m["institution"], "programme": m["title"],
                     "part-time": PART_TIME in str(m["title"]).lower(), "programme credits": float(m["programme_ects"]), "elective credits required": float(m.get("elective_ects_required") or 0),
                     "counted modules": int((~t["kind"].isin(LEFT_OUT)).sum()), "complete": bool(listed_share(t, m) >= COMPLETE), "handbook": m.get("handbook_url", "")})
    if CC_MODULES.exists():
        for ref, g in pd.read_csv(CC_MODULES).groupby("ref"):
            inst, _, prog = g["reference"].iloc[0].partition(", ")
            rows.append({"ref": ref, "key": CROSSCHECK_REFS[ref], "level": CROSSCHECK_REFS[ref][-2:], "team": "cross-check", "institution": inst, "programme": prog,
                         "part-time": ref in CROSSCHECK_PART_TIME, "programme credits": float(CROSSCHECK_TOTAL[ref]), "elective credits required": np.nan,
                         "counted modules": int(len(g)), "complete": True, "handbook": ""})
    for f in sorted(x for x in REFS.glob("*_[ab].json") if not x.name.startswith("tries_")):
        m = json.loads(f.read_text(encoding="utf-8"))
        t = pd.read_csv(f.with_suffix(".csv"))
        ok = bool(listed_share(t, m) >= COMPLETE and pd.to_numeric(t["ects"], errors="coerce").notna().all())
        rows.append({"ref": f.stem, "key": m["key"], "level": m["key"][-2:], "team": "joint", "institution": m["institution"], "programme": m["title"],
                     "part-time": bool(m.get("part_time", False)), "programme credits": float(m["programme_ects"]), "elective credits required": float(m.get("elective_ects_required") or 0),
                     "counted modules": int((~t["kind"].isin(LEFT_OUT)).sum()), "complete": ok, "handbook": m.get("handbook_url", "")})
    return pd.DataFrame(rows)


def status() -> dict:
    """key -> "checked" (a complete reference exists) or "no handbook" (tries used up, none complete)."""
    reg = registry()
    out = {k: "checked" for k in reg.loc[reg["complete"], "key"].unique()}
    for f in sorted(REFS.glob("tries_*.json")):
        t = json.loads(f.read_text(encoding="utf-8"))
        if t.get("outcome") == "no handbook" and t["key"] not in out:
            out[t["key"]] = "no handbook"
    for (cand, _), key in a_keys().items():
        if cand in FUNNEL_NO_HANDBOOK and key not in out:
            out[key] = "no handbook"
    return out


def main() -> None:
    reg = registry()
    reg.to_csv(DOCS / "joint_references.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 240)
    pd.set_option("display.max_colwidth", 60)
    print(reg.drop(columns=["handbook"]).to_string())


if __name__ == "__main__":
    main()
