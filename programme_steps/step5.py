"""Step 5: job growth from 2025 to 2035 (programme_steps/RULES.md, section 14).

    python -m programme_steps.step5 links        # the links from programme to jobs; saved in Git before the forecast was opened
    python -m programme_steps.step5              # growth and points, needs step5_jobs.csv

Sources: the official list of job titles (Bundesagentur für Arbeit, KldB 2010) and the forecast of BIBB and IAB.
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from .step1 import HERE, INTERIM, RES

LINKS, JOBS, NOTES, OLD = HERE / "step5_links.csv", HERE / "step5_jobs.csv", HERE / "step5_notes.csv", HERE.parent / "docs" / "simple_occupations.csv"
TITLES, GROUPS = INTERIM / "joint" / "kldb2010_berufsbenennungen.csv", INTERIM / "joint" / "kldb2010_berufsgruppen_3.csv"
WRONG_FILM = "corrected: the job title Filmemacher/in is in group 944, which was missing"
# after the check of the links (RULES.md, section 15); the links before are in results/step5_before_check
CHECK_VISUAL = "changed after the check: most jobs that two universities name are image processing, AI and software, so 431 is the main group and not 232"
CHECK_ONLINE = "changed after the check: most named jobs are in marketing, and web development was missing"
# kind: (job groups with the main group first, why it is not the earlier link); the weights follow from the number of groups
CHANGED = {158: ((944, 945, 232), WRONG_FILM), 170: ((944, 945, 232), WRONG_FILM), 514: ((232, 944), "corrected like Film: film titles are in 944"),
           507: ((431, 232, 434), CHECK_VISUAL), 653: ((921, 923, 431), CHECK_ONLINE), 1001: ((431, 434, 263), "new: as the bachelor"), 1002: ((431,), "new: as the bachelor"),
           1003: ((232,), "new: own job title Designer/in (Hochschule) - Kommunikationsdesign")}
WEIGHTS = {1: (1.0,), 2: (0.6, 0.4), 3: (0.5, 0.3, 0.2)}
# one job title per group for the programmes that passed step 4; True: the first title is the programme's own job title
TEN = {"Film BA": (True, "Filmemacher/in", "Kameramann/-frau", "Filmdesigner/in"),
       "Online-Medien BA": (False, "Onlinemarketing-Manager/in", "Multimedia-Projektmanager/in", "Web-Entwickler/in"),
       "Medienmanagement BA": (True, "Medienwirt/in / Medienmanager/in", "Onlinemarketing-Manager/in"),
       "Digital Engineering MA": (False, "Ingenieurinformatiker/in - Prozeß-/Automatisierungstechnik", "Ingenieurinformatiker/in", "Ingenieur/in - Elektrotechnik (Elektronik)"),
       "IT-Sicherheit BA": (True, "Cyber-Security-Consultant", "Software-Ingenieur/in"),
       "Elektrische Energiesysteme BA": (True, "Elektroingenieur/in - Energietechnik", "Ingenieur/in - Elektrotechnik (Elektronik)"),
       "Systems Engineering BA": (True, "Ingenieur/in - Systems Engineering", "Mechatronikingenieur/in", "Ingenieur/in - Elektrotechnik (Elektronik)"),
       "Embedded Systems BA": (True, "Embedded-Systems-Entwickler/in", "Ingenieur/in - Elektrotechnik (Elektronik)", "Software-Ingenieur/in"),
       "Visual Computing MA": (False, "Medieninformatiker/in", "Computervisualist/in", "Software-Ingenieur/in"),
       "Medien und Kommunikation BA": (True, "Diplom-Kommunikationswirt/in (Uni)", "PR-Berater/in", "Content-Manager/in")}
ALL, STRONG, MEDIUM, WEAK = 0, "strong", "medium", "weak"


def links() -> pd.DataFrame:
    kinds, old = pd.read_csv(RES / "step3_kinds.csv"), pd.read_csv(OLD)
    title = pd.read_csv(TITLES, dtype=str).drop_duplicates("berufsbenennung").set_index("berufsbenennung")["kldb5"]
    name = pd.read_csv(GROUPS, dtype=str).set_index("kldb")["name"]
    rows = []
    for k in kinds.itertuples():
        o = old[old["candidate"] == k.kind]
        groups, why = CHANGED.get(k.kind, (tuple(o["kldb3"]), "earlier link, not changed"))
        weights = WEIGHTS[len(groups)]
        if k.kind not in CHANGED:
            assert tuple(o["weight"]) == weights, k.name
        own, *jobs = TEN.get(k.name, (None, *[""] * len(groups)))
        for i, (g, w, j) in enumerate(zip(groups, weights, jobs, strict=True)):
            code = title[j] if j else ""
            assert not j or (code[:3] == str(g) and code[4] in "34"), (k.name, j, code)       # the title is in this group and needs a degree or a similar level
            rows.append({"kind": k.kind, "level": k.level, "programme": k.name, "job group": g, "name of the group": name[str(g)], "weight": w, "job title": j, "code of the title": code,
                         "own job title": "" if own is None or i else ("yes" if own else "no"), "link": why})
    d = pd.DataFrame(rows)
    assert d["programme"].nunique() == len(kinds) and np.allclose(d.groupby("programme")["weight"].sum(), 1)
    return d


def points(x: pd.Series) -> pd.Series:
    return 1 + 4 * (x - x.min()) / (x.max() - x.min())


def word(growth: float, all_jobs: float) -> str:
    return STRONG if growth > 0 else MEDIUM if growth > all_jobs else WEAK


def growth(link: pd.DataFrame, jobs: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    """Per programme: growth in %, points and word. The growth is the weighted mean of the growth of its job groups."""
    g = 100 * (jobs[end] / jobs[start] - 1)
    d = link.assign(part=link["job group"].map(g) * link["weight"])
    assert d["part"].notna().all()
    r = d.groupby("programme", sort=False)["part"].sum().rename("growth").to_frame()
    return r.assign(points=points(r["growth"]), word=[word(v, g[ALL]) for v in r["growth"]])


def older(jobs: pd.DataFrame) -> pd.DataFrame:
    """The forecast of 2024 has the years 2023, 2030 and 2040: 2025 and 2035 lie on the straight line between them."""
    a, b, c = (jobs[f"forecast 2024: {y}"] for y in (2023, 2030, 2040))
    return pd.DataFrame({"2025": a + (b - a) * 2 / 7, "2035": (b + c) / 2})


def result() -> pd.DataFrame:
    link, jobs = pd.read_csv(LINKS), pd.read_csv(JOBS).set_index("job group")
    new, old = growth(link, jobs, "forecast 2026: 2025", "forecast 2026: 2035"), growth(link, older(jobs), "2025", "2035")
    answer = pd.read_csv(RES / "step4_programmes.csv").set_index("programme")["answer"]
    r = pd.DataFrame({"level": link.groupby("programme", sort=False)["level"].first(), "answer of step 4": answer.reindex(new.index).fillna("not compared (fewer than 20 students)"),
                      "job growth 2025 to 2035 %": new["growth"], "job points": new["points"], "word": new["word"],
                      "forecast of 2024: growth %": old["growth"], "forecast of 2024: word": old["word"]})
    r["firm"] = np.where(r["word"] == r["forecast of 2024: word"], "yes", "no")
    return r.sort_values("job growth 2025 to 2035 %", ascending=False, kind="stable")


def ten(r: pd.DataFrame) -> pd.DataFrame:
    """The programmes that passed step 4, with the range from the rounded job numbers and the two notes without points."""
    link, jobs, notes = pd.read_csv(LINKS), pd.read_csv(JOBS).set_index("job group"), pd.read_csv(NOTES).set_index("programme")
    a, b = jobs["forecast 2026: 2025"], jobs["forecast 2026: 2035"]          # thousand people, rounded to full thousands by the source
    t = r[r["answer of step 4"] == "yes"].drop(columns=["level", "answer of step 4"])
    for name, x, y in (("lowest", a + 0.5, b - 0.5), ("highest", a - 0.5, b + 0.5)):
        g = 100 * (y / x - 1)
        t[f"growth %, {name} with rounding"] = link.assign(v=link["job group"].map(g) * link["weight"]).groupby("programme")["v"].sum().reindex(t.index)
    share = 100 * notes["main tasks a computer could do"] / notes["main tasks"]
    ai = pd.cut(share, [-1, 30, 70, 100], labels=["low", "medium", "high"]).astype(object).fillna("no data")
    return t.join(notes[["unemployment rate 2025 %", "shortage 2025"]]).join(share.rename("AI: tasks a computer could do %")).join(ai.rename("AI: word"))


if __name__ == "__main__":
    if sys.argv[1:] == ["links"]:
        links().to_csv(LINKS, index=False, encoding="utf-8", lineterminator="\n")
        d = pd.read_csv(LINKS)
        print(d["programme"].nunique(), "programmes,", d["job group"].nunique(), "job groups")
        print(d[d["programme"].isin(TEN)][["programme", "job group", "weight", "job title", "own job title", "link"]].to_string(index=False))
    else:
        r = result()
        r.round(4).to_csv(RES / "step5_programmes.csv", encoding="utf-8", lineterminator="\n")
        t = ten(r)
        t.round(4).to_csv(RES / "step5_ten.csv", encoding="utf-8", lineterminator="\n")
        print(t.round(2).drop(columns="shortage 2025").to_string())
