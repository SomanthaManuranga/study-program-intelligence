"""Step 5: read the forecast from the official PDFs (programme_steps/RULES.md, section 14).

    python -m programme_steps.step5_forecast        # writes step5_jobs.csv

Every number is read twice, with two different PDF programs (pypdfium2 and pypdf). Both must give the same number.
"""

from __future__ import annotations

import re

import pandas as pd
import pypdfium2
from pypdf import PdfReader

from study_program_intelligence.joint.common import RAW_REFS

from .step5 import GROUPS, JOBS, LINKS

TOTAL = "Gesamtwirtschaft"
REPORT = {23: "06", 25: "08", 26: "09", 27: "10", 41: "17", 43: "19", 92: "35", 94: "37"}
WAVES = {"w9": "forecast 2026", "w8": "forecast 2024"}


def letters(t: str) -> str:
    return re.sub(r"[^a-zäöüß0-9]", "", t.lower())


def texts(name: str) -> dict[str, list[str]]:
    path = str(RAW_REFS / f"{name}.pdf")
    doc = pypdfium2.PdfDocument(path)
    return {"pypdfium2": [doc[i].get_textpage().get_text_range() for i in range(len(doc))], "pypdf": [p.extract_text() or "" for p in PdfReader(path).pages]}


def table(pages: list[str]) -> tuple[list[int], dict[str, list[int]], int]:
    """The big table of a report: the years, and for each name the workers (thousand) in these years."""
    n, t = next((i, p) for i, p in enumerate(pages, 1) if "Adjustierte Suchdauern" in re.sub(r"\s+", " ", p) and "Gesamtwirt" in p and "Erwerbspersonen" in re.sub(r"[\s￾-]", "", p))
    t = t[t.index("Tabelle"):]
    years = [int(y) for y in re.findall(r"\b20[2-4]\d\b", t)]
    start = next(i for i in range(len(years)) if years[i:i + 3] * 4 == years[i:i + 12])
    out, label = {}, ""
    body = t[[m.end() for m in re.finditer(r"\b20[2-4]\d\b", t)][start + 11]:]
    for line in body.splitlines():
        m = re.search(r"((?:\s*[\d.,]+){12})\s*$", line)
        label += " " + (line[:m.start()] if m else line)
        if m:
            out[letters(label)] = [int(v.replace(".", "")) for v in m.group(1).split()[:3]]
            label = ""
    return years[start:start + 3], out, n


def main() -> None:
    link, name = pd.read_csv(LINKS), pd.read_csv(GROUPS, dtype=str).set_index("kldb")["name"]
    rows = []
    for g in [0, *sorted(link["job group"].unique())]:
        row = {"job group": g, "name": name[str(g)] if g else "all jobs in Germany"}
        for wave, label in WAVES.items():
            source = f"jobs_qube_bhg{REPORT[g // 10 if g else 43]}_{wave}"
            read = {}
            for program, pages in texts(source).items():
                years, values, page = table(pages)
                want = letters(name[str(g)]) if g else letters(TOTAL)
                hit = [v for k, v in values.items() if k.removeprefix("berufsgruppe") == want or (len(k) > 25 and want.startswith(k))]      # one name is cut in the older table
                read[program] = (years, hit[0] if len(hit) == 1 else None, page)
            a, b = read.values()
            row |= {f"{label}: {y}": v for y, v in zip(a[0], a[1] or ["?"] * 3)} | {f"{label}: source": f"{source}, page {a[2]}", f"{label}: read twice": "same" if a == b and a[1] else f"CHECK {a} {b}"}
        rows.append(row)
    d = pd.DataFrame(rows)
    d.to_csv(JOBS, index=False, encoding="utf-8", lineterminator="\n")
    print(d.drop(columns=[c for c in d if "source" in c]).to_string(index=False, max_colwidth=90))


if __name__ == "__main__":
    main()
