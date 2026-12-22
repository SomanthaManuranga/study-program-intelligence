"""Module check of the joint set under one marking standard (docs/criteria_joint.md, "Module check").

    python -m study_program_intelligence.joint.mark rows <round> <ref> [<ref> ...]   # blind rows and blocks for these references
    python -m study_program_intelligence.joint.mark calibration                       # 40 earlier rows in the new packet format
    python -m study_program_intelligence.joint.mark check <reader>                    # every marked row has valid facts
    python -m study_program_intelligence.joint.mark second                            # rows for the blind second reader
    python -m study_program_intelligence.joint.mark third                             # rows on which the first two differ
    python -m study_program_intelligence.joint.mark status                            # per reference: rows, marked, first overlap

Marking rules: docs/funnel_marking_rules.md, version 4 (facts, not verdicts). The EMI catalogue and the timetable
subjects are those of the earlier marking (data/interim/funnel4_emi_catalogue.csv, funnel4_timetable_subjects.csv), so
E and T numbers mean the same in both. Packet format: up to 8 EMI modules per row with descriptions cut to 700
characters; a short catalogue (300 characters per module) with the full one to search. Sheets, keys and module text
stay under data/interim/joint; the marks are committed in docs/joint_marks_<reader>_<block>.csv.
"""

from __future__ import annotations

import json
import re
import sys

import numpy as np
import pandas as pd
import yaml

from ..analysis import funnel_mark4 as M
from ..analysis.funnel_feasibility import (LABS, NEAREST, SUBJECTS, emi_allowed, emi_text, nearest, redact, same_module, title_matches, title_words)
from ..analysis.funnel_modules import EMI_MODULES, vectors
from ..analysis.module_gaps import embed
from .common import DOCS, LONG, OUT, REFS, write_json
from .refs import CC_MODULES, LEFT_OUT, registry

SHEET, KEY, BLOCKS = OUT / "rows.json", OUT / "rows_key.csv", OUT / "blocks"
CAL_KEY = OUT / "calibration_key.csv"
SEED, BLOCK, SHOWN_MAX, EMI_CUT, SHORT_CUT, MODULE_TEXT = 2026, 40, 8, 700, 300, 1500
NEAR_BAND, NEAR_CREDITS, DRAWN, CAL_ROWS, ELECTIVES_MAX = 0.10, 10.0, 10, 40, 20
THESIS = re.compile(r"bachelorarbeit|masterarbeit|^thesis$|bachelormodul|abschlusspr|kolloquium zur|seminar zur bachelorarbeit|master ?thesis|bachelor ?thesis", re.I)
PRACTICAL = re.compile(r"^praxismodul$|praktisches studiensemester|^praktikum$|praxissemester", re.I)
GENERAL_SLOT = re.compile(r"allgemeinwissenschaftlich|studium generale", re.I)
MARKS = lambda k: sorted(DOCS.glob(f"joint_marks_{k}_*.csv"))


# ------------------------------------------------------------------------------------------------- module tables

def crosscheck_table(ref: str) -> pd.DataFrame:
    """A cross-check handbook in the funnel's table form. Its tables list thesis and internship as compulsory and have
    "slot" rows: thesis and practical modules are left out as in the funnel; a general-education slot stays as a
    compulsory row (the reader marks it "general"); a subject elective slot is dropped where the handbook lists its
    electives (the slot is the credits to take from them) and stays as an elective row otherwise."""
    g = pd.read_csv(CC_MODULES)
    g = g[g["ref"] == ref].reset_index(drop=True)
    has_electives = (g["type"] == "elective").any()
    rows = []
    for r in g.itertuples():
        title = str(r.title)
        if r.type == "slot":
            if GENERAL_SLOT.search(title):
                kind = "compulsory"
            elif has_electives:
                continue
            else:
                kind = "elective"
        elif THESIS.search(title):
            kind = "thesis"
        elif PRACTICAL.search(title):
            kind = "practical semester"
        else:
            kind = r.type
        rows.append({"module": title, "ects": float(r.ects), "kind": kind, "content": r.content if isinstance(r.content, str) else ""})
    return pd.DataFrame(rows)


def table(ref: str, team: str) -> pd.DataFrame:
    t = crosscheck_table(ref) if team == "cross-check" else pd.read_csv(REFS / f"{ref}.csv")
    t = t[~t["kind"].isin(LEFT_OUT)].reset_index(drop=True)
    elec = t.index[t["kind"] == "elective"]
    if team == "joint" and len(elec) > ELECTIVES_MAX:                    # a long elective catalogue: a random draw stands for it (electives only fill the missing credits)
        keep = set(np.random.default_rng(SEED).choice(elec, ELECTIVES_MAX, replace=False))
        t = t[[i in keep or t.at[i, "kind"] != "elective" for i in t.index]].reset_index(drop=True)
    return t.assign(ects=pd.to_numeric(t["ects"]), order=np.arange(len(t)))


def blind_terms(reg: pd.DataFrame) -> list[str]:
    common = {"hochschule", "technische", "university", "universität", "angewandte", "wissenschaften", "fachhochschule", "für", "und", "des", "der", "die", "applied",
              "sciences", "technology", "technik", "wirtschaft", "kultur", "gestaltung", "of", "and", "ostbayerische", "berliner", "berlin"}
    out = set()
    for inst in reg["institution"]:
        out.add(inst)
        out |= {w for w in re.findall(r"[A-ZÄÖÜ][\wäöüß-]{3,}", inst) if w.lower() not in common}
    return sorted((t for t in out if t), key=len, reverse=True)


# ---------------------------------------------------------------------------------------------------------- rows

def catalogue_files() -> None:
    cat, tt = pd.read_csv(M.CAT_TABLE), pd.read_csv(M.TT_TABLE)
    for lv in ("bachelor", "master"):
        c = cat[cat["level"] == lv]
        full = [f"# EMI modules allowed for a {lv} programme ({len(c)}), full descriptions", ""] + [f"## {r.number} {r.title} ({r.ects:g} ECTS)\n\n{r.text}\n" for r in c.itertuples()]
        short = [f"# EMI modules allowed for a {lv} programme ({len(c)}), short list", "", "Cite a module by its number (E...), a timetable subject by its number (T...).",
                 f"The full descriptions are in catalogue_{lv}_full.md (search it for a number when the short text is not enough).", ""] + \
                [f"- **{r.number}** {r.title} ({r.ects:g} ECTS): {str(r.text)[:SHORT_CUT]}" for r in c.itertuples()] + \
                ["", "# Timetable subjects (what current lecturers teach)", ""] + [f"- {r.number} {r.subject}" for r in tt.itertuples()]
        (OUT / f"catalogue_{lv}_full.md").write_text("\n".join(full) + "\n", encoding="utf-8")
        (OUT / f"catalogue_{lv}_short.md").write_text("\n".join(short) + "\n", encoding="utf-8")


def build(ref: pd.DataFrame, terms: list[str], first_id: int, prefix: str) -> tuple[list, list]:
    """Blind rows for the given modules (columns ref, level long form, order, module, ects, kind, content)."""
    emi = pd.read_csv(EMI_MODULES, low_memory=False)
    cat, tt = pd.read_csv(M.CAT_TABLE), pd.read_csv(M.TT_TABLE)
    number_of = {(lv, s): n for lv, s, n in zip(cat["level"], cat["same"], cat["number"])}
    ects_of = dict(zip(cat["number"], cat["ects"]))
    ev = vectors(emi)
    rv = vectors(ref.rename(columns={"module": "title", "content": "text"}), handbook="ref")
    sim = rv @ ev.T
    titles = emi["title"].map(same_module).to_numpy()
    words = [title_words(t) for t in emi["title"]]
    tv, mv = embed(tt["subject"].tolist()), embed(ref["module"].astype(str).tolist())
    mean = tv.mean(axis=0)
    unit = lambda v: (v - mean) / np.maximum(np.linalg.norm(v - mean, axis=1, keepdims=True), 1e-9)
    tsim = unit(mv) @ unit(tv).T
    order = np.random.default_rng(SEED + first_id).permutation(len(ref))
    sheet, key = [], []
    for n, i in enumerate(order, first_id):
        r = ref.iloc[i]
        allowed = emi_allowed(emi, r["level"])
        near = nearest(sim[i], titles, allowed, NEAREST)
        near = (near + title_matches(r["module"], sim[i], titles, words, allowed, near))[:SHOWN_MAX]
        near = [near[k] for k in np.random.default_rng(SEED + n).permutation(len(near))]
        subj = np.random.default_rng(SEED + n).permutation(np.argsort(-tsim[i], kind="mergesort")[:SUBJECTS])
        rid = f"{prefix}{n:04d}"
        nums = [number_of[(r["level"], titles[j])] for j in near]
        sheet.append({"row": rid, "module": redact(str(r["module"]), terms), "credit points": float(r["ects"]), "level of the programme": r["level"],
                      "description": redact(str(r["content"])[:MODULE_TEXT], terms) if isinstance(r["content"], str) else "",
                      "EMI modules shown": [{"number": k, "title": emi.at[j, "title"], "ECTS": float(ects_of[k]), "description": emi_text(emi.at[j, "text"], emi.at[j, "title"])[:EMI_CUT]}
                                            for j, k in zip(near, nums)],
                      "timetable subjects shown": [f"{tt.at[j, 'number']} {tt.at[j, 'subject']}" for j in subj]})
        key.append({"row": rid, "ref": r["ref"], "level": r["level"], "order": int(r["order"]), "module": r["module"], "ects": float(r["ects"]), "kind": r["kind"], "shown": "; ".join(nums)})
    return sheet, key


def labs() -> list[str]:
    return [x["name"] for x in yaml.safe_load(LABS.read_text(encoding="utf-8"))["labs"]]


def write_blocks(folder, sheet: list, tag: str) -> list[str]:
    folder.mkdir(parents=True, exist_ok=True)
    names = []
    for b in range(0, len(sheet), BLOCK):
        name = f"{tag}{b // BLOCK + 1:02d}"
        write_json(folder / f"block_{name}.json", {"labs": labs(), "rows": sheet[b:b + BLOCK]})
        names.append(name)
    return names


def rows(round_: str, refs: list[str]) -> None:
    reg = registry().set_index("ref")
    old_key = pd.read_csv(KEY) if KEY.exists() else pd.DataFrame(columns=["row", "ref"])
    old_sheet = json.loads(SHEET.read_text(encoding="utf-8"))["rows"] if SHEET.exists() else []
    done = set(old_key["ref"])
    todo = [r for r in refs if r not in done]
    if not todo:
        raise SystemExit("all these references already have rows")
    frames = [table(r, reg.at[r, "team"]).assign(ref=r, level=LONG[reg.at[r, "level"]]) for r in todo]
    ref = pd.concat(frames, ignore_index=True)
    catalogue_files()
    sheet, key = build(ref, blind_terms(reg.reset_index()), len(old_key) + 1, "J")
    key = pd.DataFrame(key).assign(round=round_, block="")
    blocks = []
    for lv in ("bachelor", "master"):                                   # one level per block: the reader works with one catalogue
        idx = [i for i, k in enumerate(key["level"]) if k == lv]
        names = write_blocks(BLOCKS / "1", [sheet[i] for i in idx], f"{round_}_{lv[0]}") if idx else []
        key.loc[idx, "block"] = [names[n // BLOCK] for n in range(len(idx))]
        blocks += names
    pd.concat([old_key, key], ignore_index=True).to_csv(KEY, index=False)
    write_json(SHEET, {"labs": labs(), "rows": old_sheet + sheet})
    print(json.dumps({"round": round_, "references": todo, "rows": len(sheet), "rows per reference": key.groupby("ref").size().to_dict(), "blocks": blocks}, indent=1))


def calibration() -> None:
    """Q4: 40 rows of the earlier marking, drawn at random, in the new packet format (ids C....)."""
    old = [r for r in json.loads(M.ROWS4.read_text(encoding="utf-8"))["rows"] if r["level of the programme"] == "bachelor"]     # all but 14 of the earlier rows
    pick = sorted(np.random.default_rng(SEED).choice(len(old), CAL_ROWS, replace=False))
    sheet, key = [], []
    for n, i in enumerate(pick, 1):
        r = dict(old[i])
        r["EMI modules shown"] = [{**m, "description": m["description"][:EMI_CUT]} for m in r["EMI modules shown"][:SHOWN_MAX]]
        key.append({"row": f"C{n:04d}", "earlier row": r["row"]})
        r["row"] = f"C{n:04d}"
        sheet.append(r)
    catalogue_files()
    write_blocks(BLOCKS / "1", sheet, "cal_")
    pd.DataFrame(key).to_csv(CAL_KEY, index=False)
    print(len(sheet), "calibration rows")


# --------------------------------------------------------------------------------------------------------- marks

def read_marks(k: str) -> pd.DataFrame:
    """The facts of reader k, validated by the earlier marking's reader (same columns and checks)."""
    old = M.MARKS
    M.MARKS = MARKS
    try:
        return M.read_marks(k)
    finally:
        M.MARKS = old


def split(m: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    cal = m.index.str.startswith("C")
    return m[~cal], m[cal]


def check(k: str) -> None:
    m, cal = split(read_marks(k))
    key = pd.read_csv(KEY)
    extra = sorted(set(m.index) - set(key["row"]))
    print(json.dumps({"reader": k, "rows marked": len(m), "calibration rows": len(cal), "rows not in the key": extra[:5],
                      "covered": int(m["covered"].isin(["E1", "E2"]).sum()), "topic named": int((m["topic"] != "none").sum()), "parent field yes": int((m["parent_field"] == "yes").sum()),
                      "lab": int((m["lab"] == "yes").sum()), "general": int((m["general"] == "yes").sum()), "unsure": int(m["unsure"].sum())}, indent=1))


def frame_of(key: pd.DataFrame, facts: pd.DataFrame) -> pd.DataFrame:
    """Final-frame figures of every reference from the given facts (rows without facts are left out)."""
    from ..analysis.funnel_final import BASE, reference_figures
    ce, cat = M.cat_ects(), pd.read_csv(M.CAT_TABLE)
    out = []
    for ref, g in key[key["row"].isin(facts.index)].groupby("ref"):
        g = g.reset_index(drop=True).join(facts.reindex(g["row"]).reset_index(drop=True)[M.FACTS[:-1]])
        f = reference_figures(g, BASE, ce, cat)
        out.append({"ref": ref, "rows": len(g), "overlap": f["overlap"], "no suitable lecturer (credits)": f["X ECTS"], "lab credits": f["lab ECTS"],
                    "one-programme share": f["one-programme share"], "modules": f["modules no EMI lecturer is suitable for"]})
    return pd.DataFrame(out)


def near_pass(f: pd.Series) -> bool:
    """Second reader in full: the reference passes or lies near a pass on the first reader's marks."""
    return bool(0.40 - NEAR_BAND <= f["overlap"] <= 0.80 + NEAR_BAND and f["no suitable lecturer (credits)"] + f["lab credits"] <= NEAR_CREDITS)


def second() -> None:
    key = pd.read_csv(KEY)
    first, _ = split(read_marks("1"))
    done = set(split(read_marks("2"))[0].index) if MARKS("2") else set()
    if (BLOCKS / "2").exists():                                         # rows already sent to a second reader (marks may still be coming)
        done |= {r["row"] for f in (BLOCKS / "2").glob("block_*.json") for r in json.loads(f.read_text(encoding="utf-8"))["rows"]}
    fr = frame_of(key, first).set_index("ref")
    want, plan = set(), {}
    for ref, g in key[key["row"].isin(first.index)].groupby("ref"):
        full = near_pass(fr.loc[ref])
        rws = set(g["row"]) if full else set(np.random.default_rng(SEED).choice(g["row"].to_numpy(), size=min(DRAWN, len(g)), replace=False))
        rws |= set(g.loc[first.loc[g["row"], "unsure"].to_numpy(), "row"])
        plan[ref] = {"second reader": "every row" if full else f"{DRAWN} drawn rows and the unsure rows", "rows": len(rws)}
        want |= rws
    todo = sorted(want - done)
    sheet = {r["row"]: r for r in json.loads(SHEET.read_text(encoding="utf-8"))["rows"]}
    folder = BLOCKS / "2"
    n0 = len(list(folder.glob("block_*.json"))) if folder.exists() else 0
    names = []
    for lv in ("bachelor", "master"):                                   # one level per block
        part = [sheet[r] for r in todo if sheet[r]["level of the programme"] == lv]
        names += write_blocks(folder, part, f"s{n0 + 1}{lv[0]}_") if part else []
    write_json(OUT / "second_plan.json", plan)
    print(json.dumps({"plan": plan, "new rows for the second reader": len(todo), "blocks": names}, indent=1))


def differs(a: pd.Series, b: pd.Series, ects: float, ce: dict) -> bool:
    return M.differs(a, b, ects, ce)


def third() -> None:
    key = pd.read_csv(KEY).set_index("row")
    first, second_ = split(read_marks("1"))[0], split(read_marks("2"))[0]
    ce = M.cat_ects()
    rows_ = sorted(r for r in second_.index if r in first.index and differs(first.loc[r], second_.loc[r], key.at[r, "ects"], ce))
    done = set(split(read_marks("3"))[0].index) if MARKS("3") else set()
    if (BLOCKS / "3").exists():
        done |= {r["row"] for f in (BLOCKS / "3").glob("block_*.json") for r in json.loads(f.read_text(encoding="utf-8"))["rows"]}
    todo = [r for r in rows_ if r not in done]
    sheet = {r["row"]: r for r in json.loads(SHEET.read_text(encoding="utf-8"))["rows"]}
    folder = BLOCKS / "3"
    n0 = len(list(folder.glob("block_*.json"))) if folder.exists() else 0
    names = []
    for lv in ("bachelor", "master"):
        part = [sheet[r] for r in todo if sheet[r]["level of the programme"] == lv]
        names += write_blocks(folder, part, f"t{n0 + 1}{lv[0]}_") if part else []
    print(json.dumps({"marked by both": int(second_.index.isin(first.index).sum()), "differ": len(rows_), "new rows for the third reader": len(todo), "blocks": names}, indent=1))


def final_facts() -> pd.DataFrame:
    """The first reader's facts where the second agreed or did not look; the third reader's where they differ (a row
    on which they differ and no third reader has marked yet keeps the more cautious of the two: not covered before
    covered, no topic before a topic)."""
    key = pd.read_csv(KEY).set_index("row")
    first = split(read_marks("1"))[0]
    second_ = split(read_marks("2"))[0] if MARKS("2") else first.iloc[:0]
    third_ = split(read_marks("3"))[0] if MARKS("3") else first.iloc[:0]
    ce = M.cat_ects()
    out, basis = [], []
    for r in key.index:
        if r not in first.index:
            continue
        if r not in second_.index:
            out.append(first.loc[r]), basis.append("first reader alone")
        elif not differs(first.loc[r], second_.loc[r], key.at[r, "ects"], ce):
            out.append(first.loc[r]), basis.append("first two agree")
        elif r in third_.index:
            out.append(third_.loc[r]), basis.append("third reader")
        else:
            a, b = first.loc[r], second_.loc[r]
            rank = lambda f: (f["covered"] in ("E1", "E2"), f["topic"] != "none", f["parent_field"] == "yes")
            out.append(a if rank(a) <= rank(b) else b), basis.append("cautious (no third reader yet)")
    f = pd.DataFrame(out)
    f["basis"] = basis
    return key.loc[f.index].join(f[[c for c in f.columns if c not in key.columns]])


def status() -> None:
    key = pd.read_csv(KEY)
    first = split(read_marks("1"))[0] if MARKS("1") else pd.DataFrame()
    pd.set_option("display.width", 240)
    pd.set_option("display.max_colwidth", 90)
    print(key.groupby(["round", "ref"]).agg(rows=("row", "size"), marked=("row", lambda s: int(s.isin(first.index).sum()))).to_string())
    if len(first):
        print(frame_of(key, first).round(3).to_string())


# ------------------------------------------------------------------------------------- C2: re-mark (offered courses)

def offered_catalogue_files(off: set[str]) -> None:
    cat, tt = pd.read_csv(M.CAT_TABLE), pd.read_csv(M.TT_TABLE)
    for lv in ("bachelor", "master"):
        c = cat[(cat["level"] == lv) & cat["number"].isin(off)]
        full = [f"# EMI modules OFFERED for a {lv} programme ({len(c)}), full descriptions", ""] + [f"## {r.number} {r.title} ({r.ects:g} ECTS)\n\n{r.text}\n" for r in c.itertuples()]
        short = [f"# EMI modules OFFERED for a {lv} programme ({len(c)}), short list", "", "Only these modules are taught in the current timetables; cite only these (E...) or a timetable subject (T...).",
                 f"The full descriptions are in catalogue_{lv}_offered_full.md.", ""] + [f"- **{r.number}** {r.title} ({r.ects:g} ECTS): {str(r.text)[:SHORT_CUT]}" for r in c.itertuples()] + \
                ["", "# Timetable subjects (what current lecturers teach)", ""] + [f"- {r.number} {r.subject}" for r in tt.itertuples()]
        (OUT / f"catalogue_{lv}_offered_full.md").write_text("\n".join(full) + "\n", encoding="utf-8")
        (OUT / f"catalogue_{lv}_offered_short.md").write_text("\n".join(short) + "\n", encoding="utf-8")


def remark_rows(facts: pd.DataFrame, off: set[str]) -> list[str]:
    """Rows whose cover rests on an EMI module that is not offered (C2)."""
    num = lambda c: [x for x in re.split(r"[+;, ]+", str(c)) if x]
    cov = facts["covered"].isin(["E1", "E2"])
    return sorted(facts.index[cov & facts["covering"].map(lambda c: any(x not in off for x in num(c)))])


def remark() -> None:
    from .offered import offered_set
    off = offered_set()
    offered_catalogue_files(off)
    want = remark_rows(M.final_facts(), off) + remark_rows(final_facts(), off)
    sheet = {r["row"]: r for r in json.loads(M.ROWS4.read_text(encoding="utf-8"))["rows"]}
    sheet.update({r["row"]: r for r in json.loads(SHEET.read_text(encoding="utf-8"))["rows"]})
    rows_ = []
    for rid in want:
        r = dict(sheet[rid])
        r["EMI modules shown"] = [m for m in r["EMI modules shown"] if m["number"] in off]
        r["EMI modules shown"] = [{**m, "description": m["description"][:EMI_CUT]} for m in r["EMI modules shown"]]
        rows_.append(r)
    folder = BLOCKS / "o"
    names = []
    for lv in ("bachelor", "master"):
        part = [r for r in rows_ if r["level of the programme"] == lv]
        names += write_blocks(folder, part, f"o{lv[0]}_") if part else []
    print(json.dumps({"rows to re-mark": len(rows_), "blocks": names}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"rows": lambda: rows(sys.argv[2], sys.argv[3:]), "calibration": calibration, "check": lambda: check(sys.argv[2]), "second": second, "third": third, "status": status, "remark": remark}[cmd]()
