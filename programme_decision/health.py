"""Health check of the whole analysis (programme_decision/RULES.md, section 7). It reports and changes nothing.

    python -m programme_decision.health       # after programme_decision.run; writes results/health.json
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from study_program_intelligence.analysis.funnel_units import OFFER_TYPES
from study_program_intelligence.joint import frame2 as F
from study_program_intelligence.joint.common import REPO
from study_program_intelligence.joint.offered import offered_set

from . import run as R
from .students import CAMPUS

RAW = REPO / "data" / "raw"
FIRST_YEARS, YEAR = RAW / "destatis" / "21311-0011_HS.csv", "2024-10P6M"
BASE = ("offered", "lenient", "content", "teachable first")


def h1(x: R.Decision, kept: pd.DataFrame) -> dict:
    o = pd.read_csv(OFFER_TYPES, low_memory=False, dtype={"programme_id": str})
    own = o[o["is_oth"]]
    base = lambda t: re.sub(r"\s+(BA|MA)$", "", t).lower()
    titles = [re.sub(r"\s+(Bachelor|Master)\b.*$", "", t).lower() for t in own["title"]]
    same = [p for p in kept["programme"] if base(p) in titles]
    double = int(o["programme_id"].duplicated().sum() + o.duplicated(["title", "institution", "city", "level", "study_form"]).sum())
    return {"double offers": double, "offers": len(o), "full-time": int(o["full_time"].sum()), "kept programmes with the title of an OTH programme": same,
            "OTH titles that contain one of the kept titles": sorted({t for t in titles for p in kept["programme"] if base(p) in t and base(p) != t}), "good": double == 0 and not same}


def h2(x: R.Decision, kept: pd.DataFrame) -> dict:
    """German first-years per bachelor programme and foreign first-years per programme at the Amberg campus against our estimates
    for the start year 2024, before the loss to other OTH programmes."""
    h = pd.read_csv(FIRST_YEARS, sep=";", dtype=str)
    h = h[(h["3_variable_attribute_label"] == "Insgesamt") & (h["4_variable_attribute_label"] == CAMPUS["Amberg"][0])]
    v = lambda who, t: int(h[(h["time"] == t) & (h["2_variable_attribute_label"] == who)]["value"].iloc[0])
    o = pd.read_csv(OFFER_TYPES, low_memory=False)
    o = o[o["is_oth"] & o["city"].eq(CAMPUS["Amberg"][1])]
    ba, all_ = int(o["level"].eq("bachelor").sum()), len(o)
    b = x.d.loc[kept.index][lambda t: t["level"] == "bachelor"]
    out = {}
    for t in (YEAR, "2025-10P6M"):
        g, i = v("Deutsche", t) / ba, v("Ausländer", t) / all_
        eg, ei = float((b["G"] / b["share new to OTH"]).median()), float((b["I"] / b["share new to OTH"]).median())
        out[t[:4]] = {"German per bachelor programme, official": round(g, 1), "German, our median estimate": round(eg, 1), "German, factor": round(eg / g, 2),
                      "foreign per programme, official": round(i, 1), "foreign, our median estimate": round(ei, 1), "foreign, factor": round(ei / i, 2)}
    y = out["2024"]
    low = kept.assign(n=(x.students["German students only"] / y["German, factor"] + x.students["main"] - x.students["German students only"])[kept.index])
    out["students 2032 if the German numbers are as high as OTH's official average"] = low.set_index("programme")["n"].round(1).sort_values(ascending=False).to_dict()
    return {**out, "good": max(y["German, factor"], 1 / y["German, factor"], y["foreign, factor"], 1 / y["foreign, factor"]) <= 2}


def second_way(g: pd.DataFrame) -> float:
    """Share taught, written again from the rule: compulsory rows in full, electives up to 60 or 165 credits, first the ones EMI
    can teach. General modules (languages, soft skills) count as taught (docs/criteria_funnel_final.md, G4); a row that needs a
    laboratory EMI lacks does not."""
    known = (g["covered"].isin(["E1", "E2"]) & g["lab"].ne("yes")) | g["general"].eq("yes")
    can = (known | g["topic"].fillna("none").ne("none") | g["parent_field"].eq("yes") | g["covered"].isin(["E1", "E2"])) & (g["lab"].ne("yes") | g["general"].eq("yes"))
    e, comp = g["ects"].astype(float), g["kind"].eq("compulsory")
    free = min(max({"bachelor": 165, "master": 60}[g["level"].iloc[0]] - e[comp].sum(), 0), e[~comp].sum())
    first = min(free, e[~comp & can].sum())
    el = first * e[~comp & known].sum() / e[~comp & can].sum() if first else 0.0
    return float((e[comp & known].sum() + el) / (e[comp].sum() + free))


def h3(x: R.Decision, kept: pd.DataFrame, figures: pd.DataFrame) -> dict:
    f, off, reg = F.facts("offered").reset_index(), offered_set(), F.registry()
    key = {R.T.CHECKED2[(c, lv)]: p for p, c, lv in zip(kept["programme"], x.d.loc[kept.index, "candidate"], x.d.loc[kept.index, "level"])}
    refs = {r: key[k] for r, k in zip(reg["ref"], reg["key"]) if k in key and r in set(f["ref"])}
    only = set(pd.read_csv(R.T.ONLY)["row"])
    f = f[f["ref"].isin(refs)]
    yes = f[f["covered"].isin(["E1", "E2"])]
    wrong = [r for r, c in zip(yes["row"], yes["covering"]) if any(n not in off for n in re.split(r"[+;, ]+", str(c)) if n)]
    f.loc[f["row"].isin(only), "covered"] = "E1"
    a = figures[(figures["basis"] == "offered") & (figures["marking"] == "lenient") & (figures["size"] == "content") & (figures["electives"] == "teachable first")].set_index("ref")["overlap"]
    gaps = {r: round(100 * (second_way(g) - a[r]), 2) for r, g in f.groupby("ref")}
    return {"handbooks": len(refs), "courses compared": len(f), "counted as taught, but not in a timetable": wrong, "largest gap between the two calculations (points)": max(abs(v) for v in gaps.values()),
            "gaps above 1 point": {k: v for k, v in gaps.items() if abs(v) > 1}, "good": not wrong and max(abs(v) for v in gaps.values()) <= 1}


def h4(x: R.Decision) -> dict:
    j, occ = pd.read_csv(R.JOBS), pd.read_csv(R.OCC)
    missing, texts = [], {}
    for r in j.to_dict("records"):
        pdf = r["source"].split(" ")[0]
        if pdf not in texts:
            texts[pdf] = re.sub(r"[ \t]+", " ", subprocess.run(["pdftotext", "-layout", str(RAW / "joint_refs" / f"{pdf}.pdf"), "-"], capture_output=True).stdout.decode("utf-8", "ignore").replace(".", ""))
        if not re.search(rf"\b{r['jobs_2025']} {r['jobs_2035']} {r['jobs_2045']}\b", texts[pdf]):
            missing.append(int(r["kldb3"]))
    g = {r["kldb3"]: (r["jobs_2035"] - r["jobs_2025"]) / r["jobs_2025"] * 100 for r in j.to_dict("records")}
    by = {}
    for r in occ.to_dict("records"):
        by[r["candidate"]] = by.get(r["candidate"], 0.) + r["weight"] * g[r["kldb3"]]
    gap = max(abs(by[c] - v) for c, v in zip(x.d["candidate"], x.jobs["main"]))
    return {"rows": len(j), "rows whose three job numbers are not found in the PDF text": missing, "largest gap in growth (points)": round(gap, 4), "good": gap <= .1}


def h5(x: R.Decision, kept: pd.DataFrame) -> dict:
    s, g, k = x.students["main"][kept.index], x.jobs["main"][kept.index], kept["programme"].to_numpy()
    z = lambda v, ref: (v - ref.mean()) / ref.std()
    ways = {"1 to 5 over the 66 kinds (used)": kept["score"].to_numpy(), "1 to 5 over the kept programmes": (R.points(s) + R.points(g)) / 2,
            "ranks": -(pd.Series(-s).rank() + pd.Series(-g).rank()).to_numpy(), "standard scores": z(s, x.students["main"]) + z(g, x.jobs["main"])}
    order = {w: k[np.argsort(-v, kind="stable")][:3].tolist() for w, v in ways.items()}
    return {"first three": order, "good": len({v[0] for v in order.values()}) == 1}


def h6(x: R.Decision, kept: pd.DataFrame, figures: pd.DataFrame) -> dict:
    top = kept.sort_values("place").index[0]
    key, reg = R.T.CHECKED2[(x.d.at[top, "candidate"], x.d.at[top, "level"])], F.registry()
    a = figures[figures["ref"].isin(reg.loc[reg["key"] == key, "ref"]) & (figures["basis"] == "offered") & (figures["marking"] == "lenient")]
    main = a[(a["size"] == "content") & (a["electives"] == "teachable first")].set_index("ref")["overlap"]
    size = a[(a["size"] == "size") & (a["electives"] == "teachable first")].set_index("ref")["overlap"]
    out = {r: bool(((main.drop(r) >= .4) & (main.drop(r) <= .8)).all()) for r in main.index}
    return {"programme": kept.at[top, "programme"], "taught % by handbook": (100 * main).round(1).to_dict(), "taught % by handbook, credits compared by size": (100 * size).round(1).to_dict(),
            "keeps the rule without": out, "good": len(main) > 1 and all(out.values())}


def h7() -> dict:
    old = R.RES
    names = ("ranking.csv", "tests.csv", "combinations.csv", "random_errors.csv", "numbers.json")
    with tempfile.TemporaryDirectory() as t:
        R.RES = Path(t)
        try:
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                R.main()
            text = lambda p: p.read_text(encoding="utf-8")
            differ = [n for n in names if text(Path(t) / n) != text(old / n)]
        finally:
            R.RES = old
    return {"files that differ": differ, "good": not differ}


def h8(x: R.Decision, kept: pd.DataFrame) -> dict:
    s = (R.points(x.students["main"]) + R.points(x.d["old job growth"].to_numpy())) / 2
    o = pd.Series(s[kept.index], index=kept["programme"]).sort_values(ascending=False)
    top = kept.sort_values("place")["programme"].iloc[0]
    return {"first three with the forecast of 2024": o.head(3).round(2).to_dict(), "place of the first": int(list(o.index).index(top)) + 1, "good": o.index[0] == top}


def oth_share(x: R.Decision, kept: pd.DataFrame) -> dict:
    """Extra: how many of the first programme's students may come from other OTH programmes before it loses the first place?"""
    k = kept.sort_values("place")
    top, second = k.index[0], k.iloc[1]
    now = 1 - x.d.at[top, "share new to OTH"]
    s = x.students["main"]
    score = lambda share: (1 + 4 * (s[top] * (1 - share) / (1 - now) - s.min()) / (s.max() - s.min()) + R.points(x.jobs["main"])[top]) / 2
    grid = np.arange(0, 1, .001)
    n = lambda share: s[top] * (1 - share) / (1 - now)
    return {"programme": k["programme"].iloc[0], "share from other OTH programmes, used": round(float(now), 3), "loses the first place above": round(float(grid[[score(v) >= second["score"] for v in grid]].max()), 3),
            "fewer than 20 new students above": round(float(grid[n(grid) >= 20].max()), 3), "all shares used": {p: round(float(1 - v), 2) for p, v in zip(k["programme"], x.d.loc[k.index, "share new to OTH"])}}


def main() -> None:
    warnings.simplefilter("ignore")
    x = R.Decision()
    m = x.ranking()
    kept = m[m["keeps the rules"]]
    fig = R.T.figures()
    out = {"H1 search data": h1(x, kept), "H2 size of the student numbers": h2(x, kept), "H3 course comparisons": h3(x, kept, fig), "H4 job numbers": h4(x), "H5 way of giving points": h5(x, kept),
           "H6 one handbook": h6(x, kept, fig), "H7 repeated run": h7(), "H8 version of the forecast": h8(x, kept), "extra: students taken from other OTH programmes": oth_share(x, kept)}
    (R.RES / "health.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=lambda v: v.item()) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, ensure_ascii=False, default=lambda v: v.item()))


if __name__ == "__main__":
    main()
