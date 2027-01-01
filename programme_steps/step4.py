"""Step 4: can EMI teach the programmes? (programme_steps/RULES.md, section 12)

    python -m programme_steps.step4 order         # in which order handbooks are tried for the four new programmes
    python -m programme_steps.step4_handbooks     # the course tables of the four new handbooks
    python -m programme_steps.step4 sheets        # the sheets for the AI readers, in data/interim/programme_steps_reading

Run from the repository root. Texts of universities stay in data/ and are never committed.
"""

from __future__ import annotations

import json
import re
import sys
import warnings

import numpy as np
import pandas as pd
import yaml

from study_program_intelligence.analysis import funnel_mark4 as M4
from study_program_intelligence.analysis.funnel_feasibility import LABS, PERSON, TIMETABLE, emi_allowed, nearest, redact, same_module, subject_name, title_matches, title_words
from study_program_intelligence.analysis.funnel_modules import EMI_MODULES, vectors
from study_program_intelligence.analysis.funnel_units import load_step2
from study_program_intelligence.analysis.module_gaps import embed
from study_program_intelligence.joint import final, frame2, offered
from study_program_intelligence.joint import mark as earlier
from study_program_intelligence.joint import simple_tables as tables

from .step1 import HERE, RES
from .step4_handbooks import BOOKS, LEFT_OUT, OUT as NEW_TABLES

warnings.simplefilter("ignore", FutureWarning)
NEW = ("Online-Medien BA", "Medienmanagement BA", "Elektrische Energiesysteme BA", "Elektromobilität BA")     # never compared before
APPLIED, TRIES = "Fachhochschule/Hochschule für angewandte Wissenschaften", 5
LINKS = {(425, "master"): "S425 Business Analytics & AI | MA", (189, "master"): "S189 Digital Engineering | MA"}     # the earlier handbooks of these two, as in programme_decision/run.py
READING = HERE.parent / "data" / "interim" / "programme_steps_reading"
SEED, READERS, SHEET, PART = 2027, 7, 40, 60_000                                                             # bachelor courses go to 7 readers; 40 courses in a sheet; letters in one part of EMI's list
COURSE_TEXT, EMI_CUT = 1500, 1000
MASTER_GROUPS = {"EDU", "IA", "MAI", "MAI BC", "MAI_BC", "MKI", "MP"}                                       # the groups of EMI's master programmes in the timetables
CONTENT = re.compile(r"Inhalte?\s+der\s+Lehrveranstaltung(?:en)?(?:\s*Course\s+Content)?|Course\s+Content", re.I)
INTRO, GOALS = re.compile(r"^.{0,120}?Learning Outcomes\s*", re.S), re.compile(r"^.{0,220}?Kompetenzen(?:\s*\([^)]*\))?\s*:\s*", re.S)
CONTENT_END = re.compile(r"Lehrmaterial|Teaching Material|Lehr-?/?\s*Lernmedien|Literatur|Internationalit|Modulprüfung|Method of Assessment|Prüfungsform", re.I)


def programmes() -> pd.DataFrame:
    """The programmes that are left after step 3, most students first."""
    k = pd.read_csv(RES / "step3_kinds.csv")
    return k[k["stays"]].sort_values("students new to OTH", ascending=False).reset_index(drop=True)


def order() -> None:
    """Full-time programmes of the kind, without titles marked as another subject in step 2; universities of applied
    sciences first, then the nearest to Amberg, one per university."""
    d, p = load_step2()[0], programmes().set_index("name")
    other = pd.read_csv(HERE / "step2_marks.csv").set_index(["kind", "level"])["titles of another subject"].fillna("")
    out = []
    for name in NEW:
        r = p.loc[name]
        a = d[d["assigned_type"].isin([int(g) for g in r["groups"].split("; ")]) & d["level"].eq(r["level"]) & d["full_time"].astype(bool) & ~d["is_oth"].astype(bool)]
        a = a[~a["clean_title"].isin(other[(int(r["kind"]), r["level"])].split("|")) & ~a["study_models"].fillna("").str.contains("berufsbegleitend")]
        a = a.assign(applied=a["institution_type"].eq(APPLIED)).sort_values(["applied", "km_amberg", "programme_id"], ascending=[False, True, True]).drop_duplicates("institution").head(TRIES)
        out += [{"programme": name, "try": i, "university": x.institution, "city": x.city, "title": x.title, "km to Amberg": round(x.km_amberg), "university of applied sciences": x.applied,
                 "catalogue number": x.programme_id} for i, x in enumerate(a.itertuples(), 1)]
    out = pd.DataFrame(out)
    out.to_csv(RES / "step4_order.csv", index=False, encoding="utf-8", lineterminator="\n")
    print(out.to_string(index=False))


# -------------------------------------------------------------------------------------------------- the courses

def earlier_courses() -> pd.DataFrame:
    """The courses of the 21 handbooks that were read before, with the earlier answers (only courses in EMI's timetables count)."""
    final.link()
    tables.CHECKED2.update(LINKS)
    name = {(int(k), lv): n for k, lv, n in zip(programmes()["kind"], programmes()["level"], programmes()["name"])}
    of_key = {key: name.get((int(c), lv)) for (c, lv), key in tables.CHECKED2.items()}
    reg = frame2.registry().set_index("ref")
    f = frame2.facts("offered").reset_index()
    f["programme"] = f["ref"].map(lambda r: of_key.get(reg.at[r, "key"]))
    f = f[f["programme"].notna()].set_index("row")
    only = pd.read_csv(tables.ONLY).set_index("row")                         # four courses that only the timetable has, no handbook text
    only = only[only.index.isin(f.index)]
    f.loc[only.index, ["covered", "covering", "topic"]] = np.column_stack([["E1"] * len(only), only["number"], only["number"]])
    joint = [r for r in f["ref"].unique() if reg.at[r, "team"] == "joint"]
    source = pd.concat([M4.tables()[0]] + [earlier.table(r, "joint").assign(ref=r) for r in joint])[["ref", "order", "content"]].rename(columns={"content": "text"})
    key = pd.concat([pd.read_csv(M4.KEY4), pd.read_csv(earlier.KEY)])[["row", "order"]]
    f = f.reset_index().merge(key, on="row").merge(source, on=["ref", "order"], how="left", validate="one_to_one")
    f["university"], f["title"] = f["ref"].map(reg["institution"]), f["ref"].map(reg["programme"])
    return f.rename(columns={"ref": "handbook"}).drop(columns="order")


def new_courses() -> pd.DataFrame:
    """The courses of the four new handbooks."""
    out = []
    for key, b in BOOKS.items():
        m = pd.read_csv(NEW_TABLES / f"{key}.csv", keep_default_na=False)
        m = m[~m["kind"].isin(LEFT_OUT)].reset_index(drop=True)
        out.append(m.assign(row=[f"{key}_{i + 1:02d}" for i in m.index], handbook=key, programme=b["programme"], university=b["university"], title=b["title"], level="bachelor", text=m["content"]))
    return pd.concat(out, ignore_index=True)[["row", "handbook", "programme", "university", "title", "level", "module", "ects", "kind", "text"]]


def timetable_subjects() -> pd.DataFrame:
    """EMI's timetable courses; "text" says whether a course of EMI's handbook belongs to it, "master" whether only master groups have it."""
    t, link, m = pd.read_csv(M4.TT_TABLE), pd.read_csv(offered.LINK), pd.read_csv(offered.MARKS, keep_default_na=False)
    plain = lambda s: re.sub(r"[^a-z0-9äöüß]+", " ", str(s).lower()).strip()
    sure = link[link["how"].isin(["exact", "code", "close"])]
    known = {plain(x) for x in sure["tt_module"].dropna()} | {plain(subject_name(x)) for x in sure["tt_module"].dropna()} | {plain(same_module(x)) for x in sure["title"]}
    by_reader = set(re.findall(r"T\d+", " ".join(m.loc[m["decision"].eq("offered"), "timetable"])))
    groups = pd.read_csv(TIMETABLE).assign(name=lambda x: x["subject"].map(subject_name)).groupby("name")["group"].agg(set)
    return t.assign(text=[plain(s) in known or n in by_reader for n, s in zip(t["number"], t["subject"])], master=[groups[s] <= MASTER_GROUPS for s in t["subject"]])


def emi_list(cut: int = EMI_CUT) -> pd.DataFrame:
    """EMI's courses in the timetables, with their contents. The earlier lists showed the learning goals first and often lost the contents."""
    c = pd.read_csv(M4.CAT_TABLE)
    c = c[c["number"].isin(offered.offered_set())].reset_index(drop=True)
    full = pd.read_csv(EMI_MODULES, low_memory=False).drop_duplicates("module_id").set_index("module_id")["text"].fillna("").astype(str)
    one_line = lambda t: re.sub(r"\s+", " ", PERSON.sub("", t)).strip(" |")

    def shown(r) -> str:
        copies = sorted((full[i] for i in r.module_ids.split("; ")), key=len, reverse=True)     # one course can be in several handbooks: the longest text first
        goals = "Goals: " + one_line(GOALS.sub("", INTRO.sub("", str(r.text))))
        for t in copies:
            m = CONTENT.search(t)
            if m:
                end = CONTENT_END.search(t, m.end() + 20)
                contents = one_line(CONTENT.sub("", t[m.end(): end.start() if end else None]))
                return contents[:cut] if len(contents) >= 300 else f"{contents} | {goals}"[:cut]
        for t in copies:
            if "Zuordnung zum Curriculum" not in t[:600] and len(t) > 100:                      # handbooks that begin with the contents
                return one_line(t)[:cut]
        return goals[:cut] if "Kind of Module" not in goals else "(only the title is known)"
    return c.assign(shown=[shown(r) for r in c.itertuples()])


# --------------------------------------------------------------------------------------------- the readers' sheets

def similar(rows: pd.DataFrame, emi: pd.DataFrame, subjects: pd.DataFrame) -> tuple[list, list]:
    """For every course the numbers of EMI courses and timetable courses with similar words. Only a help for the search."""
    full = pd.read_csv(EMI_MODULES, low_memory=False)
    titles, words = full["title"].map(same_module).to_numpy(), [title_words(t) for t in full["title"]]
    number = {(lv, s): n for lv, s, n in zip(emi["level"], emi["same"], emi["number"])}
    sim = vectors(rows[["shown title", "text", "handbook"]].rename(columns={"shown title": "title"}), handbook="handbook") @ vectors(full).T
    s, m = embed(subjects["subject"].tolist()), embed(rows["shown title"].astype(str).tolist())
    unit = lambda v: (v - s.mean(axis=0)) / np.maximum(np.linalg.norm(v - s.mean(axis=0), axis=1, keepdims=True), 1e-9)
    near_subject = unit(m) @ unit(s).T
    courses, subj = [], []
    for i, r in enumerate(rows.itertuples()):
        allowed = emi_allowed(full, r.level) & np.array([(r.level, t) in number for t in titles])
        near = nearest(sim[i], titles, allowed, 5)
        near = (near + title_matches(rows["shown title"].iat[i], sim[i], titles, words, allowed, near))[:8]
        mix = np.random.default_rng(SEED + i).permutation
        courses.append([number[(r.level, titles[j])] for j in mix(near)])
        subj.append([subjects["number"].iat[j] for j in mix(np.argsort(-near_subject[i], kind="mergesort")[:4])])
    return courses, subj


def blind_terms() -> list[str]:
    """Names of universities and cities, and of the new programmes. Not the words that are also a subject (the earlier sheets hid "Elektrotechnik")."""
    new = {"Hochschule der Medien", "HdM", "Stuttgart", "Würzburg", "Schweinfurt", "THWS", "Aschaffenburg", "TH AB", "TH-AB", "Ingolstadt", "THI", "Online-Medien-Management", "Bachelor Medienmanagement", "BMM", "Elektrotechnik und Elektromobilität"}
    subjects = {"Elektrotechnik", "Informationstechnik", "Elektro-", "Fakultät", "Fachbereich", "Standort", "Duale", "Leibniz"}
    return sorted((set(earlier.blind_terms(frame2.registry())) | new) - subjects, key=len, reverse=True)


def hide(text: str, title: str, terms: list[str]) -> str:
    """A course title or text without the names of the university, the programme and the lecturers."""
    text = re.sub(r"Name des Studiengangs:.*?Modulname:\S*", "", str(text))
    short = re.sub(r"\s*(?:[-–(/&].*|(?:Bachelor|Master)\b.*)$", "", title).strip()
    text = re.sub(rf"(Studiengang(?:s|es)?|studiengang(?:s|es)?|Bachelor|Master|programme)(\s+[\"„“]?){re.escape(short)}", r"\1\2[programme]", text)
    return redact(PERSON.sub("", text), terms).strip()


def sheets() -> None:
    READING.mkdir(parents=True, exist_ok=True)
    for f in READING.glob("*.md"):
        f.unlink()
    emi, subjects = emi_list(), timetable_subjects()
    for level in ("bachelor", "master"):                                      # EMI's list for the readers, in parts that can be read in one go
        parts, lines = [], []
        for r in emi[emi["level"].eq(level)].itertuples():
            line = f"**{r.number}** {re.sub(r'^\s*\[[^\]]*\]\s*', '', r.title)} ({r.ects:g} credits): {r.shown}\n"
            if sum(map(len, lines)) + len(line) > PART:
                parts, lines = parts + [lines], []
            lines.append(line)
        tail = ["", "# Timetable courses (T numbers)", "", "A star: there is no course text, only this title. The course counts like the courses above.",
                "No star: the course has a text. If it is in the list above, use its E number." + (" If it is not, only a master programme has it: it can be the topic, but it cannot cover a bachelor course." if level == "bachelor" else ""), ""]
        tail += [f"- {r.number}{' *' if not r.text and not (r.master and level == 'bachelor') else ''} {r.subject}" for r in subjects.itertuples()]
        tail += ["", "# EMI's laboratories", ""] + [f"- {x['name']}" for x in yaml.safe_load(LABS.read_text(encoding="utf-8"))["labs"]]
        for i, p in enumerate(parts + [lines], 1):
            last = i == len(parts) + 1
            (READING / f"emi_{level}_{i}.md").write_text("\n".join([f"# EMI's courses for a {level} programme, part {i} of {len(parts) + 1}", ""] + p + (tail if last else [])) + "\n", encoding="utf-8")
    old, new = earlier_courses(), new_courses()
    terms = blind_terms()
    every = pd.concat([old[new.columns], new], ignore_index=True)
    every["shown title"] = [hide(re.sub(r"^(?!\dD)(?:\S*\d\S*\s+)(?=\S{3})", "", m), t, terms) for m, t in zip(every["module"], every["title"])]
    every["text"] = [hide(str(x)[:COURSE_TEXT], t, terms) for x, t in zip(every["text"].fillna(""), every["title"])]
    every["near"], every["near subjects"] = similar(every, emi, subjects)
    title, subject = dict(zip(emi["number"], emi["title"].str.replace(r"^\s*\[[^\]]*\]\s*", "", regex=True))), dict(zip(subjects["number"], subjects["subject"]))
    key = []
    for reading, tag, take in ((2, "B", every[every["level"].eq("bachelor")]), (2, "M", every[every["level"].eq("master")]), (1, "N", every[every["handbook"].isin(BOOKS)])):
        take = take.sample(frac=1, random_state=SEED + reading).reset_index(drop=True)
        readers = READERS if tag == "B" else 1
        for reader, chunk in enumerate(np.array_split(np.arange(len(take)), readers), 1):
            for s in range(0, len(chunk), SHEET):
                name = f"{tag}{reader}_{s // SHEET + 1}"
                lines = [f"# Sheet {name}", ""]
                for i in chunk[s: s + SHEET]:
                    r = take.iloc[i]
                    number = f"{tag}{i + 1:03d}"
                    lines += [f"## {number} | {r['shown title']} | {r['ects']:g} credits", "", str(r["text"]) or "(no text)", "",
                              "Similar words: " + "; ".join(f"{x} {title[x]}" for x in r["near"]) + " | " + "; ".join(f"{x} {subject[x]}" for x in r["near subjects"]), ""]
                    key.append({"number": number, "reading": reading, "reader": f"{tag}{reader}", "sheet": name, **{c: r[c] for c in ("row", "handbook", "programme", "level", "module", "ects", "kind")}})
                (READING / f"sheet_{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    key = pd.DataFrame(key)
    key.to_csv(READING / "key.csv", index=False, encoding="utf-8", lineterminator="\n")
    print(key.groupby(["reading", "reader"]).agg(courses=("number", "size"), sheets=("sheet", "nunique")).to_string())


if __name__ == "__main__":
    {"order": order, "sheets": sheets}[sys.argv[1]]()
