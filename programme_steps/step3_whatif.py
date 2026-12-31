"""What if an assumption of step 3 is different? One assumption at a time (programme_steps/RULES.md, section 10).

    python -m programme_steps.step3_whatif        # from the repository root; needs the project's data/ folder

Information only: the list of step 3 does not change. Also written: two worked examples with the numbers behind each part of the
calculation. Outputs in programme_steps/results/: step3_whatif.json, step3_whatif.csv, step3_example.json.
"""

from __future__ import annotations

import json
import warnings
from dataclasses import replace

import numpy as np
import pandas as pd

from study_program_intelligence.analysis.catchment import haversine
from study_program_intelligence.analysis.options import AMBERG, counties

from .step1 import RES
from .step3 import LIMIT, RULE, TOO_HIGH, Count, the_list

TRIED = {"place: Amberg or Weiden, whichever is nearer": replace(RULE, weiden=True),
         "OTH programmes: only the closest": replace(RULE, oth="closest"),
         "OTH programmes: each one on its own": replace(RULE, oth="each"),
         "OTH programmes: related ones of other universities too": replace(RULE, oth="both sides"),
         "pull of a related OTH programme: a quarter": replace(RULE, pull=0.25),
         "pull of a related OTH programme: the same": replace(RULE, pull=1.0),
         "strength of the distance: 1.3": replace(RULE, strength=1.3),
         "strength of the distance: 1.95": replace(RULE, strength=1.95),
         "shortest distance: 2 km": replace(RULE, shortest=2.0),
         "shortest distance: 10 km": replace(RULE, shortest=10.0),
         "German students: Germany": replace(RULE, region="DE"),
         "graduates who start a master: 30 %": replace(RULE, to_master=0.3),
         "graduates who start a master: 70 %": replace(RULE, to_master=0.7),
         "international students: as in Germany on average": replace(RULE, campus=False)}
EXAMPLES = {"Informatik BA": "Informatik", "IT-Sicherheit BA": "Informatik"}    # kind: its main official subject in the statistics


def example(c: Count, r: dict, subject: str) -> dict:
    """The numbers behind each part of the calculation, for one bachelor."""
    x, code, people, geo = c.kind(r), c.inter.smap[subject], c.people[r["level"]], counties()
    students, programmes = c.table[(r["level"], "BY")]
    names = people.merge(geo[["lat", "lon", "county_name"]], on=["lat", "lon"], how="left", validate="1:1")["county_name"]
    t = pd.DataFrame({"district": names, "school leavers": people["mass"], "km to Amberg": haversine(people["lat"], people["lon"], *AMBERG), "choose the new programme": x["districts"]})
    t["share %"] = 100 * t["choose the new programme"] / t["school leavers"]
    assert len(t) == 96 and abs(t["choose the new programme"].sum() - x["young people for OTH"]) < 1e-6
    a = c.inter.attraction
    out = {"main official subject": subject, "German beginners of the subject in Bavaria": int(students[code]), "Bavarian bachelor programmes of the subject": round(float(programmes[code]), 1),
           "foreign beginners of the subject in Germany": int(c.inter.first[code].loc[2024]), "programmes of the subject in Germany": round(float(c.inter.supply[code]), 1),
           "foreign students at the campus Amberg": a["foreign students Amberg"], "programmes at the campus Amberg": a["programmes Amberg"], "foreign students in Germany": a["foreign students in Germany"], "programmes in Germany": a["programmes in Germany"],
           "campus factor": round(float(a["Amberg"]), 3), "school leavers in Bavaria": int(people["mass"].sum()), "districts": len(t)}
    out |= {key: round(float(x[key]), 3) for key in ("German per Bavarian programme", "young people for OTH", "young people for an average similar place", "place factor", "international per programme", "would come to OTH anyway %", "German new to OTH", "international new to OTH", "students new to OTH")}
    out |= {"of the young people for OTH, would be at OTH anyway": round(float(x["young people for OTH"] * x["would come to OTH anyway %"] / 100), 1), "similar places in Bavaria": x["similar places in Bavaria"], "similar places in Germany": x["similar places in Germany"], "related OTH programmes": x["related OTH programmes"]}
    shown = pd.concat([t.nlargest(6, "choose the new programme"), t[t["district"].isin(["Nürnberg", "München, Landeshauptstadt", "Regensburg"])]]).drop_duplicates("district")
    return out | {"some districts": shown.round(2).to_dict("records")}


def main() -> None:
    warnings.simplefilter("ignore")
    c, k = Count(), the_list()
    rows = k.to_dict("records")
    base = pd.DataFrame([c.kind(r) for r in rows])
    t = k[["kind", "level", "name"]].assign(rule=base["students new to OTH"])
    for name, s in TRIED.items():
        t[name] = [c.kind(r, s)["students new to OTH"] for r in rows]
    t[f"German numbers: {TOO_HIGH} times lower"] = base["German new to OTH"] / TOO_HIGH + base["international new to OTH"]
    now, out = t["rule"] >= LIMIT, {"the rule": {"stay": int((t["rule"] >= LIMIT).sum())}}
    for name in t.columns[4:]:
        x = t[name] >= LIMIT
        out[name] = {"stay": int(x.sum()), "leave": t.loc[now & ~x, "name"].tolist(), "stay too": t.loc[~now & x, "name"].tolist()}
    for limit in (15, 25):
        x = t["rule"] >= limit
        out[f"limit: {limit}"] = {"stay": int(x.sum()), "leave": t.loc[now & ~x, "name"].tolist(), "stay too": t.loc[~now & x, "name"].tolist()}
    tried = [x for x in out if x != "the rule"]
    always = [n for n in t.loc[now, "name"] if all(n not in out[x]["leave"] for x in tried)]
    out["stay in every case"] = always
    num = t.select_dtypes("float").columns
    t[num] = t[num].round(3)
    t.sort_values("rule", ascending=False).to_csv(RES / "step3_whatif.csv", index=False, encoding="utf-8", lineterminator="\n")
    by_name = {r["name"]: r for r in rows}
    for file, x in (("step3_whatif.json", out), ("step3_example.json", {n: example(c, by_name[n], s) for n, s in EXAMPLES.items()})):
        (RES / file).write_text(json.dumps(x, indent=1, ensure_ascii=False, default=lambda v: v.item() if isinstance(v, np.generic) else str(v)) + "\n", encoding="utf-8", newline="\n")
        print(json.dumps(x, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
