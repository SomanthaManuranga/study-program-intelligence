"""Step 2: from the 824 groups to the kinds that are new to OTH and in EMI's field (programme_steps/RULES.md, section 7).

    python -m programme_steps.step2                  # from the repository root; needs the project's data/ folder
    python -m programme_steps.step2 sheet <folder>   # also writes the lists for the readings R1 to R5 into a folder

Outputs in programme_steps/results/: step2.json, step2_cases.csv (every case and where it left), step2_kinds.csv.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

from study_program_intelligence.analysis.funnel_merge import normaliser

from .step1 import HERE, INTERIM, RES

DOCS = HERE.parent / "docs"
POINTS = ("1 teacher training", "2 far from EMI, by computer", "3 already at OTH, by computer", "4 mixed group",
          "5 not EMI's field, by reading", "6 same subject at OTH, by reading", "7 not full-time at two universities")
WORDS = "informati|computer|software|data|daten|cyber|elektro|electr|medien|media|robot|automati|mechatron|intelligen|digital"
KEY = ["type", "level"]


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    """The programmes, and one row per case with everything the points 1 to 4 need."""
    o = pd.read_csv(INTERIM / "funnel2_offer_types.csv", low_memory=False, dtype={"programme_id": str})
    s = pd.read_csv(INTERIM / "funnel2_screen.csv", float_precision="round_trip", low_memory=False)
    u = pd.read_csv(INTERIM / "funnel4_units.csv")
    c = s[KEY + ["central titles", "drop: teacher training", "drop: outside EMI", "drop: at OTH", "drop: trend"]].merge(
        u[KEY + ["main", "candidate", "dropped whole", "mixed type"]], on=KEY, validate="one_to_one")
    assert len(c) == len(s) == len(u)
    return o, c


def leave(c: pd.DataFrame) -> pd.Series:
    """Points 1 to 4: the first point that applies to a case, or an empty text."""
    out = pd.Series("", index=c.index)
    for point, hit in zip(POINTS, (c["drop: teacher training"], c["drop: outside EMI"], c["drop: at OTH"] | c["dropped whole"], c["mixed type"])):
        out[(out == "") & hit.astype(bool)] = point
    return out


def main() -> None:
    o, c = load()
    marks = pd.read_csv(DOCS / "simple_marks.csv").set_index(["candidate", "level"])
    a = o[o["assigned_type"] >= 0]
    counted = a.groupby(["assigned_type", "level"])["institution"].nunique()
    counted = set(counted[counted >= 2].index)

    c["left at"] = leave(c)
    joined = c[c["left at"] == ""]
    kinds = []
    for (cand, level), g in joined.groupby(["candidate", "level"]):
        m, groups = marks.loc[(cand, level)], sorted(int(t) for t in g["type"])
        p = a[a["assigned_type"].isin(groups) & (a["level"] == level)]
        f = p[p["full_time"]]
        point = POINTS[4] if m["emi_field"] == "no" else POINTS[5] if isinstance(m["same_subject_at_OTH"], str) else POINTS[6] if f["institution"].nunique() < 2 else ""
        kinds.append({"kind": int(cand), "level": level, "titles": m["title"], "groups": "; ".join(map(str, groups)), "full-time programmes": len(f), "universities, full-time": f["institution"].nunique(),
                      "programmes, all study forms": len(p), "EMI's field (AI mark)": m["emi_field"], "same subject at OTH": m["same_subject_at_OTH"], "OTH programmes in the groups": int(p["is_oth"].sum()), "left at": point})
    k = pd.DataFrame(kinds)
    where = k.set_index(["kind", "level"])["left at"]
    c.loc[joined.index, "left at"] = [where[(x, lv)] for x, lv in zip(joined["candidate"], joined["level"])]
    read = readings(a, k)
    left = k[k["left at"] == ""]

    old = joined[~joined["drop: trend"].astype(bool)]
    checks = {
        "A cases counted again": counted == set(zip(c["type"], c["level"])),
        "B numbers add up": bool(c["left at"].isin(("",) + POINTS).all()) and int((c["left at"] == "").sum()) == sum(len(g.split("; ")) for g in left["groups"]),
        "C no effect of the old trend filter": set(old.index) == set(joined.index),
        "D no OTH programme in a kind that is left": int(left["OTH programmes in the groups"].sum()) == 0,
    }
    at = c["left at"].value_counts()
    out = {"cases": len(c), "cases by level": c["level"].value_counts().to_dict(), "cases left at": {p: int(at.get(p, 0)) for p in POINTS}, "cases after point 4": len(joined), "kinds after joining": len(k),
           "kinds left at": {p: int((k["left at"] == p).sum()) for p in POINTS[4:]}, "kinds": len(left), "kinds by level": left["level"].value_counts().to_dict(), "groups behind the kinds": sum(len(g.split("; ")) for g in left["groups"]),
           "full-time programmes in the kinds": int(left["full-time programmes"].sum()), "cases the old trend filter would remove": int(c["drop: trend"].sum()), "checks": {n: bool(v) for n, v in checks.items()}, "reading R1": read}
    c[KEY + ["central titles", "candidate", "left at"]].rename(columns={"type": "group", "candidate": "kind"}).to_csv(RES / "step2_cases.csv", index=False, encoding="utf-8", lineterminator="\n")
    k.sort_values(["left at", "level", "full-time programmes"], ascending=[True, True, False]).to_csv(RES / "step2_kinds.csv", index=False, encoding="utf-8", lineterminator="\n")
    (RES / "step2.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if len(sys.argv) > 2 and sys.argv[1] == "sheet":
        sheets(Path(sys.argv[2]), o, a, c, left)


def readings(a: pd.DataFrame, k: pd.DataFrame) -> dict:
    """Reading R1 (step2_marks.csv): the share of the full-time programmes that belong to the kind."""
    m = pd.read_csv(HERE / "step2_marks.csv").set_index(["kind", "level"])["titles of another subject"].fillna("")
    k["belong to the kind %"], k["reading R1"] = float("nan"), ""
    for i, r in k[k["left at"] == ""].iterrows():
        p = a[a["assigned_type"].isin([int(g) for g in r["groups"].split("; ")]) & (a["level"] == r["level"]) & a["full_time"]]
        other = {t for t in m[(r["kind"], r["level"])].split("|") if t}
        assert other <= set(p["clean_title"]), (r["kind"], r["level"], other - set(p["clean_title"]))
        share = 1 - p["clean_title"].isin(other).mean()
        k.loc[i, "belong to the kind %"], k.loc[i, "reading R1"] = round(share * 100, 1), "good" if share >= 0.8 else "mixed"
    return {x: int((k["reading R1"] == x).sum()) for x in ("good", "mixed")}


def titles(p: pd.DataFrame) -> str:
    n = p["clean_title"].value_counts()
    return "; ".join(f"{t} ({x})" if x > 1 else str(t) for t, x in n.items())


def sheets(folder: Path, o: pd.DataFrame, a: pd.DataFrame, c: pd.DataFrame, left: pd.DataFrame) -> None:
    """The lists for the readings. They are working files and are not committed."""
    import yaml
    norm = normaliser(yaml.safe_load((HERE.parent / "configs" / "funnel.yaml").read_text(encoding="utf-8"))["version_4"]["title_merge"])
    f = a[a["full_time"]]
    of = lambda groups, level: f[f["assigned_type"].isin(groups) & (f["level"] == level)]
    write = lambda name, lines: (folder / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    write("R1.txt", [f"{r['kind']} {r['level']} [{r['groups']}] {r['full-time programmes']}: {titles(of([int(g) for g in r['groups'].split('; ')], r['level']))}" for r in left.to_dict("records")])
    write("R2.txt", [f"{r['level']}: {r['title']} | {r['study_form']} | {r['subjects']}" for r in o[o["is_oth"]].sort_values(["level", "title"]).to_dict("records")])
    line = lambda r: f"{r['type']} {r['level']} {len(of([r['type']], r['level']))} at {of([r['type']], r['level'])['institution'].nunique()}: {titles(of([r['type']], r['level']))}"
    write("R3.txt", [line(r) for r in c[c["left at"] == POINTS[3]].to_dict("records")])
    far = c[(c["left at"] == POINTS[1]) & c["main"].str.contains(WORDS, na=False)]
    write("R4.txt", [f"{r['type']} {r['level']} [{r['main']}]: {r['central titles']}" for r in far.to_dict("records")])
    ft = o[o["full_time"]].assign(main=lambda x: x["title"].map(norm))
    point = c.set_index(KEY)["left at"]
    lines = []
    for r in left.to_dict("records"):
        groups = [int(g) for g in r["groups"].split("; ")]
        mains = set(c.loc[c["type"].isin(groups) & (c["level"] == r["level"]), "main"])
        x = ft[(ft["level"] == r["level"]) & ft["main"].isin(mains) & ~ft["assigned_type"].isin(groups)]
        spots = [f"group {int(t)} ({point.get((t, r['level']), 'one university') or 'another kind'})" if t >= 0 else "no group" for t in x["assigned_type"]]
        if len(x):
            lines.append(f"{r['kind']} {r['level']} {sorted(mains)}: {len(x)} elsewhere, {r['full-time programmes']} here | {pd.Series(spots).value_counts().to_dict()}")
    write("R5.txt", lines)


if __name__ == "__main__":
    main()
