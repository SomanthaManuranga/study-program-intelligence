"""The check by a person between step 4 and step 5 (programme_steps/RULES.md, section 13)

    python -m programme_steps.step4_check draw     # the 39 courses, results/step4_check_courses.csv, and their texts in data/interim/programme_steps_reading/check
    python -m programme_steps.step4_check page     # the page for the person, data/interim/programme_steps_reading/check/check.html
    python -m programme_steps.step4_check save <file> <name>     # the answers of the person, results/step4_person_check.csv

Run from the repository root. The page has texts of other universities, so it stays in data/ and is never committed.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd
import pypdfium2
import yaml

from study_program_intelligence.analysis import funnel_mark4 as M4
from study_program_intelligence.analysis.funnel_feasibility import LABS, PERSON

from .step1 import HERE, RES
from .step4 import READING, earlier_courses, emi_list, new_courses, timetable_subjects

CHECK, BEFORE = READING / "check", RES / "step4_before_check"
SEED, EACH, LETTERS = 2027, 5, 300
LAB = {"Digital Engineering BA": "Werkstoffkunde", "Elektromobilität BA": "Grundlagen der Elektrochemie", "Medizinische Informatik BA": "Medizinisches Praktikum (Hands-On Medicine)", "Games Engineering BA": "GEB1121 Character Animation"}
RAW = [M4.CAT_TABLE.parents[1] / "raw" / f for f in ("joint_refs", "funnel2_refs")] + [HERE.parent / "data" / "raw" / "programme_steps_refs"]
THD = "e513_elektromobilitaet_und_autonomes_fahren_ba_try2_handbook"
# where the course is in the handbook (file, page). With two phrases: the saved text was cut, the whole text is between them
PLACE = {"A1": ("e199_game_design_ba_try1_spo", 33, "Die Studierenden konzipieren", None), "A2": ("e199_game_design_ba_try1_spo", 34, "Die Studierenden konzipieren", None),
         "A11": (THD, 20, "The course deals with", "Teaching Methods"), "A12": (THD, 113, "Primary objective", "Teaching Methods"), "A13": (THD, 17), "A14": (THD, 66, "Students deal with methods", "Teaching Methods"),
         "A15": (THD, 80), "A16": (THD, 55, "Students learn the necessary", "Teaching Methods"), "A17": ("technische_informatik_ba_try1_handbook_wpf", 168, "Seit Mitte der 2010er", "Literaturliste"),
         "A18": ("technische_informatik_ba_try1_handbook", 7, "Einleitung", "Literaturliste"), "A19": ("technische_informatik_ba_try1_handbook_wpf", 27), "A20": ("technische_informatik_ba_try2_handbook", 31, "Nachdem das Modul", "Teilnahmevoraussetzungen"),
         "A21": ("technische_informatik_ba_try2_handbook", 41), "A22": ("e235_es_ba_try1_handbook", 23, "Rechnerarchitekturen", "BESONDERHEITEN"), "A23": ("e235_es_ba_try1_handbook", 67), "A24": ("e235_es_ba_try1_handbook", 68),
         "A25": ("hb_albsig_inf_ma", 30), "B1": ("e757_games_engineering_ba_try1_handbook", 40), "B2": ("s290_medizinische_informatik_ba_regensburg", 58), "B3": ("s189_digital_engineering_ba_ostfalia", 21), "B4": ("emb_thi_handbook", 42),
         "C1": ("s170_film_ba_try3_handbook", 79), "C2": ("technische_informatik_ba_try2_handbook", 43), "C3": (THD, 97, "After completing this module", "Teaching Methods"), "C4": ("e507_visual_computing_ma_try1_handbook", 11),
         "C6": ("e235_es_ba_try1_handbook", 18), "C8": ("223_bachelor_b_handbook", 94, "Die Studierenden verfügen", "Lehr- und Lernmethoden"), "C9": ("mm_thws_handbook", 42, "Das Modul vermittelt", "Studiensemester"), "C10": ("279_bachelor_try2_mhb", 23)}
TEACH, EXIST, NEW = "taught today", "an existing lecturer could teach it", "needs a new professor"


def texts() -> pd.Series:
    return pd.concat([x[["row", "text"]] for x in (earlier_courses(), new_courses())]).set_index("row")["text"].fillna("").astype(str)


def draw() -> None:
    t = pd.read_csv(RES / "step4_courses.csv")
    answer = pd.read_csv(BEFORE / "step4_programmes.csv").set_index("programme")["answer"]
    one = pd.read_csv(BEFORE / "step4_to_decide.csv").assign(part=1)
    two = t[[LAB.get(p) == m for p, m in zip(t["programme"], t["module"])]].assign(part=2)
    size = t["course no."].map(texts().str.len())
    pool = t[t["agree"] & t["kind"].eq("compulsory") & t["programme"].map(answer).isin(["yes", "open"]) & t["reading 1"].isin([TEACH, EXIST]) & size.ge(LETTERS)]
    pool = pool.sample(frac=1, random_state=SEED).drop_duplicates("handbook")                       # one course of every handbook
    three = pd.concat([pool[pool["reading 1"].eq(k)].head(EACH) for k in (TEACH, EXIST)]).sample(frac=1, random_state=SEED).assign(part=3)
    assert (len(one), len(two), len(three)) == (25, 4, 2 * EACH)
    d = pd.concat([one, two, three], ignore_index=True)
    d["question"] = ["laboratory" if p == 2 else "lecturer" if NEW in (a, b) else "content" for p, a, b in zip(d["part"], d["reading 1"], d["reading 2"])]
    d["check no."] = [f"{'ABC'[p - 1]}{n}" for p, n in zip(d["part"], d.groupby("part").cumcount() + 1)]
    d[["check no.", "part", "question", "course no.", "university", "module", "ects", "kind"]].to_csv(RES / "step4_check_courses.csv", index=False, encoding="utf-8", lineterminator="\n")
    CHECK.mkdir(exist_ok=True)
    full, e, s = texts(), emi_list(6000).drop_duplicates("number").set_index("number"), timetable_subjects().set_index("number")
    clean = lambda x: re.sub(r"\s+", " ", str(x)).strip()
    emi = {n: {"title": clean(e.at[n, "title"]), "text": clean(e.at[n, "shown"])} for n in e.index} | {n: {"title": clean(s.at[n, "subject"]), "text": ""} for n in s.index}
    (CHECK / "texts.json").write_text(json.dumps({"courses": {i: clean(full[i]) for i in d["course no."]}, "emi": emi}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(d[["check no.", "question", "programme", "university", "module", "ects", "reading 1", "EMI course, reading 1", "EMI course, reading 2"]].to_string())


def topics() -> dict:
    """check/topics.txt: "# no. | English title", lines "about:", "remark:", "needs:", then one line for a topic: topic | EMI course: what it teaches | ... | weight."""
    out, now = {}, None
    for line in (CHECK / "topics.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("# "):
            i, title = line[2:].split(" | ", 1)
            now = out[i] = {"en": title, "about": "", "remark": "", "needs": "", "topics": []}
        elif m := re.match(r"(about|remark|needs): (.*)", line):
            now[m[1]] = m[2]
        elif line:
            t, *rest = [x.strip() for x in line.split("|")]
            weight = float(rest.pop()) if rest and re.fullmatch(r"[\d.]+", rest[-1]) else 1.0
            now["topics"].append({"t": t, "w": weight, "emi": [x.split(": ", 1) for x in rest if x]})
    return out


def whole_text(i: str, saved: str) -> tuple[str, str, bool]:
    """The text of a course, the link to its page in the handbook, and whether the text is cut."""
    if i not in PLACE:
        return saved, "", 1495 <= len(saved) <= 1500
    name, page, *cut = PLACE[i]
    f = next(d / f"{name}.pdf" for d in RAW if (d / f"{name}.pdf").exists())
    if not cut:
        return saved, f"{f.resolve().as_uri()}#page={page}", False
    pdf = pypdfium2.PdfDocument(f)
    t = re.sub(r"\s+", " ", " ".join(pdf[p].get_textpage().get_text_range() for p in range(page - 1, min(page + (6 if cut[1] else 0), len(pdf)))).replace("\ufffe", "").replace("\u00ad", ""))
    a = t.index(cut[0])
    t = t[a: t.index(cut[1], a) if cut[1] else None]
    t = re.sub(r"Applicability in this and other Programs.*?Learning Content|Verwendbarkeit in diesem.*?Inhalt(?= 1 )", " | ", t)
    t = PERSON.sub("", re.sub(r"Modulhandbuch .{0,80}?Prüfungsordnung\. \d+|Fakultät Angewandte Informatik Bachelor Cyber Security \S+ \S+", " ", t))
    return re.sub(r"\s+", " ", t).strip(), f"{f.resolve().as_uri()}#page={page}", False


def page() -> None:
    d, x, t = pd.read_csv(RES / "step4_check_courses.csv"), json.loads((CHECK / "texts.json").read_text(encoding="utf-8")), topics()
    level = pd.read_csv(RES / "step4_courses.csv").set_index("course no.")["level"]
    allowed = {lv: set(emi_list().query("level == @lv")["number"]) for lv in ("bachelor", "master")}
    only_title = set(timetable_subjects().query("not text and not master")["number"])
    assert list(t) == d["check no."].tolist()
    courses, used = [], set()
    for r in d.to_dict("records"):
        c = t[r["check no."]]
        codes = {e[0] for k in c["topics"] for e in k["emi"]}
        assert codes <= allowed[level[r["course no."]]] | only_title, (r["check no."], codes)
        used |= codes
        text, pdf, cut = whole_text(r["check no."], x["courses"][r["course no."]])
        print(r["check no."], len(x["courses"][r["course no."]]), "->", len(text), "cut" if cut else "")
        courses.append({"id": r["check no."], "row": r["course no."], "part": r["part"], "q": r["question"], "title": r["module"], "university": r["university"], "ects": f"{r['ects']:g}", **c, "text": text, "cut": cut, "pdf": pdf, "page": PLACE.get(r["check no."], ("", 0))[1]})
    emi = {n: {"title": re.sub(r"^\s*\[[^\]]*\]\s*", "", x["emi"][n]["title"]), "text": PERSON.sub("", x["emi"][n]["text"])} for n in sorted(used)}
    data = json.dumps({"courses": courses, "emi": emi, "labs": [k["name"] for k in yaml.safe_load(LABS.read_text(encoding="utf-8"))["labs"]]}, ensure_ascii=False).replace("</", "<\\/")
    html = (HERE / "step4_check.html").read_text(encoding="utf-8")
    (CHECK / "check.html").write_text(html.replace("/*DATA*/", data), encoding="utf-8", newline="\n")
    print("topics", sum(len(c["topics"]) for c in courses), "EMI courses", len(emi), "->", CHECK / "check.html")


def save(file: str, name: str) -> None:
    """The file of the page, with the name of the person. A note can have a broken quotation mark, so every line is cut at its first five commas."""
    asked, rows = pd.read_csv(RES / "step4_check_courses.csv").set_index("check no."), []
    for line in Path(file).read_text(encoding="utf-8-sig").splitlines()[1:]:
        i, course, answer, marks, count, rest = line.split(",", 5)
        assert asked.at[i, "course no."] == course and answer in ("yes", "no", "unsure"), i
        tag = re.match(r'"?\s*\[?\s*,?\s*confidence (\w+),\s*(?:NOT checked by a person\]\s*)?', rest)
        note = re.sub(r'[",\s]+$', "", rest[tag.end():] if tag else rest.lstrip('" '))
        rows.append({"check no.": i, **asked.loc[i, ["part", "question", "course no.", "university", "module"]], "answer": answer, "topics": marks, "count %": count, "confidence": tag[1] if tag else "", "note": note, "name": name})
    d = pd.DataFrame(rows)
    assert d["check no."].tolist() == asked.index.tolist()
    d.to_csv(RES / "step4_person_check.csv", index=False, encoding="utf-8", lineterminator="\n")
    (CHECK / "answers_as_received.csv").write_bytes(Path(file).read_bytes())
    print(d[["check no.", "answer", "count %", "confidence", "note", "name"]].to_string(max_colwidth=90))


if __name__ == "__main__":
    {"draw": draw, "page": page, "save": save}[sys.argv[1]](*sys.argv[2:])
