"""Step 4, last part: the numbers from both readings (programme_steps/RULES.md, section 12)

    python -m programme_steps.step4_result before     # with the two AI readings only, results/step4_before_check/
    python -m programme_steps.step4_result            # with the answers of the person (section 13), results/step4_*.csv and step4_result.json

Run from the repository root, after step4 sheets and the readers' answers. Every course gets one of four results from each
reading. The numbers of a programme are calculated with reading 1, with reading 2 and with every mix of both. An answer of
a person replaces both readings of a course.
"""

from __future__ import annotations

import json
import re
import sys
from itertools import product

import numpy as np
import pandas as pd

from study_program_intelligence.analysis import funnel_mark4 as M4
from study_program_intelligence.analysis.funnel_final import reference_figures
from study_program_intelligence.joint import mark as earlier

from .step1 import HERE, RES
from .step4 import READING, blind_terms, earlier_courses, emi_list, new_courses, programmes, timetable_subjects
from .step4_handbooks import BOOKS

KINDS = ["taught today", "an existing lecturer could teach it", "needs a new professor", "needs a laboratory EMI lacks"]      # from the best to the worst for EMI
RULE = {"low": 0.40, "high": 0.80, "professor": 45.0, "lab": 0.0}
MAIN = {"marking": "lenient", "size": "content", "electives": "teachable first", "assignments": 0.0}
FACTS = ["covered", "covering", "topic", "parent_field", "lab", "general", "unsure", "reason"]
OLD = HERE.parent / "programme_decision" / "results" / "ranking.csv"
EPS = 1e-9
CREDITS, CATALOGUE = M4.cat_ects(), pd.read_csv(M4.CAT_TABLE)


# ------------------------------------------------------------------------------------------------- both readings

def new_answers() -> tuple[pd.DataFrame, list[str]]:
    """The answers of the new readers and everything that is wrong with them (check B)."""
    key = pd.read_csv(READING / "key.csv").set_index("number")
    m = pd.concat([pd.read_csv(f, keep_default_na=False, dtype=str).assign(file=f.stem) for f in sorted((READING / "marks").glob("*.csv"))], ignore_index=True)
    m = m.apply(lambda c: c.str.strip())
    m["covering"] = m["covering"].str.replace(r"\s*[+;,]\s*", "+", regex=True)
    m["topic"] = m["topic"].str.split(r"[+;, ]").str[0]
    e, s = emi_list(), timetable_subjects()
    allowed = {lv: set(e.loc[e["level"].eq(lv), "number"]) | set(s.loc[~s["text"] & ~(s["master"] & (lv == "bachelor")), "number"]) for lv in ("bachelor", "master")}
    wrong = [f"{n} missing" for n in key.index.difference(m["number"])] + [f"{n} twice" for n in m.loc[m["number"].duplicated(), "number"]]
    for r in m.itertuples():
        if r.number not in key.index or key.at[r.number, "reader"] != r.file:
            wrong.append(f"{r.number} not on the sheets of {r.file}")
            continue
        level, cover = key.at[r.number, "level"], [x for x in r.covering.split("+") if x]
        if r.covered not in ("E1", "E2", "no") or (r.covered == "no") != (not cover) or len(cover) > 2 or not set(cover) <= allowed[level]:
            wrong.append(f"{r.number} covered {r.covered} by {r.covering}")
        if r.topic != "none" and r.topic not in allowed[level] | set(s["number"]):
            wrong.append(f"{r.number} topic {r.topic}")
        wrong += [f"{r.number} {c} {getattr(r, c)}" for c in ("parent_field", "lab", "general", "unsure") if getattr(r, c) not in ("yes", "no")]
    return key.join(m.drop_duplicates("number").set_index("number")[FACTS]), wrong


def earlier_reasons() -> pd.Series:
    """The reason that belongs to the earlier answer: the check against the timetable first, then the third, then the first reader."""
    out = {}
    for read, k in ((M4.read_marks, "1"), (M4.read_marks, "3"), (earlier.read_marks, "1"), (earlier.read_marks, "3"), (earlier.read_marks, "o")):
        out.update(read(k)["reason"].to_dict())
    return pd.Series(out)


def readings() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, list[str]]:
    """The courses, and for every course the facts of reading 1 and of reading 2."""
    old, new, (m, wrong) = earlier_courses(), new_courses(), new_answers()
    c = pd.concat([old, new], ignore_index=True).set_index("row")[["programme", "handbook", "university", "level", "module", "ects", "kind"]]
    reason = earlier_reasons()
    old = old.set_index("row").assign(unsure="", reason=lambda x: reason.reindex(x.index).fillna("timetable course without a text"))
    first = pd.concat([old[FACTS], m[m["reading"].eq(1)].set_index("row")[FACTS]]).reindex(c.index)
    second = m[m["reading"].eq(2)].set_index("row")[FACTS].reindex(c.index)
    return c, first, second, wrong


# ------------------------------------------------------------------------------------------------- the calculation

def result(c: pd.DataFrame, facts: pd.DataFrame, spec: dict = MAIN) -> pd.Series:
    """0 taught today, 1 an existing lecturer could teach it, 2 needs a new professor, 3 needs a laboratory EMI lacks."""
    r = M4.readings(c.join(facts), spec["marking"], spec["size"], CREDITS)
    return pd.Series(np.select([r["lab"] & ~r["general"], r["new"], r["N"]], [3, 2, 1], 0), index=c.index)


def person(c: pd.DataFrame) -> pd.Series:
    """The answers of the person as results of the courses (section 13). "Not sure" is left out, it changes nothing."""
    d = pd.read_csv(RES / "step4_person_check.csv").set_index("course no.")
    means = {("content", "yes"): 0, ("content", "no"): 1, ("lecturer", "yes"): 1, ("lecturer", "no"): 2, ("laboratory", "no"): 3}
    assert d["name"].notna().all() and d.index.is_unique and set(d.index) <= set(c.index)
    d = d[d["answer"].ne("unsure")]
    return pd.Series([means[q, a] for q, a in zip(d["question"], d["answer"])], index=d.index)


def with_person(c: pd.DataFrame, first: pd.DataFrame, second: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    """Both readings, with the answer of the person in place of both: the facts of the reading that says the same as the person."""
    a, b, p = result(c, first), result(c, second), person(c)
    first, second = first.copy(), second.copy()
    for i, k in p.items():
        assert k in (a[i], b[i]), f"{i}: the person gives an answer that no reading has"
        first.loc[i] = second.loc[i] = (first if a[i] == k else second).loc[i].to_numpy()
    assert all((result(c, f)[p.index] == p).all() for f in (first, second))
    return first, second, p


def numbers(c: pd.DataFrame, facts: pd.DataFrame, spec: dict = MAIN) -> pd.DataFrame:
    """For every handbook: share taught today, credits for a new professor, credits for a missing laboratory, credits for existing lecturers."""
    out = {}
    for h, g in c.join(facts).groupby("handbook"):
        r = reference_figures(g.reset_index(drop=True), spec, CREDITS, CATALOGUE)
        out[h] = {"programme": g["programme"].iloc[0], "taught": r["overlap"], "professor": r["X ECTS"] - r["lab ECTS"], "lab": r["lab ECTS"], "existing": r["N ECTS"]}
    return pd.DataFrame(out).T.infer_objects()


def size_of(g: pd.DataFrame) -> float:
    return 165.0 if g["level"].iloc[0] == "bachelor" else 60.0


def every_mix(c: pd.DataFrame, first: pd.DataFrame, second: pd.DataFrame, spec: dict = MAIN) -> dict:
    """For every handbook: the courses where the readings differ, all mixes of them (0 = reading 1, 1 = reading 2) and the three numbers of each mix."""
    a, b, out = result(c, first, spec), result(c, second, spec), {}
    for h, g in c.groupby("handbook"):
        x, y = a[g.index].to_numpy(), b[g.index].to_numpy()
        differ = np.flatnonzero(x != y)
        picks = np.array(list(product((0, 1), repeat=len(differ))), dtype=int).reshape(2 ** len(differ), len(differ))
        res = np.tile(x, (len(picks), 1))
        res[:, differ] = np.where(picks == 1, y[differ], x[differ])
        out[h] = {"programme": g["programme"].iloc[0], "courses": g.index[differ], "picks": picks,
                  "numbers": np.array([simple(g["ects"].to_numpy(), g["kind"].to_numpy(), r, size_of(g), spec["electives"] == "proportional") for r in res])}
    return out


def broken(v: np.ndarray, rule: dict = RULE) -> dict[str, np.ndarray]:
    """For every mix: which rule does it break?"""
    return {"less than 40 % taught": v[:, 0] < rule["low"] - EPS, "more than 80 % taught": v[:, 0] > rule["high"] + EPS,
            "more than one new professor": v[:, 1] > rule["professor"] + EPS, "laboratory missing": v[:, 2] > rule["lab"] + EPS}


def words(mixes: dict, rule: dict = RULE) -> pd.DataFrame:
    """yes, no or open for every programme, and which rule decides. All handbooks of a programme must keep the rules."""
    out = {}
    for p in dict.fromkeys(m["programme"] for m in mixes.values()):
        b = [broken(m["numbers"], rule) for m in mixes.values() if m["programme"] == p]
        always = [k for k in b[0] if any(x[k].all() for x in b)]
        sometimes = [k for k in b[0] if any(x[k].any() for x in b) and k not in always]
        never_good = any(np.logical_or.reduce(list(x.values())).all() for x in b)
        out[p] = {"answer": "no" if never_good else "open" if sometimes else "yes", "broken with every mix": "; ".join(always), "broken with some mixes": "; ".join(sometimes)}
    return pd.DataFrame(out).T


def simple(ects: np.ndarray, kind: np.ndarray, res: np.ndarray, size: float, same: bool = False) -> tuple[float, float, float]:
    """The three numbers of a handbook from the four results alone. same: all electives in the same proportion."""
    must = kind == "compulsory"
    credits = np.array([ects[must & (res == k)].sum() for k in range(4)])
    open_ = max(size - credits.sum(), 0.0)                                  # elective credits to take
    for pool in ([(0, 1, 2, 3)] if same else [(0, 1), (2, 3)]):                                           # first the electives that EMI can teach, in proportion to their credits
        have = np.array([ects[~must & (res == k)].sum() for k in pool])
        take = min(open_, have.sum())
        if take > 0:
            credits[list(pool)] += have * take / have.sum()
            open_ -= take
    share = credits / credits.sum()
    return share[0], share[2] * size, share[3] * size


# ------------------------------------------------------------------------------------------------- the tables

def to_decide(mixes: dict, t: pd.DataFrame, w: pd.DataFrame) -> pd.DataFrame:
    """The courses that can change the answer of an open programme: there is a mix of the others where this course alone decides between kept and broken."""
    rows = []
    for m in mixes.values():
        if w.at[m["programme"], "answer"] == "open":
            bad = np.logical_or.reduce(list(broken(m["numbers"]).values()))
            code = m["picks"] @ (1 << np.arange(m["picks"].shape[1])) if len(m["courses"]) else np.zeros(1, int)
            state = dict(zip(code, bad))
            rows += [{"course no.": i, **t.loc[i]} for j, i in enumerate(m["courses"]) if any(s != state[k ^ (1 << j)] for k, s in state.items())]
    d = pd.DataFrame(rows)
    return d.assign(o=d["programme"].map({p: i for i, p in enumerate(programmes()["name"])})).sort_values(["o", "handbook", "ects"], ascending=[True, True, False]).drop(columns="o")


def side_by_side(d: pd.DataFrame, first: pd.DataFrame, second: pd.DataFrame) -> str:
    """For the persons who decide: both texts next to each other. Has text of other universities, so it stays outside the repository."""
    e, s = emi_list(4000).drop_duplicates("number").set_index("number"), timetable_subjects().set_index("number")
    cols = ["row", "text"]
    text = pd.concat([earlier_courses()[cols], new_courses()[cols]]).set_index("row")["text"]
    cell = lambda x: re.sub(r"\s+", " ", str(x)).replace("|", "/").strip()
    emi = lambda f: "<br><br>".join(f"**{n} {cell(e.at[n, 'title'])}**: {cell(e.at[n, 'shown'])}" if n in e.index else f"**{n} {cell(s.at[n, 'subject'])}** (timetable, no text)"
                                    for n in re.findall(r"[ET]\d+", f["covering"] if f["covered"] != "no" else f["topic"])) or "no EMI course named"
    out = ["# Courses to decide (step 4)", "", "One question for every course: **does EMI teach at least two thirds of this content today, with one course or with two together?**",
           "Write your answer and your name into `programme_steps/results/step4_to_decide.csv`.", ""]
    for p, g in d.groupby("programme", sort=False):
        out += [f"## {p}", ""]
        for r in g.to_dict("records"):
            i = r["course no."]
            out += [f"### {cell(r['module'])} ({r['ects']:g} credits, {r['kind']})", "", f"Where: module handbook of {r['university']}", "", "| The course | EMI's course, reading 1 | EMI's course, reading 2 |", "|---|---|---|",
                    f"| {cell(text[i])} | {emi(first.loc[i])} | {emi(second.loc[i])} |", f"| **Answer and reason** | **{r['reading 1']}**: {cell(r['reason, reading 1'])} | **{r['reading 2']}**: {cell(r['reason, reading 2'])} |", ""]
    return "\n".join(out)


def what_if(c: pd.DataFrame, first: pd.DataFrame, second: pd.DataFrame) -> pd.DataFrame:
    cases = [("the rule", {}, {})]
    cases += [(f"taught today: {int(a * 100)} to {int(b * 100)} %", {"low": a, "high": b}, {}) for a, b in ((.3, .8), (.5, .8), (.4, .7), (.4, .9))]
    cases += [("new professors: none", {"professor": 0.0}, {}), ("new professors: half a professor", {"professor": 22.5}, {}), ("new professors: two", {"professor": 90.0}, {}), ("a missing laboratory is allowed", {"lab": np.inf}, {}),
              ("an existing lecturer only if EMI has a course with this topic", {}, {"marking": "strict"}), ("all electives in the same proportion", {}, {"electives": "proportional"}), ("EMI's courses must have as many credits", {}, {"size": "size"})]
    out, done, order = [], {}, programmes()["name"]
    for name, rule, spec in cases:
        k = str(spec)
        done.setdefault(k, every_mix(c, first, second, {**MAIN, **spec}))
        w = words(done[k], {**RULE, **rule})["answer"]
        base = w if not out else base
        out.append({"assumption": name, **{k: int((w == k).sum()) for k in ("yes", "open", "no")}, "changes": "; ".join(f"{p}: {base[p]} -> {w[p]}" for p in order if w[p] != base[p])})
    return pd.DataFrame(out)


def check_earlier(c: pd.DataFrame, one: pd.DataFrame) -> float:
    """Check A: the largest difference to the earlier numbers of the 16 programmes."""
    old = pd.read_csv(OLD)
    old = old[old["taught min %"].notna()]
    p = programmes()
    diff = []
    for name, kind, level in zip(p["name"], p["kind"], p["level"]):
        g = one[one["programme"].eq(name)]
        o = old[old["candidate"].eq(kind) & old["level"].eq(level)]
        if len(o) and not set(g.index) & set(BOOKS):
            o = o.iloc[0]
            diff += [abs(100 * g["taught"].min() - o["taught min %"]), abs(100 * g["taught"].max() - o["taught max %"]), abs(g["professor"].max() - o["new staff credits"]), abs(g["lab"].max() - o["lab credits"])]
    assert len(diff) == 4 * 16
    return float(max(diff))


def main(before: bool = False) -> None:
    c, first, second, wrong = readings()
    a, b = result(c, first), result(c, second)
    largest = check_earlier(c, numbers(c, first))
    where = RES / "step4_before_check" if before else RES
    title = {**dict(zip(CATALOGUE["number"], CATALOGUE["title"].str.replace(r"^\s*\[[^\]]*\]\s*", "", regex=True))), **dict(zip(timetable_subjects()["number"], timetable_subjects()["subject"]))}
    emi = lambda f: [" + ".join(f"{title[x]} ({x})" for x in re.findall(r"[ET]\d+", cv if cov != "no" else tp)) for cov, cv, tp in zip(f["covered"], f["covering"], f["topic"])]
    t = c.assign(**{"reading 1": [KINDS[i] for i in a], "EMI course, reading 1": emi(first), "reading 2": [KINDS[i] for i in b], "EMI course, reading 2": emi(second), "agree": a.eq(b), "reason, reading 1": first["reason"], "reason, reading 2": second["reason"]})
    asked = None
    if not before:                                                                          # from here on with the answers of the person
        first, second, asked = with_person(c, first, second)
        t.insert(t.columns.get_loc("agree") + 1, "answer of the person", asked.map(dict(enumerate(KINDS))).reindex(t.index).fillna(""))
    one, two, mixes = numbers(c, first), numbers(c, second), every_mix(c, first, second)
    w = words(mixes)
    span = lambda x, k, f=1.0: " to ".join(dict.fromkeys(f"{f * v + 0:.1f}" for v in (x[k].min(), x[k].max())))
    students, rows = programmes().set_index("name")["students new to OTH"], []
    for p in programmes().itertuples():
        g = {k: v[v["programme"].eq(p.name)] for k, v in (("1", one), ("2", two))}
        every = np.vstack([m["numbers"] for m in mixes.values() if m["programme"] == p.name])
        most = [max(f(m["numbers"][:, j]) for m in mixes.values() if m["programme"] == p.name) for j in (1, 2) for f in (np.min, np.max)]
        x = t[t["programme"].eq(p.name)]
        rows.append({"programme": p.name, "level": p.level, "students new to OTH": students[p.name], "answer": w.at[p.name, "answer"], "broken with every mix": w.at[p.name, "broken with every mix"],
                     "broken with some mixes": w.at[p.name, "broken with some mixes"], "handbooks": "; ".join(dict.fromkeys(x["university"])), "courses": len(x), "readings agree %": round(100 * x["agree"].mean(), 1),
                     **{f"taught today %, reading {k}": span(g[k], "taught", 100) for k in "12"}, "taught today %, lowest": round(100 * every[:, 0].min(), 1), "taught today %, highest": round(100 * every[:, 0].max(), 1),
                     **{f"new professor credits, reading {k}": round(g[k]["professor"].max() + 0, 1) for k in "12"}, "new professor credits, lowest": round(most[0] + 0, 1), "new professor credits, highest": round(most[1] + 0, 1),
                     **{f"laboratory credits, reading {k}": round(g[k]["lab"].max() + 0, 1) for k in "12"}, "laboratory credits, lowest": round(most[2] + 0, 1), "laboratory credits, highest": round(most[3] + 0, 1)})
    table = pd.DataFrame(rows)
    d = to_decide(mixes, t, w) if before else pd.DataFrame()
    sheets = "\n".join(f.read_text(encoding="utf-8") for f in READING.glob("sheet_*.md"))
    names = [x for x in blind_terms() if re.search(rf"(?<![\wäöüß]){re.escape(x)}(?![\wäöüß])", sheets, re.I)]
    books = pd.read_csv(RES / "step4_new_handbooks.csv")
    checks = {"A earlier numbers again, largest difference": round(largest, 4), "B errors in the answers": len(wrong), "C new handbooks add up and are described": bool(books["adds up"].all() and books["part described"].ge(0.8).all()),
              "D readings agree %": round(100 * t["agree"].mean(), 1), "E names of universities in the sheets": len(names), "F simple code, largest difference": None}
    v = np.array([simple(c.loc[c["handbook"].eq(h), "ects"].to_numpy(), c.loc[c["handbook"].eq(h), "kind"].to_numpy(), r[c["handbook"].eq(h)].to_numpy(), 165.0 if c.loc[c["handbook"].eq(h), "level"].iloc[0] == "bachelor" else 60.0) for r in (result(c, first), result(c, second)) for h in one.index])
    f = pd.concat([one, two])[["taught", "professor", "lab"]].to_numpy(float)
    checks["F simple code, largest difference"] = round(float(np.abs(v - f).max()), 6)
    agree = pd.crosstab(a.map(dict(enumerate(KINDS))), b.map(dict(enumerate(KINDS)))).reindex(index=KINDS, columns=KINDS, fill_value=0)
    out = {"programmes": len(table), "handbooks": int(c["handbook"].nunique()), "courses": len(c), **{k: table.loc[table["answer"].eq(k), "programme"].tolist() for k in ("yes", "open", "no")},
           "checks": checks, "mixes tried": sum(len(m["picks"]) for m in mixes.values()), "better for EMI in reading 2": int((b < a).sum()), "better for EMI in reading 1": int((a < b).sum()), "reading 1 (rows) against reading 2 (columns)": {k: agree.loc[k].tolist() for k in KINDS},
           "courses where the readings differ": int((~t["agree"]).sum()), **({"courses to decide": len(d)} if before else {"courses checked by a person": len(asked), "the person says the same as": {k: int((asked == x[asked.index]).sum()) for k, x in (("reading 1", a), ("reading 2", b), ("both", a.where(a == b)))}}), "errors": wrong[:20]}
    where.mkdir(exist_ok=True)
    table.to_csv(where / "step4_programmes.csv", index=False, encoding="utf-8", lineterminator="\n")
    what_if(c, first, second).to_csv(where / "step4_what_if.csv", index=False, encoding="utf-8", lineterminator="\n")
    (where / "step4_result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "errors"}, indent=1, ensure_ascii=False))
    print(table.drop(columns=["level", "handbooks"]).to_string())
    if before:
        d.assign(**{"your answer": "", "name": ""}).to_csv(where / "step4_to_decide.csv", index=False, encoding="utf-8", lineterminator="\n")
        (READING / "to_decide.md").write_text(side_by_side(d, first, second), encoding="utf-8", newline="\n")
        return
    t.rename_axis("course no.").reset_index().to_csv(RES / "step4_courses.csv", index=False, encoding="utf-8", lineterminator="\n")
    m = new_answers()[0]
    m.rename_axis("number").reset_index()[["number", "reading", "reader", "row", *FACTS]].to_csv(RES / "step4_answers.csv", index=False, encoding="utf-8", lineterminator="\n")


if __name__ == "__main__":
    main(sys.argv[1:] == ["before"])
