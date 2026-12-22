"""Split reference module handbooks into modules (number, title, ECTS, compulsory/elective, content).

Public handbooks of other universities. Names of lecturers are removed from the content.
Output: data/interim/crosscheck/verification/handbook_modules.csv
"""

from __future__ import annotations

import re

import pandas as pd
import pdfplumber

from .common import RAW
from .packets import NAME, VDIR

REFS = {
    "itsec_ba_thd": ("IT-Sicherheit | BA", "TH Deggendorf, Cyber Security (B.Sc.)", RAW / "funnel2_refs" / "223_bachelor_b_handbook.pdf", "thd"),
    "itsec_ba_thws": ("IT-Sicherheit | BA", "TH Würzburg-Schweinfurt, Informationssicherheit (B.Sc.)", RAW / "handbook_test" / "itsec_ba_thws.pdf", "thws"),
    "itsec_ma_thd": ("IT-Sicherheit | MA", "TH Deggendorf, Cyber Security (M.Eng., part-time)", RAW / "handbook_test" / "itsec_ma_thd.pdf", "thd"),
    "itsec_ma_aalen": ("IT-Sicherheit | MA", "Hochschule Aalen, Cyber Security (M.Sc., part-time)", RAW / "handbook_test" / "itsec_ma_aalen.pdf", "aalen"),
    "inf_ba_othr": ("Informatik | BA", "OTH Regensburg, Informatik (B.Sc.)", RAW / "handbook_test" / "inf_ba_othr.pdf", "othr"),
    "inf_ba_thn": ("Informatik | BA", "TH Nürnberg, Informatik (B.Sc.)", RAW / "handbook_test" / "inf_ba_thn.pdf", "thn"),
    "inf_ma_othr": ("Informatik | MA", "OTH Regensburg, Informatik (M.Sc.)", RAW / "handbook_test" / "inf_ma_othr.pdf", "othr"),
    "inf_ma_thn": ("Informatik | MA", "TH Nürnberg, Informatik (M.Sc.)", RAW / "handbook_test" / "inf_ma_thn.pdf", "thn"),
    # added 29 Nov 2026 for the winners under the strict Step 3 rule (decision log)
    "mmt_ba_thd": ("Medien-, Multimediatechnik | BA", "TH Deggendorf, Medientechnik (B.Eng.)", RAW / "handbook_test" / "mmt_ba_thd.pdf", "thd_mt"),
    "mmt_ba_ilmenau": ("Medien-, Multimediatechnik | BA", "TU Ilmenau, Medientechnologie (B.Sc.)", RAW / "handbook_test" / "mmt_ba_ilmenau.pdf", "ilmenau"),
    "ti_ma_bht": ("Technische Informatik | MA", "BHT Berlin, Technische Informatik - Embedded Systems (M.Eng.)", RAW / "handbook_test" / "ti_ma_bht.pdf", "bht"),
    "ti_ma_koeln": ("Technische Informatik | MA", "TH Köln, Technische Informatik (M.Sc.)", RAW / "handbook_test" / "ti_ma_koeln.pdf", "koeln"),
}
CONTENT_START = re.compile(r"(Lerninhalte|Inhalte der Lehrveranstaltung|Inhalte|Lehrinhalte|Qualifikationsziele des Moduls|Modulziele)")
CONTENT_STOP = re.compile(r"(Literatur|Lehr- und Lernmethoden|Lehrmethoden|Prüfungsform|Enthaltene Lehrveranstaltungen|Empfohlene Literatur)")


def clean(t: str, limit: int = 1500) -> str:
    m = CONTENT_START.search(t)
    s = t[m.start():] if m else t
    e = CONTENT_STOP.search(s, 20)
    s = s[: e.start()] if e else s
    s = NAME.sub("[name]", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:limit]


def _pages(path, crop_right=False):
    with pdfplumber.open(path) as pdf:
        out = []
        for p in pdf.pages:
            full = p.extract_text() or ""
            right = (p.crop((p.width * 0.33, 0, p.width, p.height)).extract_text() or "") if crop_right else full
            out.append((full, right))
        return out


def parse_thd(path):
    pages = _pages(path)
    text = "\n".join(f for f, _ in pages)
    starts = list(re.finditer(r"^([BM]-CY-\d+)\s+((?:(?!Modul Nr\.)[^\n]+\n){1,3}?)Modul Nr\.\s*\1", text, re.M))
    rows = []
    for i, m in enumerate(starts):
        block = text[m.start(): starts[i + 1].start() if i + 1 < len(starts) else len(text)]
        ects = re.search(r"^ECTS\s+(\d+(?:[.,]\d+)?)", block, re.M)
        kind = re.search(r"Art der Lehrveranstaltungen\s+(\w+)", block)
        rows.append({"module_no": m.group(1), "title": " ".join(m.group(2).split()), "ects": float(ects.group(1).replace(",", ".")) if ects else None,
                     "type": "elective" if kind and "Wahl" in kind.group(1) else "compulsory", "content": clean(block)})
    return rows


def parse_thws(path):
    pages = _pages(path, crop_right=True)
    rows, cur = [], None
    for full, right in pages:
        m = re.search(r"^Modul:\s*([\d,]+)\s*\n((?:(?!Modulprofil)[^\n]+\n){1,3}?)Modulprofil", full, re.M)
        if m:
            if cur:
                rows.append(cur)
            ects = re.search(r"(\d+(?:\.\d+)?)\s", full[full.find("ECTS-Credits"):] if "ECTS-Credits" in full else "")
            kind = re.search(r"Art des Moduls\s+(\w+)", full)
            cur = {"module_no": m.group(1).split(",")[0], "title": " ".join(m.group(2).split()), "ects": float(ects.group(1)) if ects else None,
                   "type": "elective" if kind and re.search(r"Wahl|WPM", kind.group(1)) else "compulsory", "_text": right}
        elif cur:
            cur["_text"] += "\n" + right
    if cur:
        rows.append(cur)
    for r in rows:
        r["content"] = clean(r.pop("_text"))
    return rows


def parse_aalen(path):
    pages = _pages(path)
    rows, cur = [], None
    for full, _ in pages:
        m = re.search(r"Modul-Nr:\s*(\d+)\s+(.+?)\s+SPO\s*\d+\s+Seite\s+(\d+)", full)
        if m and m.group(3) == "1":
            if cur:
                rows.append(cur)
            cp = re.search(r"Credits\s+(\d+(?:[.,]\d+)?)\s*CP", full)
            kind = re.search(r"Modulart\s+(\w+)", full)
            cur = {"module_no": m.group(1), "title": m.group(2).strip(), "ects": float(cp.group(1).replace(",", ".")) if cp else None,
                   "type": "elective" if kind and "Wahl" in kind.group(1) else "compulsory", "_text": full}
        elif cur:
            cur["_text"] += "\n" + full
    if cur:
        rows.append(cur)
    for r in rows:
        r["content"] = clean(r.pop("_text"))
    return rows


def parse_othr(path):
    """OTH Regensburg: an overview page per module (name, type, ECTS), then sub-module pages with the content."""
    pages = _pages(path)
    rows, cur = [], None
    for full, _ in pages:
        if "Modulbezeichnung (ggf. englische Bezeichnung)" in full:
            if cur:
                rows.append(cur)
            after = full.split("Modulbezeichnung (ggf. englische Bezeichnung)", 1)[1].split("Modulverantwortliche", 1)[0]
            lines = [x.strip() for x in after.splitlines()[1:] if x.strip()]
            name = " ".join(lines)
            name = re.sub(r"\s+(?=[A-Z0-9_]*[0-9_][A-Z0-9_]*$|[A-Z]{2,6}$)\S+$", "", name)   # trailing module code
            name = re.sub(r"^[IV]+(\.\d+)+\s*", "", name).strip()
            table = full.split("[ECTS-Credits]", 1)[1] if "[ECTS-Credits]" in full else ""
            table = re.split(r"Zugeordnete Teilmodule|Verpflichtende Voraussetzungen|Empfohlene Vorkenntnisse|Inhalte", table)[0]
            row = next((l for l in table.splitlines() if re.search(r"\d", l)), "")
            ects = re.findall(r"(\d+(?:[.,]\d+)?)\s*$", row.strip())
            mt = re.search(r"^(Wahlpflichtmodul|Pflichtmodul|Wahlpflicht|Pflicht)\b", table, re.M)
            typ = "elective" if mt and "Wahl" in mt.group(1) else "compulsory"
            cur = {"module_no": "", "title": name, "ects": float(ects[-1].replace(",", ".")) if ects else None, "type": typ,
                   "_page": full, "_text": ""}
        elif cur:
            cur["_text"] += "\n" + full
    if cur:
        rows.append(cur)
    for i, r in enumerate(rows):
        r["module_no"] = f"M{i + 1:03d}"
        page = r.pop("_page")
        r["content"] = clean(r.pop("_text")) if "Teilmodul" in page and r.get("_text", "") != "" else clean(page)
    return rows


def parse_thn(path):
    """TH Nürnberg: each module starts with 'Studiengang ... Informatik', the area lines, then 'Modul <name>'."""
    pages = _pages(path)
    text = "\n".join(f for f, _ in pages)
    starts = list(re.finditer(r"^Studiengang (?:Bachelor|Master) Informatik\n((?:(?!Modul )[^\n]*\n){0,4})Modul (.+)$", text, re.M))
    rows = []
    for i, m in enumerate(starts):
        block = text[m.start(): starts[i + 1].start() if i + 1 < len(starts) else len(text)]
        lp = re.search(r"^Leistungspunkte\s+(\d+(?:[.,]\d+)?)", block, re.M)
        area = m.group(1)
        typ = "elective" if re.search(r"Wahl|Kernmodul|Schwerpunkt|Vertief|frei wählbar", area) else "compulsory"
        body = re.sub(r"^(Lernziel|Inhalt)", r"Inhalte \1", block, flags=re.M)
        rows.append({"module_no": f"N{i + 1:03d}", "title": m.group(2).strip(), "ects": float(lp.group(1).replace(",", ".")) if lp else None,
                     "type": typ, "area": " / ".join(x for x in area.splitlines() if x.strip()), "content": clean(body)})
    return rows


def parse_thd_mt(path):
    """TH Deggendorf Medientechnik: same layout as the cyber handbook, module codes MT-nn."""
    pages = _pages(path)
    text = "\n".join(f for f, _ in pages)
    starts = list(re.finditer(r"^(MT-\d+)\s+((?:(?!Modul Nr\.)[^\n]+\n){1,3}?)Modul Nr\.\s*\1", text, re.M))
    rows = []
    for i, m in enumerate(starts):
        block = text[m.start(): starts[i + 1].start() if i + 1 < len(starts) else len(text)]
        ects = re.search(r"^ECTS\s+(\d+(?:[.,]\d+)?)", block, re.M)
        kind = re.search(r"Art der Lehrveranstaltungen\s+(\w+)", block)
        rows.append({"module_no": m.group(1), "title": " ".join(m.group(2).split()),
                     "ects": float(ects.group(1).replace(",", ".")) if ects else None,
                     "type": "compulsory", "content": clean(block)})
    # the 12 modules MT-28..MT-39 form two specialisations (6 each, 30 ECTS): one is chosen, so they count as electives;
    # MT-16 (AWP) and MT-26 (FWP) are free elective slots without fixed content
    for r in rows:
        n = int(r["module_no"].split("-")[1])
        if 28 <= n <= 39:
            r["type"] = "elective"
        elif n in (16, 26):
            r["type"] = "slot"
    return rows


def parse_ilmenau(path):
    """TU Ilmenau POS export: each module starts with 'Modul: <name>', then 'Pflichtkennz.:' and 'Leistungspunkte:'."""
    pages = _pages(path)
    text = "\n".join(f for f, _ in pages)
    starts = list(re.finditer(r"^Modul: (.+)$", text, re.M))
    rows = []
    for i, m in enumerate(starts):
        block = text[m.start(): starts[i + 1].start() if i + 1 < len(starts) else len(text)]
        lp = re.search(r"Leistungspunkte:\s*(\d+(?:[.,]\d+)?)", block)
        typ = re.search(r"Pflichtkennz\.:\s*(\S+)", block)
        no = re.search(r"Modulnummer:\s*(\d+)", block)
        body = re.sub(r"^(Lernergebnisse / Kompetenzen|Inhalt)$", r"Inhalte \1", block, flags=re.M)
        body = body.split("Literatur")[0] if "Inhalt" in body else body
        rows.append({"module_no": no.group(1) if no else f"I{i + 1:03d}", "title": m.group(1).strip(),
                     "ects": float(lp.group(1).replace(",", ".")) if lp else None,
                     "type": "elective" if typ and "Wahl" in typ.group(1) else "compulsory", "content": clean(body)})
    return rows


def parse_bht(path):
    """BHT Berlin: a table per module starting 'Modulnummer Mnn', title line, 'Status Pflichtmodul|Wahlpflichtmodul'."""
    pages = _pages(path)
    text = "\n".join(f for f, _ in pages)
    starts = list(re.finditer(r"^Modulnummer\s+(.+)\nTitel(?: \(deutsch / englisch\))?\s+(.+)$", text, re.M))
    rows = []
    for i, m in enumerate(starts):
        block = text[m.start(): starts[i + 1].start() if i + 1 < len(starts) else len(text)]
        lps = [float(x.replace(",", ".")) for x in re.findall(r"(\d+(?:,\d+)?) LP", block.split("Workload")[0])]
        st = re.search(r"^Status\s+(\S+)", block, re.M)
        no = m.group(1).split(" / ")[-1].strip()           # "M13 / WP01" -> WP01, "M06 / M07" -> M07
        if " / M" in m.group(1):
            no = m.group(1).replace(" ", "")               # "M06/M07"
        title = m.group(2).rstrip(" /").split(" / ")[0].strip()
        if "\uf0b4" in block.split("Workload")[0] and lps:  # "2 x 2,5 LP"
            lps = [2 * lps[-1]]
        lp = sum(lps) if lps else None
        body = re.sub(r"^Qualifikationsziele / Kompe-", "Qualifikationsziele des Moduls", block, flags=re.M)
        slot = "Studium Generale" in title
        rows.append({"module_no": no, "title": title, "ects": lp,
                     "type": "slot" if slot else "elective" if no.startswith("WP") else "compulsory",
                     "content": clean(body)})
    return rows


def parse_koeln(path):
    """TH Köln (F07): '6.n KÜRZEL - Name' headings, 'Art des Moduls Pflichtmodul|Wahlpflichtmodul', 'ECTS credits n'."""
    pages = _pages(path)
    text = "\n".join(f for f, _ in pages)
    starts = list(re.finditer(r"^6\.(\d+) ([A-Z0-9]+)(?: \([^)]*\))? - (.+)$\nModulkürzel", text, re.M))
    rows = []
    for i, m in enumerate(starts):
        block = text[m.start(): starts[i + 1].start() if i + 1 < len(starts) else len(text)]
        lp = re.search(r"^ECTS credits\s+(\d+(?:[.,]\d+)?)", block, re.M)
        art = re.search(r"^Art des Moduls\s+(\S+)", block, re.M)
        body = block.replace("Learning Outcome(s)", "Lernziele Learning Outcome(s)").replace("Modulinhalte", "Inhalte")
        body = re.sub(r"Empfohlene Literatur.*", "", body, flags=re.S)
        rows.append({"module_no": m.group(2), "title": m.group(3).strip(), "ects": float(lp.group(1).replace(",", ".")) if lp else None,
                     "type": "elective" if art and "Wahl" in art.group(1) else "compulsory", "content": clean(body, 1500)})
    return [r for r in rows if r["ects"]]   # 'Gremienarbeit' carries no credits


PARSERS = {"thd": parse_thd, "thws": parse_thws, "aalen": parse_aalen, "othr": parse_othr, "thn": parse_thn,
           "thd_mt": parse_thd_mt, "ilmenau": parse_ilmenau, "bht": parse_bht, "koeln": parse_koeln}


def main():
    out = []
    for ref, (kind, name, path, fmt) in REFS.items():
        for r in PARSERS[fmt](path):
            out.append({"ref": ref, "kind": kind, "reference": name, **r})
    d = pd.DataFrame(out)
    # Aalen lists specialisation modules twice (as specialisation and as elective): keep one; only the core is compulsory
    aalen_core = {"25807", "25808", "25809", "25610", "25901", "91031", "9999", "91999"}
    d["module_no"] = d.module_no.astype(str)
    a = d.ref == "itsec_ma_aalen"
    d.loc[a, "type"] = ["compulsory" if n in aalen_core else "elective" for n in d.loc[a, "module_no"]]
    d = d.drop_duplicates(["ref", "module_no"]).reset_index(drop=True)
    # OTH Regensburg: catalogue modules are electives (BA: specialisation 'VT' modules after the thesis; MA: sections II/III)
    for ref in ("inf_ba_othr", "inf_ma_othr"):
        g = d.index[d.ref == ref]
        thesis = [i for i in g if re.search(r"Bachelorarbeit|Masterarbeit", str(d.at[i, "title"]))]
        if ref == "inf_ba_othr" and thesis:
            d.loc[[i for i in g if i > thesis[0]], "type"] = "elective"
        if ref == "inf_ma_othr":
            core = r"Projektstudium|Wissenschaftliches Seminar|Masterseminar|Masterarbeit|Wahlpflichtmodul"
            d.loc[[i for i in g if not re.search(core, str(d.at[i, "title"]))], "type"] = "elective"
            d.loc[[i for i in g if re.search(r"Projektstudium|Seminar|Masterarbeit", str(d.at[i, "title"]))], "type"] = "compulsory"
    # OTH Regensburg BA: the practical semester shows no credits on its overview page; its sub-modules give 24 + 2
    d.loc[(d.ref == "inf_ba_othr") & d.title.str.startswith("Praktisches Studiensemester"), "ects"] = 26.0
    # placeholder slots ("Wahlpflichtmodul 1", "Vorlage"): elective slots, not compulsory content
    slot = d.title.astype(str).str.contains(r"Wahlpflichtmodul\s*\d*$|^Vorlage$|Fachbezogenes Wahlpflichtmodul", regex=True)
    has_el = d.groupby("ref").type.transform(lambda s: (s == "elective").any())
    d.loc[slot & has_el, "type"] = "slot"
    d.insert(0, "row_id", [f"H{i:04d}" for i in range(len(d))])
    d.to_csv(VDIR / "handbook_modules.csv", index=False)
    return d


if __name__ == "__main__":
    d = main()
    print(d.groupby(["ref", "type"]).agg(n=("title", "size"), ects=("ects", "sum"), no_ects=("ects", lambda s: s.isna().sum()),
                                         short=("content", lambda s: (s.str.len() < 150).sum())).to_string())


def packets(n_suggest: int = 8, max_rows: int = 32, seed: int = 2026):
    import numpy as np
    from . import steps as S
    from .common import REPO
    d = pd.read_csv(VDIR / "handbook_modules.csv")
    cat = pd.read_csv(VDIR / "emi_module_catalogue.csv")
    modules = pd.read_csv(REPO / "data" / "interim" / "modules_emi_2026.csv")
    modules = modules[modules.title.notna()].reset_index(drop=True)
    match = S.build_matcher(modules)
    sims = match((d.title.fillna("") + " ") * 3 + d.content.fillna(""))
    rng = np.random.default_rng(seed)
    sugg = []
    for i in range(len(d)):
        top = list(np.argsort(-sims[i])[:n_suggest]); rng.shuffle(top)
        sugg.append(" ".join(cat.module_id.iloc[j] for j in top))
    d["suggested"] = sugg
    d.to_csv(VDIR / "handbook_modules.csv", index=False)
    out = VDIR / "handbook_packets"; out.mkdir(exist_ok=True)
    index = "\n".join(f"{r.module_id} | {r.programme} | {r.title}" for r in cat.itertuples())
    man = []
    for ref, g in d.groupby("ref"):
        parts = [g.iloc[i:i + max_rows] for i in range(0, len(g), max_rows)]
        for k, part in enumerate(parts, 1):
            name = f"{ref}_{k}"
            need = sorted({m for s in part.suggested for m in s.split()})
            L = [f"# Handbook-test packet {name}", "", f"Reference programme: {part.reference.iloc[0]}", "",
                 "## Modules of the reference programme to mark", ""]
            for r in part.itertuples():
                L += [f"### {r.row_id} | {r.title} | {r.ects:g} ECTS | {r.type}", r.content or "(no description)",
                      f"Suggested EMI modules: {r.suggested}", ""]
            L += ["## Suggested EMI modules (descriptions)", ""]
            for mid, m in cat.set_index("module_id").loc[need].iterrows():
                L.append(f"#### {mid}: {m.title} ({m.programme}, {m.level}, {m.ects} ECTS)\n{m.description}\n")
            L += ["## Index of all EMI modules (id | programme | title)", "", index]
            (out / f"{name}.md").write_text("\n".join(L), encoding="utf-8")
            man.append({"packet": name, "rows": len(part), "kb": round((out / f"{name}.md").stat().st_size / 1024)})
    return pd.DataFrame(man)


TOTAL_CREDITS = {"itsec_ba_thd": 210, "itsec_ba_thws": 210, "itsec_ma_thd": 90, "itsec_ma_aalen": 90,
                 "inf_ba_othr": 210, "inf_ba_thn": 210, "inf_ma_othr": 90, "inf_ma_thn": 90,
                 "mmt_ba_thd": 210, "mmt_ba_ilmenau": 210, "ti_ma_bht": 90, "ti_ma_koeln": 90}
HSCORE = {"covered": 1.0, "partly": 0.5, "new": 0.0}
HORDER = {"new": 0, "unclear": 1, "partly": 2, "covered": 3}


def _load(rev):
    fs = sorted((VDIR / "handbook_reviews" / rev).glob("*.csv"))
    d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
    d["verdict"] = d.verdict.str.strip().str.lower()
    return d


def results():
    from .verify import kappa
    from .common import EMI_PROGRAMME_NAMES
    d = pd.read_csv(VDIR / "handbook_modules.csv")
    cat = pd.read_csv(VDIR / "emi_module_catalogue.csv").set_index("module_id")
    A, B = _load("A"), _load("B")
    m = d.merge(A[["row_id", "verdict", "emi_modules"]].rename(columns={"verdict": "a", "emi_modules": "a_mod"}), on="row_id") \
         .merge(B[["row_id", "verdict", "emi_modules"]].rename(columns={"verdict": "b", "emi_modules": "b_mod"}), on="row_id")
    m["agree"] = m.a == m.b
    tr_fs = sorted((VDIR / "handbook_reviews").glob("third_reader*.csv"))
    tr = pd.concat([pd.read_csv(f) for f in tr_fs]).set_index("row_id") if tr_fs else pd.DataFrame(columns=["verdict", "emi_modules"])
    if len(tr):
        tr["verdict"] = tr.verdict.str.strip().str.lower()
    def final(r):
        if r.agree:
            return r.a, r.a_mod, "both reviewers"
        if r.row_id in tr.index:
            return tr.verdict[r.row_id], tr.emi_modules[r.row_id], "third reader"
        lo = r.a if HORDER[r.a] <= HORDER[r.b] else r.b
        return lo, (r.a_mod if lo == r.a else r.b_mod), "cautious (pending)"
    m[["final", "final_mod", "settled_by"]] = pd.DataFrame([final(r) for r in m.itertuples()], index=m.index)
    CATS = ["covered", "partly", "new", "unclear"]
    out = []
    for ref, g in m.groupby("ref"):
        j = g[g.final != "unclear"]
        comp, elec = j[j.type == "compulsory"], j[j.type == "elective"]
        comp_cr = g[g.type == "compulsory"].ects.fillna(0).sum()
        need_el = max(TOTAL_CREDITS[ref] - comp_cr, 0) if len(g[g.type == "elective"]) else 0
        sc = lambda x: x.final.map(HSCORE)
        num_c, den_c = (comp.ects * sc(comp)).sum(), comp.ects.sum()
        el_mean = sc(elec).mean() if len(elec) else 0.0
        el_best = sc(elec).sort_values(ascending=False) if len(elec) else pd.Series(dtype=float)
        # best / worst: fill the needed elective credits with the best / worst marked electives (5-credit modules)
        k = int(round(need_el / 5)) if need_el else 0
        best = el_best.head(k).mean() if k else 0.0
        worst = el_best.tail(k).mean() if k else 0.0
        ov = lambda e: (num_c + e * need_el) / (den_c + need_el) if den_c + need_el else float("nan")
        # one-programme share: covered credits (compulsory + elective share) by the EMI programme of the first named module
        prog_of = lambda s: s.final_mod.astype(str).str.split().str[0].map(cat.programme)
        cov = comp[comp.final == "covered"].copy()
        cov["prog"] = prog_of(cov)
        by = cov.groupby("prog").ects.sum()
        if len(elec) and need_el:   # electives count with the same weight as in the overlap
            ce = elec[elec.final == "covered"].copy()
            ce["prog"] = prog_of(ce)
            by = by.add(ce.groupby("prog").size() / len(elec) * need_el, fill_value=0)
        one = (by.max() / (den_c + need_el)) if len(by) else 0.0
        out.append({"ref": ref, "kind": g.kind.iloc[0], "reference": g.reference.iloc[0], "modules": len(g),
                    "agreement": g.agree.mean(), "kappa": kappa(g.a.where(g.a.isin(CATS)), g.b.where(g.b.isin(CATS))),
                    "unclear": int((g.final == "unclear").sum()), "compulsory_overlap": num_c / den_c if den_c else float("nan"),
                    "overlap": ov(el_mean), "overlap_best_electives": ov(best), "overlap_worst_electives": ov(worst),
                    "new_teaching_credits": float(((1 - sc(comp)) * comp.ects).sum() + (1 - el_mean) * need_el),
                    "one_programme": one, "one_programme_name": by.idxmax() if len(by) else "",
                    "pending": int((g.settled_by == "cautious (pending)").sum())})
    R = pd.DataFrame(out)
    R["passes"] = R.overlap.between(0.40, 0.80) & (R.one_programme <= 0.80)
    m.to_csv(VDIR / "handbook_rows.csv", index=False)
    R.to_csv(VDIR / "handbook_results.csv", index=False)
    return R, m
