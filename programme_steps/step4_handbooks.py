"""Step 4: the course tables of the four programmes that were never compared (programme_steps/RULES.md, section 12)

    python -m programme_steps.step4_handbooks        # from the repository root

Reads the downloaded handbooks in data/raw/programme_steps_refs and writes one table per programme to
data/interim/programme_steps_refs (columns module, ects, kind, semester, content, page). The texts belong to the
universities: they stay in data/ and are never committed. Only the sums go to results/step4_new_handbooks.csv, and the list
of all downloads (address, time, size, no text) to docs/programme_steps_refs_manifest.json.
"""

from __future__ import annotations

import html
import json
import re

import pandas as pd
from pypdf import PdfReader

from .step1 import HERE, RES

RAW, OUT, LONGEST = HERE.parent / "data" / "raw" / "programme_steps_refs", HERE.parent / "data" / "interim" / "programme_steps_refs", 1500
LEFT_OUT = ("thesis", "internship", "practical semester")
BOOKS = {
    "online_medien_ba": {"programme": "Online-Medien BA", "university": "Hochschule der Medien Stuttgart", "title": "Online-Medien-Management", "catalogue number": 73026390, "credits": 210, "electives to take": 50,
                         "version": "module pages of the university, regulations of winter semester 2026/27 (section 47)", "link": "https://www.hdm-stuttgart.de/studiengang?sgang_ID=550055"},
    "medienmanagement_ba": {"programme": "Medienmanagement BA", "university": "Technische Hochschule Würzburg-Schweinfurt", "title": "Medienmanagement", "catalogue number": 73209224, "credits": 210, "electives to take": 30,
                            "version": "July 2026, from winter semester 2026/27", "link": "https://business.thws.de/fileadmin/5._Studierende/Studieng%C3%A4nge/SPO_Studienplan_Ausbildung/BMM/WS2026_27_Modulhandbuch_BMM_SPO2026_inkldual_final.pdf"},
    "elektrische_energiesysteme_ba": {"programme": "Elektrische Energiesysteme BA", "university": "Technische Hochschule Aschaffenburg", "title": "Erneuerbare Energien und Energiemanagement", "catalogue number": 78846328, "credits": 210,
                                      "electives to take": 45, "version": "26 August 2026, winter semester 2026/27 (SPO16), with the handbook of the specialisations of the same date",
                                      "link": "https://www.th-ab.de/fileadmin/th-ab-redaktion/dokumente/Dekanat-IW/Modulhandbuch/modulhandbuch-studiengang-e3-po16.pdf"},
    "elektromobilitaet_ba": {"programme": "Elektromobilität BA", "university": "Technische Hochschule Ingolstadt", "title": "Elektrotechnik und Elektromobilität", "catalogue number": 73209169, "credits": 210, "electives to take": 10,
                             "version": "14 October 2026 (SPO winter semester 2026/27)", "link": "https://thi.de/fileadmin/daten/fakultaetE/Studiengangseiten/EMB/MHB_EMB-B_SPO2022_092024.pdf"},
}


def pages(doc: str) -> dict[int, str]:
    return {i: p.extract_text() or "" for i, p in enumerate(PdfReader(str(RAW / f"{doc}.pdf")).pages, 1)}


def tidy(t: str) -> str:
    """One line of text; words that the PDF divides at the end of a line are joined."""
    t = re.sub(r"(?<=[a-zäöüß])-\s*\n\s*(?=[a-zäöüß])", "", t)
    return re.sub(r"\s+", " ", t).strip(" .;")


def between(t: str, start: str, end: str) -> str:
    m = re.search(rf"{start}(.*?)(?:{end}|\Z)", t, re.S)
    return tidy(m.group(1)) if m else ""


def row(module: str, ects, kind: str, semester, contents: str, goals: str, page) -> dict:
    return {"module": tidy(module), "ects": float(str(ects).replace(",", ".")), "kind": kind, "semester": semester, "content": f"{contents} {goals}".strip()[:LONGEST], "page": page}


def medienmanagement() -> list[dict]:
    p = pages("mm_thws_handbook")
    head = re.compile(r"Technische Hochschule Würzburg-Schweinfurt THWS Business School\s*\n\s*Seite \d+ von \d+\s*\n\s*Stand: Juli 2026\s*\n")
    starts = [n for n in p if "Modul-Nr. bzw. Code" in p[n]]
    out = []
    for n, end in zip(starts, starts[1:] + [max(p) + 1]):
        t = "\n".join(head.sub("", p[i]) for i in range(n, end))
        number = re.search(r"Modul-Nr\. bzw\. Code\s*(?:Modul )?([\d.]+a?)", t).group(1)
        if number == "33a":                                         # only for the dual variant, in place of module 33
            continue
        name = between(t, r"Modulbezeichnung", r"Ggf\. Lehrveranstaltungen|Lehrveranstaltungen des")
        main = number.split(".")[0]
        kind = {"25": "practical semester", "32": "thesis"}.get(main, "elective" if main in ("26", "29", "31", "33") else "compulsory")
        out.append(row(f"{number} {name}", re.search(r"ECTS-Credits\s+([\d,]+)", t).group(1), kind, re.search(r"Studiensemester\s+(\d)", t).group(1), between(t, r"Inhalte des Moduls", r"Lernergebnisse des Moduls"),
                       between(t, r"Lernergebnisse des Moduls", r"\nStudiensemester"), n))
    return out


def energy() -> list[dict]:
    out = []
    for doc, wanted in (("e3_th_ab_handbook_po16", r"Modul: (\d+[ab]?) E3 "), ("e3_th_ab_focus_handbook", r"Modul: ((?:CES|UES)_\d), ")):
        p = pages(doc)
        starts = [n for n in p if re.search(wanted, p[n]) and "Kreditpunkte" in "\n".join(p.get(i, "") for i in (n, n + 1)) and "......" not in p[n]]
        for n, end in zip(starts, starts[1:] + [starts[-1] + 1]):
            t = "\n".join(p[i] for i in range(n, min(end, n + 2)))
            number, name = re.search(wanted + r"([^\n]+)", t).groups()
            ects = re.search(r"Kreditpunkte\s*([\d,]+)", t).group(1)
            ects = {"18": "5", "24": "5"}.get(number, ects)          # two halves of 2.5 credits; "1 (5 gesamtes Modul)"
            kind = {"25": "practical semester", "32": "thesis"}.get(number, "elective" if number in ("18", "19a", "19b", "26", "30", "31") or "_" in number else "compulsory")
            s = re.search(r"(\d)\. ?(?:und \d\. )?Sem", t)
            out.append(row(f"{number} {name}", ects, kind, s.group(1) if s else "", between(t, r"\nInhalte", r"Studien-\s*/\s*Prüfungs"), between(t, r"Lernergeb-?\s*nisse", r"\nInhalte"), n))
    return out


def electromobility() -> list[dict]:
    p = pages("emb_thi_handbook")
    head = re.compile(r"Elektrotechnik und Elektromobilität \(SPO WS 26/27\)\s*\n\s*\(Modulhandbuch zur SPO WS 26/27, WS 26/27\)\s*\n\s*\d+\s*\n")
    starts = [n for n in p if "Modulkürzel" in p[n]]
    out = []
    for n, end in zip(starts, starts[1:] + [max(p) + 1]):
        t = "\n".join(head.sub("", p[i]) for i in range(n, end))
        name = [x for x in t[: t.index("Modulkürzel")].split("\n") if x.strip()][-1]
        kind = "practical semester" if re.search("Praxisphase|Praxisseminar", name) else "thesis" if "Bachelorarbeit" in name else "compulsory"
        out.append(row(name, re.search(r"([\d,]+) ECTS", t).group(1), kind, re.search(r"(?:Pflichtfach|Pflichtmodul)\s*(\d)", t).group(1) if re.search(r"(?:Pflichtfach|Pflichtmodul)\s*(\d)", t) else "",
                       between(t, r"\nInhalt\s*\n", r"\nLiteratur"), between(t, r"Angestrebte Lernergebnisse", r"\nInhalt\s*\n"), n))
    slot = between(p[14], r"2\.3 Fachwissenschaftliche Wahlpflichtmodule", r"2\.4 ")
    return out + [row(f"Fachwissenschaftliches Wahlpflichtmodul {i}", 5, "elective", 6, slot, "", 14) for i in (1, 2)]


# credits of the regulations for winter semester 2026/27 (section 47, tables 2 to 5); the number is the one of the module page
HDM = {"compulsory": "337106 337071 337074 337072 337093 338055 337107 337075 337076 337108 338056 338002 337079 337080 337111 337109 338003 337110 337095 337097 337099 337096 338004",
       "elective": "337103 337105 335066 335068 335075 335115 337089 337091 337112 337113 337115 337116 337117 335122 335150 339025 339031 339033",
       "project": "338005 338010 338015 338020 338110 338128 338028 338031 338034 338037 338040 338116 338119 338122 338125 338043",
       "practical semester": "337036", "thesis": "337088"}
HDM_CREDITS = {"Fach": 6, "Inte": 12, "Tran": 18, "337036": 30, "337088": 3, "335150": 10}       # all other modules have 5 credits


def page_text(name: str) -> str:
    s = (RAW / f"{name}.html").read_text(encoding="utf-8", errors="replace")
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S | re.I)
    return re.sub(r"\s*\n\s*", "\n", html.unescape(re.sub(r"<[^>]+>", " ", s)))


def online_media() -> list[dict]:
    """One page per module and one per course. The numbered copies of a project ("Management 1" to "5") are one row: their pages have the same text."""
    out = []
    for kind, numbers in HDM.items():
        for n in numbers.split():
            t = page_text(f"omm_hdm_b{n}")
            name = re.sub(r"\s*\((?:Pflicht|Wahlpflicht)modul.*|\s*\(Zulassung.*", "", re.search(rf"Modul:\s*{n}\s+([^\n]+)", t).group(1)).strip()
            goals = between(t, r"Lernergebnisse:", r"Weitere Angaben einblenden")
            courses = [] if kind == "project" else dict.fromkeys(re.findall(r"vorlid=(\d+)", (RAW / f"omm_hdm_b{n}.html").read_text(encoding="utf-8", errors="replace")))
            texts = []
            for c in courses:
                x = page_text(f"omm_hdm_l{c}")
                body = between(x, r"\nBeschreibung:", r"Literatur:|Adresse\s*\n\s*Hochschule der Medien|Internet:|Weitere Literatur")
                if body:
                    texts.append(f"{tidy(re.search(r'Veranstaltungsbeschreibung\s*\n\s*([^\n]+)', x).group(1))[8:].strip()}: {body}")
            share = max(LONGEST // max(len(texts), 1), 250)          # every course of the module keeps a part of the text
            s = re.search(r"in Semester\s*\n\s*(\d)", page_text(f"omm_hdm_l{next(iter(courses))}")) if courses else None
            credits = HDM_CREDITS.get(name[:4] if kind == "project" else n, 5)
            out.append(row(f"{n} {re.sub(r' \d$', '', name) if kind == 'project' else name}", credits, "elective" if kind == "project" else kind, s.group(1) if s else "", " | ".join(x[:share] for x in texts), goals, f"module page {n}"))
    return out + [row("337041 Bachelorarbeit", 12, "thesis", 7, "", "", "regulations")]


def manifest() -> None:
    """Every request, in time order."""
    log = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((RAW / "log").glob("*.json"))]
    log = [{**r, **({"file": f"data/raw/programme_steps_refs/{r['file'].split('/')[-1]}"} if "file" in r else {})} for r in sorted(log, key=lambda r: (r["asked_utc"], r["id"]))]
    (HERE.parent / "docs" / "programme_steps_refs_manifest.json").write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest()
    sums = []
    for key, read in {"online_medien_ba": online_media, "medienmanagement_ba": medienmanagement, "elektrische_energiesysteme_ba": energy, "elektromobilitaet_ba": electromobility}.items():
        m, b = pd.DataFrame(read()), BOOKS[key]
        m.to_csv(OUT / f"{key}.csv", index=False, encoding="utf-8", lineterminator="\n")
        e = m.groupby("kind")["ects"].sum()
        outside = float(sum(e.get(k, 0) for k in LEFT_OUT))
        described = float(m.loc[m["kind"].isin(("compulsory",) + LEFT_OUT) & m["content"].str.len().ge(100), "ects"].sum()) + min(b["electives to take"], float(m.loc[m["kind"].eq("elective") & m["content"].str.len().ge(100), "ects"].sum()))
        sums.append({"key": key, "programme": b["programme"], "university": b["university"], "title": b["title"], "catalogue number": b["catalogue number"], "version": b["version"], "credits of the programme": b["credits"],
                     "compulsory": e["compulsory"], "electives to take": b["electives to take"], "electives listed": e["elective"], "thesis, internship, practical semester": outside,
                     "adds up": e["compulsory"] + b["electives to take"] + outside == b["credits"], "part described": round(described / b["credits"], 3), "courses compared": int((~m["kind"].isin(LEFT_OUT)).sum()), "link": b["link"]})
    sums = pd.DataFrame(sums)
    sums.to_csv(RES / "step4_new_handbooks.csv", index=False, encoding="utf-8", lineterminator="\n")
    print(sums.drop(columns=["link", "version", "key"]).T.to_string())


if __name__ == "__main__":
    main()
