"""Step 4, last part: the numbers from both readings (programme_steps/RULES.md, section 12)

    python -m programme_steps.step4_result        # from the repository root, after step4 sheets and the readers' answers

Every course gets one of four results from each reading. The numbers of a programme are calculated with reading 1, with
reading 2 and with mixes of both. Writes results/step4_*.csv and step4_result.json.
"""

from __future__ import annotations

import json
import re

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
MIXES, SEED, EPS = 500, 2027, 1e-9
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


def mix(c: pd.DataFrame, first: pd.DataFrame, second: pd.DataFrame, spec: dict, worst: bool) -> pd.DataFrame:
    """Where the readings differ, every course takes the facts of the less favourable (worst) or of the more favourable reading."""
    a, b = result(c, first, spec), result(c, second, spec)
    return first.where(a >= b if worst else a <= b, second)


def numbers(c: pd.DataFrame, facts: pd.DataFrame, spec: dict = MAIN) -> pd.DataFrame:
    """For every handbook: share taught today, credits for a new professor, credits for a missing laboratory, credits for existing lecturers."""
    out = {}
    for h, g in c.join(facts).groupby("handbook"):
        r = reference_figures(g.reset_index(drop=True), spec, CREDITS, CATALOGUE)
        out[h] = {"programme": g["programme"].iloc[0], "taught": r["overlap"], "professor": r["X ECTS"] - r["lab ECTS"], "lab": r["lab ECTS"], "existing": r["N ECTS"]}
    return pd.DataFrame(out).T.infer_objects()


def words(worst: pd.DataFrame, best: pd.DataFrame, rule: dict = RULE) -> pd.DataFrame:
    """yes, no or open for every programme, and which rule decides. All handbooks of a programme must keep the rules."""
    out = {}
    for p in worst["programme"].unique():
        w, b = worst[worst["programme"].eq(p)], best[best["programme"].eq(p)]
        always = {"less than 40 % taught": (b["taught"] < rule["low"] - EPS).any(), "more than 80 % taught": (w["taught"] > rule["high"] + EPS).any(),
                  "more than one new professor": (b["professor"] > rule["professor"] + EPS).any(), "laboratory missing": (b["lab"] > rule["lab"] + EPS).any()}
        sometimes = {"less than 40 % taught": (w["taught"] < rule["low"] - EPS).any(), "more than 80 % taught": (b["taught"] > rule["high"] + EPS).any(),
                     "more than one new professor": (w["professor"] > rule["professor"] + EPS).any(), "laboratory missing": (w["lab"] > rule["lab"] + EPS).any()}
        out[p] = {"answer": "no" if any(always.values()) else "open" if any(sometimes.values()) else "yes",
                  "broken with every mix": "; ".join(k for k, v in always.items() if v), "broken with some mixes": "; ".join(k for k, v in sometimes.items() if v and not always[k])}
    return pd.DataFrame(out).T


def every_mix(c: pd.DataFrame, first: pd.DataFrame, second: pd.DataFrame) -> pd.DataFrame:
    """Lowest and highest value of every number over the two mixes, 500 random mixes and every change of one single course.
    An elective that becomes teachable can push a taught elective out, so the two mixes alone are not always the limits."""
    a, b, rng, out = result(c, first), result(c, second), np.random.default_rng(SEED), {}
    for h, g in c.groupby("handbook"):
        x, y = a[g.index].to_numpy(), b[g.index].to_numpy()
        differ = np.flatnonzero(x != y)
        tries = [np.maximum(x, y), np.minimum(x, y)] + [np.where(rng.random(len(g)) < 0.5, x, y) for _ in range(MIXES if len(differ) else 0)]
        for start in tries[:2]:
            for i in differ:
                t = start.copy()
                t[i] = x[i] + y[i] - t[i]
                tries.append(t)
        v = np.array([simple(g["ects"].to_numpy(), g["kind"].to_numpy(), t, 165.0 if g["level"].iloc[0] == "bachelor" else 60.0) for t in tries])
        out[h] = {"programme": g["programme"].iloc[0], **{f"{n} {w}": f(v[:, j]) for j, n in enumerate(("taught", "professor", "lab")) for w, f in (("lowest", np.min), ("highest", np.max))}}
    return pd.DataFrame(out).T.infer_objects()


def simple(ects: np.ndarray, kind: np.ndarray, res: np.ndarray, size: float) -> tuple[float, float, float]:
    """The three numbers of a handbook from the four results alone."""
    must = kind == "compulsory"
    credits = np.array([ects[must & (res == k)].sum() for k in range(4)])
    open_ = max(size - credits.sum(), 0.0)                                  # elective credits to take
    for pool in ((0, 1), (2, 3)):                                           # first the electives that EMI can teach, in proportion to their credits
        have = np.array([ects[~must & (res == k)].sum() for k in pool])
        take = min(open_, have.sum())
        if take > 0:
            credits[list(pool)] += have * take / have.sum()
            open_ -= take
    share = credits / credits.sum()
    return share[0], share[2] * size, share[3] * size


# ------------------------------------------------------------------------------------------------- the tables

def to_decide(c: pd.DataFrame, t: pd.DataFrame, w: pd.DataFrame) -> pd.DataFrame:
    """The courses where the readings differ and that can change the answer of an open programme."""
    rows = []
    for p in w.index[w["answer"].eq("open")]:
        risk = w.at[p, "broken with some mixes"]
        for i, r in t[t["programme"].eq(p) & ~t["agree"]].iterrows():
            pair = {r["reading 1"], r["reading 2"]}
            why = [name for name, k in (("taught", KINDS[0]), ("professor", KINDS[2]), ("laboratory", KINDS[3])) if name in risk and k in pair]
            if why:
                rows.append({"course no.": i, **r, "decides": " and ".join(why)})
    return pd.DataFrame(rows)


def what_if(c: pd.DataFrame, first: pd.DataFrame, second: pd.DataFrame) -> pd.DataFrame:
    cases = [("the rule", {}, {})]
    cases += [(f"taught today: {int(a * 100)} to {int(b * 100)} %", {"low": a, "high": b}, {}) for a, b in ((.3, .8), (.5, .8), (.4, .7), (.4, .9))]
    cases += [("new professors: none", {"professor": 0.0}, {}), ("new professors: half a professor", {"professor": 22.5}, {}), ("new professors: two", {"professor": 90.0}, {}), ("a missing laboratory is allowed", {"lab": np.inf}, {}),
              ("an existing lecturer only if EMI has a course with this topic", {}, {"marking": "strict"}), ("all electives in the same proportion", {}, {"electives": "proportional"}), ("EMI's courses must have as many credits", {}, {"size": "size"})]
    out, base = [], None
    for name, rule, spec in cases:
        s = {**MAIN, **spec}
        w = words(numbers(c, mix(c, first, second, s, True), s), numbers(c, mix(c, first, second, s, False), s), {**RULE, **rule})["answer"]
        base = w if base is None else base
        out.append({"assumption": name, **{k: int((w == k).sum()) for k in ("yes", "open", "no")}, "changes": "; ".join(f"{p}: {base[p]} -> {w[p]}" for p in w.index if w[p] != base[p])})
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


def main() -> None:
    c, first, second, wrong = readings()
    a, b = result(c, first), result(c, second)
    title = {**dict(zip(CATALOGUE["number"], CATALOGUE["title"].str.replace(r"^\s*\[[^\]]*\]\s*", "", regex=True))), **dict(zip(timetable_subjects()["number"], timetable_subjects()["subject"]))}
    emi = lambda f: [" + ".join(f"{title[x]} ({x})" for x in re.findall(r"[ET]\d+", cv if cov != "no" else tp)) for cov, cv, tp in zip(f["covered"], f["covering"], f["topic"])]
    t = c.assign(**{"reading 1": [KINDS[i] for i in a], "EMI course, reading 1": emi(first), "reading 2": [KINDS[i] for i in b], "EMI course, reading 2": emi(second), "agree": a.eq(b), "reason, reading 1": first["reason"], "reason, reading 2": second["reason"]})
    one, two, worst, best, wide = numbers(c, first), numbers(c, second), numbers(c, mix(c, first, second, MAIN, True)), numbers(c, mix(c, first, second, MAIN, False)), every_mix(c, first, second)
    w = words(worst, best)
    lo, hi = wide[["programme"]].assign(taught=wide["taught lowest"], professor=wide["professor highest"], lab=wide["lab highest"]), wide[["programme"]].assign(taught=wide["taught highest"], professor=wide["professor lowest"], lab=wide["lab lowest"])
    w_all = words(lo, hi)
    span = lambda x, k, f=1.0: " to ".join(dict.fromkeys(f"{f * v + 0:.1f}" for v in (x[k].min(), x[k].max())))
    rows = []
    for p in programmes().itertuples():
        g = {k: v[v["programme"].eq(p.name)] for k, v in (("1", one), ("2", two), ("worst", worst), ("best", best))}
        x = t[t["programme"].eq(p.name)]
        rows.append({"programme": p.name, "level": p.level, "students new to OTH": p._asdict().get("students_new_to_OTH", getattr(p, "_10", None)), "answer": w.at[p.name, "answer"], "broken with every mix": w.at[p.name, "broken with every mix"],
                     "broken with some mixes": w.at[p.name, "broken with some mixes"], "handbooks": "; ".join(dict.fromkeys(x["university"])), "courses": len(x), "readings agree %": round(100 * x["agree"].mean(), 1),
                     **{f"taught today %, reading {k}": span(g[k], "taught", 100) for k in "12"}, "taught today %, lowest": round(100 * g["worst"]["taught"].min(), 1), "taught today %, highest": round(100 * g["best"]["taught"].max(), 1),
                     **{f"new professor credits, reading {k}": round(g[k]["professor"].max() + 0, 1) for k in "12"}, "new professor credits, lowest": round(g["best"]["professor"].max() + 0, 1), "new professor credits, highest": round(g["worst"]["professor"].max() + 0, 1),
                     **{f"laboratory credits, reading {k}": round(g[k]["lab"].max() + 0, 1) for k in "12"}, "laboratory credits, lowest": round(g["best"]["lab"].max() + 0, 1), "laboratory credits, highest": round(g["worst"]["lab"].max() + 0, 1)})
    table = pd.DataFrame(rows)
    table["students new to OTH"] = table["programme"].map(programmes().set_index("name")["students new to OTH"])
    d = to_decide(c, t, w)
    sheets = "\n".join(f.read_text(encoding="utf-8") for f in READING.glob("sheet_*.md"))
    names = [x for x in blind_terms() if re.search(rf"(?<![\wäöüß]){re.escape(x)}(?![\wäöüß])", sheets, re.I)]
    books = pd.read_csv(RES / "step4_new_handbooks.csv")
    checks = {"A earlier numbers again, largest difference": round(check_earlier(c, one), 4), "B errors in the answers": len(wrong), "C new handbooks add up and are described": bool(books["adds up"].all() and books["part described"].ge(0.8).all()),
              "D readings agree %": round(100 * t["agree"].mean(), 1), "E names of universities in the sheets": len(names), "F simple code, largest difference": None}
    v = np.array([simple(c.loc[c["handbook"].eq(h), "ects"].to_numpy(), c.loc[c["handbook"].eq(h), "kind"].to_numpy(), r[c["handbook"].eq(h)].to_numpy(), 165.0 if c.loc[c["handbook"].eq(h), "level"].iloc[0] == "bachelor" else 60.0) for r in (a, b) for h in one.index])
    f = pd.concat([one, two])[["taught", "professor", "lab"]].to_numpy(float)
    checks["F simple code, largest difference"] = round(float(np.abs(v - f).max()), 6)
    agree = pd.crosstab(a.map(dict(enumerate(KINDS))), b.map(dict(enumerate(KINDS)))).reindex(index=KINDS, columns=KINDS, fill_value=0)
    out = {"programmes": len(table), "handbooks": int(c["handbook"].nunique()), "courses": len(c), **{k: table.loc[table["answer"].eq(k), "programme"].tolist() for k in ("yes", "open", "no")},
           "checks": checks, "answer changes with other mixes": [p for p in w.index if w.at[p, "answer"] != w_all.at[p, "answer"]], "reading 1 (rows) against reading 2 (columns)": {k: agree.loc[k].tolist() for k in KINDS},
           "courses where the readings differ": int((~t["agree"]).sum()), "courses to decide": len(d), "errors": wrong[:20]}
    table.to_csv(RES / "step4_programmes.csv", index=False, encoding="utf-8", lineterminator="\n")
    t.rename_axis("course no.").reset_index().to_csv(RES / "step4_courses.csv", index=False, encoding="utf-8", lineterminator="\n")
    d.assign(**{"your answer": "", "name": ""}).to_csv(RES / "step4_to_decide.csv", index=False, encoding="utf-8", lineterminator="\n")
    what_if(c, first, second).to_csv(RES / "step4_what_if.csv", index=False, encoding="utf-8", lineterminator="\n")
    (RES / "step4_result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "errors"}, indent=1, ensure_ascii=False))
    print(table.drop(columns=["level", "handbooks"]).to_string())


if __name__ == "__main__":
    main()
