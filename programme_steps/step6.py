"""Step 6: the ranking (programme_steps/RULES.md, section 16).

    python -m programme_steps.step6        # writes results/step6_ranking.csv and results/step6.json

Input: students new to OTH (step 3), the programmes with "yes" (step 4), job points (step 5, after the check of the links).
"""

from __future__ import annotations

import json

import pandas as pd

from .step1 import RES
from .step5 import points

WEIGHTS = (30, 40, 50, 60, 70)          # weight of the students in per cent; the rest is the weight of the jobs
MAIN, CLOSE, NO_PLACE = 50, 0.10, "Film BA"
FILM = {"50.5": None, "40.1": 40.05286}  # students of Film BA: the number of step 3, and with OTH's own Digital Design counted as a whole programme


def table(students: pd.Series, jobs: pd.Series, weight: int, without: str | None = NO_PLACE) -> pd.DataFrame:
    """One table: points, score and place. The programme `without` keeps its row, but gets no place."""
    t = pd.DataFrame({"student points": students, "job points": jobs})
    t["score"] = (weight * t["student points"] + (100 - weight) * t["job points"]) / 100
    t["place"] = t["score"].drop(without, errors="ignore").rank(ascending=False, method="min")
    return t.sort_values("score", ascending=False)


def main() -> None:
    k = pd.read_csv(RES / "step3_kinds.csv").set_index("name")
    jobs, before = (pd.read_csv(RES / f / "step5_programmes.csv").set_index("programme") for f in ("", "step5_before_check"))
    ten = jobs.index[jobs["answer of step 4"] == "yes"]
    every = points(k["students new to OTH"])                       # lowest and highest of all 62 programmes
    assert len(k) == 62 and len(ten) == 10 and set(ten) <= set(k.index)
    tables = {w: table(every[ten], jobs.loc[ten, "job points"], w) for w in WEIGHTS}
    first = {w: t["place"].idxmin() for w, t in tables.items()}
    main_table = tables[MAIN].dropna(subset="place")
    winner, second = main_table.index[:2]
    safer = main_table.index[~k.loc[main_table.index, "thin data"]]
    gap = float(main_table["score"].iloc[0] - main_table["score"].iloc[1])
    film = {}
    for label, number in FILM.items():
        x = k["students new to OTH"].copy()
        x[NO_PLACE] = x[NO_PLACE] if number is None else number
        film[label] = {w: int(table(points(x)[ten], jobs.loc[ten, "job points"], w, None).at[NO_PLACE, "place"]) for w in WEIGHTS}
    old = {w: table(every[ten], before.loc[ten, "job points"], w)["place"].idxmin() for w in WEIGHTS}
    out = {"first place, main table": winner, "second place, main table": second, "word": "clear winner" if set(first.values()) == {winner} else "leading option", "points between first and second, main table": round(gap, 4),
           "too close to call": gap < CLOSE, "first in each table (weight of the students)": first, "first has thin student data": bool(k.at[winner, "thin data"]), "best with safer student data": safer[0], "its place": int(main_table.at[safer[0], "place"]),
           "places of Film BA if it had one (students of Film BA)": film, "first with the links before the check of step 5": old}
    rows = pd.concat([t.assign(**{"students %": w, "jobs %": 100 - w}) for w, t in tables.items()]).rename_axis("programme").reset_index()
    rows["students new to OTH"], rows["thin data"], rows["job growth 2025 to 2035 %"] = rows["programme"].map(k["students new to OTH"]), rows["programme"].map(k["thin data"]), rows["programme"].map(jobs["job growth 2025 to 2035 %"])
    rows["place"] = rows["place"].astype("Int64")
    rows[["students %", "jobs %", "place", "programme", "students new to OTH", "thin data", "job growth 2025 to 2035 %", "student points", "job points", "score"]].round(4).to_csv(RES / "step6_ranking.csv", index=False, encoding="utf-8", lineterminator="\n")
    (RES / "step6.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for w, t in tables.items():
        print(f"\nstudents {w} %, jobs {100 - w} %\n" + t.round(3).to_string())
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
