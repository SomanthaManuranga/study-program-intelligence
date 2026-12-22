"""Future labour demand (QuBe wave 8) and employment history (BA) for the occupation groups of docs/joint_occupations.csv.

Run from the repository root:  .venv/Scripts/python.exe -I data/interim/joint/build_jobs.py
Inputs: data/raw/joint_refs/jobs_qube_bhg*_w8.pdf (text in data/interim/joint/refs_text/), jobs_ba_bo_{d,09}_YYYY06 (xlsx).
Outputs: data/interim/joint/jobs_occupations.csv, data/interim/joint/jobs.csv.
"""

from __future__ import annotations

import re
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "joint_refs"
TEXT = ROOT / "data" / "interim" / "joint" / "refs_text"
OUT = ROOT / "data" / "interim" / "joint"

# QuBe-Basisprojektion 8. Welle, BHG dossier "Tabelle 2" (in 1,000 persons, rounded by BIBB):
# Erwerbstaetige (demand) 2023, 2030, 2040; Erwerbspersonen (supply) 2023, 2030, 2040.
QUBE = {
    "431": ("jobs_qube_bhg19_w8", 345, 366, 389, 353, 376, 401),
    "432": ("jobs_qube_bhg19_w8", 269, 293, 321, 276, 295, 321),
    "433": ("jobs_qube_bhg19_w8", 237, 247, 259, 242, 256, 270),
    "434": ("jobs_qube_bhg19_w8", 367, 400, 437, 377, 401, 427),
    "411": ("jobs_qube_bhg17_w8", 12, 12, 13, 12, 14, 15),
    "414": ("jobs_qube_bhg17_w8", 49, 50, 52, 51, 51, 53),
    "252": ("jobs_qube_bhg08_w8", 636, 622, 607, 654, 637, 612),
    "261": ("jobs_qube_bhg09_w8", 137, 135, 134, 141, 141, 139),
    "262": ("jobs_qube_bhg09_w8", 486, 467, 445, 499, 476, 451),
    "263": ("jobs_qube_bhg09_w8", 603, 602, 595, 618, 608, 602),
    "245": ("jobs_qube_bhg07_w8", 137, 133, 127, 141, 137, 131),
    "945": ("jobs_qube_bhg37_w8", 69, 72, 73, 71, 72, 75),
    "271": ("jobs_qube_bhg10_w8", 342, 361, 378, 349, 364, 376),
    "273": ("jobs_qube_bhg10_w8", 649, 648, 643, 664, 656, 649),
    "232": ("jobs_qube_bhg06_w8", 204, 205, 207, 210, 211, 212),
    "234": ("jobs_qube_bhg06_w8", 76, 64, 53, 78, 67, 57),
    "921": ("jobs_qube_bhg35_w8", 544, 549, 559, 557, 566, 570),
    "922": ("jobs_qube_bhg35_w8", 46, 46, 46, 47, 49, 49),
    "923": ("jobs_qube_bhg35_w8", 37, 36, 36, 38, 38, 38),
    "924": ("jobs_qube_bhg35_w8", 161, 166, 169, 166, 168, 172),
}
QUBE_URL = {
    "jobs_qube_bhg19_w8": "https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_19_Informatik-,%20Informations-%20und%20Kommunikationstechnologieberufe.pdf",
    "jobs_qube_bhg17_w8": "https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_17_Mathematik-,%20Biologie-,%20Chemie-%20und%20Physikberufe.pdf",
    "jobs_qube_bhg08_w8": "https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_8_Maschinen-%20und%20Fahrzeugtechnikberufe.pdf",
    "jobs_qube_bhg09_w8": "https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_9_Mechatronik-,%20Energie-%20und%20Elektroberufe.pdf",
    "jobs_qube_bhg07_w8": "https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_7_Metallerzeugung%20und%20-bearbeitung,%20Metallbauberufe.pdf",
    "jobs_qube_bhg37_w8": "https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_37_Darstellende%20und%20unterhaltende%20Berufe.pdf",
    "jobs_qube_bhg10_w8": "https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_10_Technische%20Forschungs-,%20Entwicklungs-,%20Konstruktions-%20und%20Produktionssteuerungsberufe.pdf",
    "jobs_qube_bhg06_w8": "https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_6_Papier-%20und%20Druckberufe,%20technische%20Mediengestaltung.pdf",
    "jobs_qube_bhg35_w8": "https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_35_Werbung,%20Marketing,%20kaufm%c3%a4nnische%20und%20redaktionelle%20Medienberufe.pdf",
}
YEARS = [2021, 2022, 2023, 2024, 2025]          # June figures; KldB 2010 revision (Fassung 2020) applies from January 2021


def check_qube() -> None:
    """Every transcribed row of six numbers must appear, in order and adjacent, in the dossier text."""
    for k, (doc, *vals) in QUBE.items():
        text = re.sub(r"\s+", " ", (TEXT / f"{doc}.txt").read_text(encoding="utf-8"))
        assert " ".join(map(str, vals)) in text, (k, doc, vals)


def ba_values(region: str, year: int) -> dict[str, int]:
    f = RAW / f"jobs_ba_bo_{region}_{year}06.html"          # an xlsx file; the fetcher names non-PDF replies .html
    ws = openpyxl.load_workbook(open(f, "rb"), read_only=True, data_only=True)["SVB - Tabelle I"]
    rows = list(ws.iter_rows(values_only=True))
    assert any(r and isinstance(r[0], str) and f"30.06.{year}" in r[0] for r in rows[:8]), (f, "Stichtag")
    out = {}
    for r in rows:
        if r and isinstance(r[0], str) and (m := re.match(r"^(\d{3}) ", r[0])):
            out[m.group(1)] = int(r[1])
    return out


def cagr(first: float, last: float, years: int) -> float:
    return ((last / first) ** (1 / years) - 1) * 100


def main() -> None:
    check_qube()
    occ = pd.read_csv(ROOT / "docs" / "joint_occupations.csv", dtype={"kldb3": str})
    groups = occ.drop_duplicates("kldb3").set_index("kldb3")["occupation_group"]
    assert set(groups.index) <= set(QUBE), set(groups.index) - set(QUBE)
    de = {y: ba_values("d", y) for y in YEARS}
    by = {y: ba_values("09", y) for y in YEARS}
    rows = []
    for k, name in groups.items():
        doc, d23, d30, d40, s23, s30, s40 = QUBE[k]
        rows.append({
            "kldb3": k, "occupation_group": name,
            "demand_base_year": 2023, "demand_base": d23 * 1000, "demand_2030": d30 * 1000,
            "demand_2035": (d30 + d40) / 2 * 1000, "demand_2040": d40 * 1000,
            "supply_base": s23 * 1000, "supply_2030": s30 * 1000, "supply_2035": (s30 + s40) / 2 * 1000, "supply_2040": s40 * 1000,
            "level_used": "3-digit",
            "employment_first_year": YEARS[0], "employment_first": de[YEARS[0]][k],
            "employment_last_year": YEARS[-1], "employment_last": de[YEARS[-1]][k],
            "employment_bavaria_first": by[YEARS[0]][k], "employment_bavaria_last": by[YEARS[-1]][k],
            **{f"employment_{y}": de[y][k] for y in YEARS}, **{f"employment_bavaria_{y}": by[y][k] for y in YEARS},
            "source_projection": f"BIBB/IAB QuBe-Basisprojektion 8. Welle (2024), BHG-Dossier Tabelle 2 ({doc}): {QUBE_URL[doc]}; "
                                 "Erwerbstaetige and Erwerbspersonen in 1,000 (rounded); 2035 = linear midpoint of 2030 and 2040",
            "source_history": "BA Beschaeftigungsstatistik, Beschaeftigte nach Berufen (KldB 2010) (Quartalszahlen), SVB - Tabelle I, "
                              f"Stichtag 30 June {YEARS[0]}-{YEARS[-1]}, Deutschland (bo-heft-d-0) and Bayern (bo-heft-09-0): "
                              "https://statistik.arbeitsagentur.de/Statistikdaten/Detail/<YYYY06>/iiia6/beschaeftigung-sozbe-bo-heft/bo-heft-<d|09>-0-<YYYY06>-xlsx.xlsx",
        })
    g = pd.DataFrame(rows).sort_values("kldb3")
    n = YEARS[-1] - YEARS[0]
    g["chg_2030"] = (g["demand_2030"] / g["demand_base"] - 1) * 100
    g["chg_2035"] = (g["demand_2035"] / g["demand_base"] - 1) * 100
    g["chg_2040"] = (g["demand_2040"] / g["demand_base"] - 1) * 100
    g["trend_de"] = [cagr(a, b, n) for a, b in zip(g["employment_first"], g["employment_last"])]
    g["trend_by"] = [cagr(a, b, n) for a, b in zip(g["employment_bavaria_first"], g["employment_bavaria_last"])]
    g.drop(columns=["chg_2030", "chg_2035", "chg_2040", "trend_de", "trend_by"]).to_csv(OUT / "jobs_occupations.csv", index=False, encoding="utf-8")

    gi = g.set_index("kldb3")
    progs = []
    for prog, m in occ.groupby("programme", sort=False):
        w = m.set_index("kldb3")["weight"].astype(float)
        assert abs(w.sum() - 1) < 1e-9, (prog, w.sum())
        wavg = lambda col: float((gi.loc[w.index, col] * w).sum())
        small = [k for k in w.index if gi.loc[k, "demand_base"] < 50_000]
        note = ("QuBe wave 8, 3-digit groups; 2035 = midpoint of 2030 and 2040 (no 2035 value published); "
                f"groups (weight): {', '.join(f'{k} ({w[k]:g})' for k in w.index)}")
        if small:
            note += f"; small groups {', '.join(small)}: QuBe values are rounded to 1,000, so their change is uncertain by several points"
        progs.append({
            "programme": prog,
            "projected change %": round(wavg("chg_2035"), 2),
            "projected change to 2030 %": round(wavg("chg_2030"), 2),
            "projected change to 2040 %": round(wavg("chg_2040"), 2),
            "employment trend %/yr": round(wavg("trend_de"), 2),
            "employment trend Bavaria %/yr": round(wavg("trend_by"), 2),
            "level used": "3-digit",
            "note": note,
        })
    p = pd.DataFrame(progs)
    p.to_csv(OUT / "jobs.csv", index=False, encoding="utf-8")
    print(g[["kldb3", "demand_base", "demand_2030", "demand_2035", "chg_2035", "trend_de", "trend_by"]].round(2).to_string(index=False))
    print(p.drop(columns="note").to_string(index=False))


if __name__ == "__main__":
    main()
