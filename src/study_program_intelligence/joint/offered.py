"""C2 (rules version 2): which EMI modules are actually offered (docs/criteria_joint_v2.md).

    python -m study_program_intelligence.joint.offered sheet     # the reader's sheet for unsure and unscheduled modules
    (a blind reader writes docs/joint_offered_marks.csv: number, decision, timetable, reason)
    python -m study_program_intelligence.joint.offered table     # data/interim/joint/offered.csv

An EMI catalogue entry (E number; copies of one module in several handbooks are one entry) is offered if one of its
copies is in the timetables of summer 2026 or winter 2026/27 (crosscheck.timetable_link: exact title, timetable code,
or close title at 0.88 or more), or if it is a structural module (thesis, project work, elective slot, practical
semester). An "unsure" or "not scheduled" entry goes to a blind reader who compares it with the timetable subjects.
"""

from __future__ import annotations

import json
import sys

import pandas as pd

from ..analysis import funnel_mark4 as M
from ..analysis.funnel_feasibility import same_module
from .common import DOCS, INTERIM, OUT, write_json

LINK = INTERIM / "crosscheck" / "timetable_link.csv"
SHEET, KEY, MARKS, TABLE = OUT / "offered_sheet.md", OUT / "offered_key.csv", DOCS / "joint_offered_marks.csv", OUT / "offered.csv"
RANK = {"exact": 0, "code": 1, "close": 2, "unsure": 3, "not scheduled": 4}


def linked() -> pd.DataFrame:
    cat = pd.read_csv(M.CAT_TABLE)
    tl = pd.read_csv(LINK)
    tl["same"] = tl["title"].map(same_module)
    best = tl.assign(r=tl["how"].map(RANK)).sort_values("r").groupby("same").agg(how=("how", "first"), structural=("structural", "max"),
                                                                                tt_module=("tt_module", "first"), semesters=("semesters", "first"))
    c = cat.merge(best, left_on="same", right_index=True, how="left")
    c["how"] = c["how"].fillna("not scheduled")
    c["structural"] = c["structural"].fillna(False).astype(bool)
    return c


def sheet() -> None:
    c = linked()
    todo = c[c["how"].isin(["unsure", "not scheduled"]) & ~c["structural"]].drop_duplicates("number").sort_values("number")
    tt = pd.read_csv(M.TT_TABLE)
    lines = ["# Is this EMI module offered?", "",
             "Each entry is a module from EMI's module handbooks that the automatic link did not find in the timetables of summer",
             "2026 and winter 2026/27 (or found only a weak match). Decide for each: is the same course in the timetable subject",
             "list at the end (perhaps under another name, abbreviation or as part of a combined course)? Answer `offered` with",
             "the T number, or `not offered`. A general course type that runs every semester (for example a language course or",
             "a seminar of the programme) is `offered` if a timetable subject of that type exists. Do not guess: if no subject",
             "is clearly the same course, answer `not offered`.", "",
             "Write `docs/joint_offered_marks.csv` with the columns number, decision, timetable, reason.", ""]
    for r in todo.itertuples():
        lines += [f"## {r.number} {r.title} ({r.level}, {r.ects:g} ECTS)" + (f" - weak automatic match: {r.tt_module}" if r.how == "unsure" else ""), "",
                  str(r.text)[:500], ""]
    lines += ["# Timetable subjects (summer 2026 and winter 2026/27)", ""] + [f"- {r.number} {r.subject}" for r in tt.itertuples()]
    SHEET.write_text("\n".join(lines) + "\n", encoding="utf-8")
    todo[["number", "level", "title", "how"]].to_csv(KEY, index=False)
    print(json.dumps({"catalogue entries": int(c["number"].nunique()), "by link": c.drop_duplicates("number")["how"].value_counts().to_dict(),
                      "structural": int(c.drop_duplicates("number")["structural"].sum()), "for the reader": len(todo)}, indent=1))


def table() -> pd.DataFrame:
    c = linked().drop_duplicates("number")
    m = pd.read_csv(MARKS, keep_default_na=False).set_index("number") if MARKS.exists() else pd.DataFrame(columns=["decision", "timetable"])
    def decide(r):
        if r.structural:
            return True, "structural module (course type offered)"
        if r.how in ("exact", "code", "close"):
            return True, f"timetable link ({r.how})"
        if r.number in m.index:
            d = str(m.at[r.number, "decision"]).strip().lower()
            return d == "offered", f"reader: {d}" + (f" ({m.at[r.number, 'timetable']})" if d == "offered" else "")
        return False, "not in the timetables (no reader decision)"
    res = [decide(r) for r in c.itertuples()]
    out = c[["number", "level", "title", "how"]].assign(offered=[x[0] for x in res], basis=[x[1] for x in res])
    out.to_csv(TABLE, index=False)
    write_json(OUT / "offered.json", {"entries": len(out), "offered": int(out["offered"].sum()), "not offered": int((~out["offered"]).sum()),
                                     "basis": out["basis"].str.split(" \\(").str[0].value_counts().to_dict()})
    print(out["basis"].str.split(" \\(").str[0].value_counts().to_string())
    return out


def offered_set() -> set[str]:
    t = pd.read_csv(TABLE)
    return set(t.loc[t["offered"], "number"])


if __name__ == "__main__":
    {"sheet": sheet, "table": table}[sys.argv[1]]()
