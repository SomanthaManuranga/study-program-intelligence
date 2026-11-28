"""Funnel dashboard: data for the meeting dashboard (criteria in docs/criteria_dashboard_funnel.md).

Run from the repository root:

    python -m study_program_intelligence.report.funnel_dashboard

Reads the funnel's final tables in results/ (final frame and rules version 4), the module facts (final_facts(): the
readers' marks in docs/funnel4_marks_*.csv) and the Destatis tables for the student series. Writes reports/dashboard/
with index.html (copied from app/funnel_dashboard/index.html) and data.js (every number the page shows). Open
reports/dashboard/index.html in a browser; no server is needed.

Checks while building (the build stops if one fails):
- D2: per handbook, the ECTS split from the module rows equals results/final_frame/funnel5_frame.csv;
- D3: each checked candidate's 2019-2024 series gives back its trend in funnel4_candidates.csv;
- D4: the new-to-OTH curve gives back the decision's values.
No lecturer labels are exported (D10).
"""

from __future__ import annotations

import json
import shutil

import numpy as np
import pandas as pd

from ..analysis.funnel_common import INTERIM, REPO_ROOT, REPORTS as FUNNEL_REPORTS
from ..analysis.funnel_final import BASE, ONE_PASSER, SWS_A_YEAR, SWS_PER_ECTS, VARIANTS, weights
from ..analysis.funnel_mark4 import CAT_TABLE, TAUGHT, TT_TABLE, cat_ects, final_facts, numbers, readings
from ..analysis.funnel_merge import UNITS4, alive
from ..analysis.funnel_types import OFFER_TYPES
from ..analysis.funnel_units import SERIES, SUBJECT_MAP, destatis_bavaria, pool_series, pool_weights, slope_pct

RESULTS = REPO_ROOT / "results"
TEMPLATE = REPO_ROOT / "app" / "funnel_dashboard" / "index.html"
OUT = FUNNEL_REPORTS.parent / "dashboard"
REFS = INTERIM / "funnel4_refs"
MIN_OVERLAP, MAX_OVERLAP = 0.40, 0.80          # the checks in analysis/funnel_final.py main()

# Short English names for the checked candidates (labels only; every number comes from the tables).
LABELS = {159: "Cybersecurity", 342: "Business analytics & data science", 160: "Elektrotechnik", 279: "Systems engineering",
          283: "Data science", 227: "Computational engineering", 308: "Communication & social media", 13: "Informatik (control)"}
CONDITIONS = ["at least 40 % already taught", "not above 80 %", "every module has a suitable EMI lecturer", "no lab EMI lacks",
              "at least 20 first-years"]
CONDITION_TEXT = {"at least 40 % already taught": "At least 40 % already taught at EMI",
                  "not above 80 %": "Not more than 80 % already taught",
                  "every module has a suitable EMI lecturer": "A suitable EMI teacher for every module",
                  "no lab EMI lacks": "No lab EMI does not have",
                  "at least 20 first-years": "At least 20 first-years"}
VARIANT_TEXT = {"final frame": "The agreed rules (final decision)",
                "electives split as all listed electives (rule as written)": "Electives counted as listed, not chosen",
                "credit-size reading": "An EMI module covers only its own credits",
                "strict marking (topic must exist at EMI)": "A teacher counts only if EMI teaches that exact topic",
                "teaching assignments up to 10 ECTS allowed": "Hired teachers allowed for up to 10 credits",
                "minimum cohort 25": "At least 25 first-years instead of 20",
                "80 % end on one existing programme": "The 80 % limit applied to one existing programme"}
STATUS = {"taught": "Already taught at EMI", "general": "General module (languages, soft skills, academic writing), counted as taught by OTH's existing offer",
          "N": "New course, an EMI teacher is suitable", "new": "No suitable EMI teacher", "lab": "Needs a lab EMI does not have"}


def readable(reason: str) -> str:
    """'fails: a; b' -> 'Fails on: A text; B text' with the condition texts of the page."""
    if not reason.startswith("fails: "):
        return "Passes" if reason == "passes" else reason
    texts = {**CONDITION_TEXT, "at least 25 first-years": "At least 25 first-years"}
    return "Fails on: " + "; ".join(texts.get(x, x) for x in reason[len("fails: "):].split("; "))


def r(x, n=1):
    return None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), n)


def short(name: str) -> str:
    n = str(name).split(";")[0].strip()
    return n[:1].upper() + n[1:]


def module_rows(f: pd.DataFrame, frame: pd.DataFrame, ce: dict, emi_title: dict, tt_title: dict) -> tuple[list, list]:
    """Per handbook, the final-frame weight and status of every module row; checked against funnel5_frame.csv (D2)."""
    rows, books = [], []
    spec = BASE
    for ref, g in f.groupby("ref"):
        g = g.reset_index()
        lv = g["level"].iloc[0]
        rd = readings(g, spec["marking"], spec["size"], ce)
        keep = rd["counts"]
        g, rd = g[keep], rd[keep]
        taught = TAUGHT[lv]
        w = weights(g, rd, taught, spec["electives"])
        counted = float(w.sum())
        part = lambda flag: float(w[flag].sum())
        gen = rd["general"]
        split = {"taught": part(rd["covered"] & ~gen), "general": part(rd["covered"] & gen), "N": part(rd["N"]),
                 "new": part(rd["new"]), "lab": part(rd["lab"])}
        scaled = {k: v / counted * taught for k, v in split.items()}
        overlap = (split["taught"] + split["general"]) / counted
        x_ects = (split["new"] + split["lab"]) / counted * taught
        new_ects = (1 - overlap) * taught
        fr = frame[(frame["variant"] == "final frame") & (frame["ref"] == ref)].iloc[0]
        for a, b in ((overlap, fr["overlap"]), (x_ects, fr["X ECTS"]), (new_ects, fr["new teaching ECTS"]),
                     (new_ects * SWS_PER_ECTS / SWS_A_YEAR, fr["professor-equivalents"])):
            assert abs(a - b) < 1e-6, f"D2 failed for {ref}: {a} vs {b}"
        meta = json.loads((REFS / f"{ref}.json").read_text(encoding="utf-8"))
        cid = int(g["candidate"].iloc[0])
        books.append({"ref": ref, "candidate": cid, "level": lv, "institution": meta.get("institution"), "title": meta.get("title"),
                      "url": meta.get("handbook_url"), "modules": int(len(g)), "taught base": taught,
                      "split": {k: r(v, 2) for k, v in scaled.items()}, "overlap": r(overlap, 4), "new teaching": r(new_ects, 2),
                      "no suitable teacher": r(x_ects, 2), "professor-equivalents": r(new_ects * SWS_PER_ECTS / SWS_A_YEAR, 2),
                      "one-programme share": r(fr["one-programme share"], 4), "one programme": str(fr["programme"])})
        for i in g.index:
            st = "lab" if rd.at[i, "lab"] else "general" if (rd.at[i, "covered"] and rd.at[i, "general"]) else "taught" if rd.at[i, "covered"] \
                else "N" if rd.at[i, "N"] else "new"
            cov = [x for x in numbers(str(g.at[i, "covering"]))] if str(g.at[i, "covering"]) not in ("", "nan") else []
            topic = str(g.at[i, "topic"])
            rows.append({"row": g.at[i, "row"], "ref": ref, "candidate": cid, "module": g.at[i, "module"], "kind": g.at[i, "kind"],
                         "ects": r(g.at[i, "ects"], 1), "counted": r(w[i] / counted * taught, 2), "status": st,
                         "covering": [{"code": c, "title": emi_title.get(c, tt_title.get(c, ""))} for c in cov],
                         "topic": None if topic in ("none", "nan", "") else {"code": topic, "title": emi_title.get(topic, tt_title.get(topic, ""))},
                         "unsure": str(g.at[i, "unsure"]) == "yes", "reason": str(g.at[i, "reason"]), "basis": str(g.at[i, "basis"])})
    return rows, books


def series(cands: list[int]) -> dict:
    """German first-years in Bavaria 2019-2024 of each checked candidate's subject pool (as funnel_merge.main); D3."""
    u = alive(pd.read_csv(UNITS4))
    d = pd.read_csv(OFFER_TYPES, low_memory=False, dtype={"programme_id": str})
    smap = pd.read_csv(SUBJECT_MAP).set_index("label")["code"].to_dict()
    by = destatis_bavaria()
    C = pd.read_csv(RESULTS / "v4_rerun" / "funnel4_candidates.csv", float_precision="round_trip").set_index(["candidate", "level"])
    out = {}
    for cid in cands:
        part = u[(u["candidate"] == cid) & (u["level"] == "bachelor")]
        types = sorted(int(t) for t in part["type"])
        a = d[d["assigned_type"].isin(types) & (d["level"] == "bachelor")]
        kind, y0, y1, _ = SERIES["bachelor"]
        y = pool_series(by.loc[kind], pool_weights(a, smap)).reindex(range(y0, y1 + 1))
        trend = float(C.at[(cid, "bachelor"), "trend"])
        assert abs(slope_pct(y, y0, y1) - trend) < 1e-6, f"D3 failed for {cid}"
        out[str(cid)] = {"years": list(range(y0, y1 + 1)), "values": [r(v, 1) for v in y], "trend": r(trend, 2),
                         "validated": bool(C.at[(cid, "bachelor"), "trend validated"])}
    return out


def main() -> None:
    dec = json.loads((RESULTS / "final_frame" / "funnel5_decision.json").read_text(encoding="utf-8"))
    K = pd.read_csv(RESULTS / "final_frame" / "funnel5_candidates.csv")
    frame = pd.read_csv(RESULTS / "final_frame" / "funnel5_frame.csv", float_precision="round_trip")
    order = pd.read_csv(RESULTS / "v4_rerun" / "funnel4_gate_order.csv", float_precision="round_trip")
    chk = pd.read_csv(RESULTS / "v4_rerun" / "funnel4_check_list.csv")
    rank4 = pd.read_csv(RESULTS / "v4_rerun" / "funnel4_rank.csv")
    step8 = json.loads((RESULTS / "v4_rerun" / "funnel4_step8.json").read_text(encoding="utf-8"))
    s2 = json.loads((RESULTS / "step2_types" / "step2.json").read_text(encoding="utf-8"))
    s3 = json.loads((RESULTS / "step3_screen" / "step3.json").read_text(encoding="utf-8"))
    cat, tt = pd.read_csv(CAT_TABLE), pd.read_csv(TT_TABLE)
    emi_title = dict(zip(cat["number"], cat["title"]))
    tt_title = dict(zip(tt["number"], tt["subject"]))

    base = K[K["variant"] == "final frame"]
    checked = base[base["reason"] != "not checked: no complete public module handbook"]
    inside = checked[~checked["control"]]
    winner = base[base["passes"] & ~base["control"]]
    assert len(winner) == 1
    win_id = int(winner["candidate"].iloc[0])

    # funnel stages
    stages = [{"n": s2["offers"], "label": "All bachelor and master programmes in Germany"},
              {"n": s2["units"], "label": f"Sorted into {s2['stable_types'] + s2['mid_sized_types'] + s2['rare_types']:,} kinds of programme; kinds at bachelor or master level offered by at least two universities"},
              {"n": s3["primary"], "label": "Left after removing: already at OTH, teacher training, a reliably falling trend, clearly outside EMI's field"},
              {"n": len(order), "label": "Same-named groups joined into candidates, each given a score"},
              {"n": int((chk["gate order"] <= 20).sum()), "label": "The best scores"},
              {"n": len(inside), "label": "In EMI's field, enough students and a public module handbook: checked module by module"},
              {"n": len(winner), "label": "Passes every condition"}]

    # step-7 weights: the project's weights without feasibility, rescaled
    w8 = {k: v for k, v in step8["weights"].items() if k != "feasibility"}
    total = sum(w8.values())
    score_weights = {k: r(v / total, 4) for k, v in w8.items()}

    # all 175 candidates
    top = {int(g): rs for g, rs in zip(chk["gate order"], chk["reason"])}
    final_reason = {(int(c), lv): rs for c, lv, rs in zip(base["candidate"], base["level"], base["reason"])}
    cands = []
    for x in order.to_dict("records"):
        key = (int(x["candidate"]), x["level"])
        go = int(x["gate order"])
        if key in final_reason:
            status = "passes" if final_reason[key] == "passes" else ("not checked" if final_reason[key].startswith("not checked") else "fails")
            why = readable(final_reason[key])
        elif go in top:
            status, why = "not checked", top[go]
        else:
            status, why = "outside the best 20", ""
        cands.append({"id": key[0], "level": key[1], "name": short(x["name"]), "full name": x["name"], "order": go,
                      "label": LABELS.get(key[0]) if key[1] == "bachelor" else None,
                      "score": r(x["pre-gate score"], 3), "trend": r(x["trend"], 2), "trend validated": bool(x["trend validated"]),
                      "first-years": r(x["gross central"], 1), "new to OTH": r(x["net_new"], 1), "new low": r(x["net-new low"], 1),
                      "new high": r(x["net-new high"], 1), "ads": r(x["ads"], 0), "similar 150": r(x["similar_150"], 0),
                      "values": {k: r(x[k], 2) for k in ("demand", "labour", "fit", "differentiation", "regional")},
                      "top20": go <= 20, "status": status, "why": why})

    # the checked candidates
    C = pd.read_csv(RESULTS / "v4_rerun" / "funnel4_candidates.csv", float_precision="round_trip").set_index(["candidate", "level"])
    check = []
    for x in checked.to_dict("records"):
        key = (int(x["candidate"]), x["level"])
        c = C.loc[key]
        lo, hi = (float(v) for v in str(x["overlap (min-max)"]).split("-"))
        nlo, nhi = (float(v) for v in str(x["new teaching ECTS (min-max)"]).split("-"))
        check.append({"id": key[0], "label": LABELS[key[0]], "order": int(x["gate order"]), "control": bool(x["control"]),
                      "passes": bool(x["passes"]), "reason": readable(x["reason"]),
                      "conditions": {k: bool(x[k]) for k in CONDITIONS},
                      "overlap": [r(lo, 3), r(hi, 3)], "new teaching": [r(nlo, 1), r(nhi, 1)],
                      "no suitable teacher": r(x["beyond existing resources (max ECTS)"], 1),
                      "one-programme share": r(x["largest share from one programme"], 3),
                      "first-years": r(x["first-years"], 1), "new to OTH": r(x["new to OTH"], 1),
                      "new low": r(c["net-new low"], 1), "new high": r(c["net-new high"], 1),
                      "share from OTH": r(c["share from OTH (central)"], 3), "break-even": r(c["break-even share from OTH"], 3),
                      "ads": r(c["ads"], 0), "similar 150": r(c["similar_150"], 0), "similar 100": r(c["similar within 100 km"], 0),
                      "trend": r(c["trend"], 2), "trend validated": bool(c["trend validated"]),
                      "not teachable": [m for m in str(x["modules no EMI lecturer is suitable for"]).replace(" | ", "; ").split("; ") if m and m != "nan"]})

    f, ce = final_facts(), cat_ects()
    f = f[f["ref"].isin(frame.loc[frame["variant"] == "final frame", "ref"])]
    mods, books = module_rows(f, frame, ce, emi_title, tt_title)
    for b in books:
        b["label"] = LABELS.get(b["candidate"], str(b["candidate"]))
    for c in check:
        top_book = max((b for b in books if b["candidate"] == c["id"]), key=lambda b: b["one-programme share"])
        assert abs(top_book["one-programme share"] - c["one-programme share"]) < 1e-3
        c["one programme"] = top_book["one programme"]

    # strengths: counted ECTS of the checked handbooks each EMI module covers (an E2 pair splits the credits)
    cover = {}
    for m in mods:
        if m["status"] != "taught" or not m["covering"] or m["candidate"] == 13:
            continue
        for c in m["covering"]:
            if c["code"].startswith("E"):
                e = cover.setdefault(c["code"], {"code": c["code"], "title": c["title"], "ects": 0.0, "candidates": set()})
                e["ects"] += m["counted"] / len(m["covering"])
                e["candidates"].add(LABELS[m["candidate"]])
    strengths = sorted(({**v, "ects": r(v["ects"], 1), "candidates": sorted(v["candidates"])} for v in cover.values()), key=lambda v: (-v["ects"], v["code"]))
    strengths = [v for v in strengths if v["ects"] >= strengths[14]["ects"]]          # the first 15, ties at the cut kept
    for c in check:                                                                     # credits on topics EMI does not teach today (N without a topic)
        c["new topics"] = r(max(sum(m["counted"] for m in mods if m["ref"] == b["ref"] and m["status"] == "N" and m["topic"] is None)
                                for b in books if b["candidate"] == c["id"]), 1)

    # D4: the new-to-OTH curve for the recommendation
    w = next(x for x in check if x["id"] == win_id)
    gross = float(C.at[(win_id, "bachelor"), "gross central"])
    curve = [{"share": s / 100, "new": r(gross * (1 - s / 100), 2)} for s in range(0, 61)]
    d = dec["decision"]
    assert abs(gross * (1 - d["share from OTH (model)"]) - d["new to OTH"]) < 0.05
    assert all(abs(gross * (1 - s) - v) < 0.05 for s, v in zip((0.35, 0.50), d["new to OTH at 35 % / 50 % from OTH"]))
    assert abs(gross * (1 - d["break-even share from OTH"]) - ONE_PASSER) < 0.05

    # sensitivity matrix
    sens = []
    for v in VARIANTS:
        sub = K[(K["variant"] == v) & (K["reason"] != "not checked: no complete public module handbook")]
        sens.append({"variant": v, "text": VARIANT_TEXT[v], "cells": {str(int(c)): {"passes": bool(p), "reason": readable(rs)} for c, p, rs in zip(sub["candidate"], sub["passes"], sub["reason"])}})

    earlier = {"weights": step8["weights"], "draws": 10000, "specs": step8["specs"],
               "rank": [{"id": int(x["type"]), "label": LABELS.get(int(x["type"])), "in set": bool(x["in the decision set"]),
                         "p1": r(x["P(rank 1)"], 4), "promethee": r(x["PROMETHEE net flow"], 4), "won": r(x["specs won (share of the grid)"], 4),
                         "score": r(x["central score"], 3)} for x in rank4.to_dict("records")],
               "winners": step8["winners over the grid"], "by combination": step8["winners within each combination"],
               "promethee first": step8["decision"]["PROMETHEE rank 1"][0], "p1 top": step8["decision"]["P(rank 1)"]}

    # guards for the sentences the page states in words (they must still hold after a rerun)
    by = {c["id"]: c for c in check}
    bk = lambda cid: [b for b in books if b["candidate"] == cid]
    assert LABELS[win_id] == "Data science", "the page names data science as the winner"
    assert all(abs(b["no suitable teacher"] - 5.0) < 1e-6 and b["split"]["lab"] == 0 for b in bk(159)), "cybersecurity: one 5-credit module per handbook"
    assert all(abs(b["no suitable teacher"] - 5.0) < 0.1 and b["split"]["lab"] == 0 for b in bk(279)), "systems engineering: one module"
    for cid in (159, 279):                                                              # "a single compulsory module per handbook"
        for b in bk(cid):
            bad = [m for m in mods if m["ref"] == b["ref"] and m["status"] in ("new", "lab") and m["counted"] > 0]
            assert len(bad) == 1 and bad[0]["kind"] == "compulsory", f"{b['ref']}: one compulsory module without a teacher"
    et = [b for b in bk(160) if b["split"]["new"] > 0]
    assert len(et) == 1 and et[0]["overlap"] > MAX_OVERLAP and abs(et[0]["no suitable teacher"] - 5.0) < 1e-6, "Elektrotechnik: one handbook fails on one module and on 80 %"
    assert any("berufsbegleitend" in b["title"] and b["split"]["new"] == 0 and b["overlap"] <= MAX_OVERLAP for b in bk(160)), "the part-time Elektrotechnik handbook passes both"
    assert BASE["min_cohort"] <= by[win_id]["first-years"] < VARIANTS["minimum cohort 25"]["min_cohort"], "just above the minimum"
    assert by[13]["passes"] and by[13]["control"], "the Informatik control passes"
    assert step8["winners over the grid"].get(f"{win_id} bachelor", 0) == 0, "earlier run: data science wins no spec"
    assert all(v.get("none") == 1.0 for k, v in step8["winners within each combination"].items() if k.startswith("strict")), "earlier run: nothing passes under strict marking"
    not_checked = base[base["reason"] == "not checked: no complete public module handbook"]
    assert (not_checked["level"] == "master").all()

    stamp = dec["stamp"]
    data = {"built from": {"final frame commit": stamp["commit"], "final frame date": stamp["date"],
                           "job ads counted on": str(C.at[(win_id, "bachelor"), "counted on"]), "statistics window": "2019-2024"},
            "rules": {"min overlap": MIN_OVERLAP, "max overlap": MAX_OVERLAP, "min cohort": BASE["min_cohort"], "recommend if new": ONE_PASSER,
                      "taught base": TAUGHT["bachelor"], "score weights": score_weights, "top": int((chk["gate order"] <= 20).sum()),
                      "assignment cap": VARIANTS["teaching assignments up to 10 ECTS allowed"]["assignments"],
                      "cohort variant": VARIANTS["minimum cohort 25"]["min_cohort"]},
            "screens": s3["dropped"], "kinds": s2["stable_types"] + s2["mid_sized_types"] + s2["rare_types"],
            "stages": stages, "decision": d, "winner": win_id, "candidates": cands, "checked": check, "books": books,
            "modules": mods, "strengths": strengths, "series": series([x["id"] for x in check]), "curve": curve,
            "sensitivity": sens, "earlier": earlier, "labels": {str(k): v for k, v in LABELS.items()},
            "conditions": [{"key": k, "text": CONDITION_TEXT[k]} for k in CONDITIONS], "status text": STATUS,
            "emi modules": int((cat["level"] == "bachelor").sum()), "readers": readers_summary(), "masters not checked": len(not_checked)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "data.js").write_text("window.DASH = " + json.dumps(data, ensure_ascii=True, default=lambda o: sorted(o) if isinstance(o, set) else str(o)) + ";\n", encoding="utf-8")
    shutil.copyfile(TEMPLATE, OUT / "index.html")
    print(json.dumps({"out": str(OUT), "candidates": len(cands), "checked": len(check), "handbooks": len(books), "modules": len(mods),
                      "data.js KB": round((OUT / "data.js").stat().st_size / 1024)}, indent=1))


def readers_summary() -> dict:
    """The blind marking as recorded in the Step 7 summary of rules version 4 (basis of every row) and the pairs file."""
    s = json.loads((RESULTS / "v4_rerun" / "funnel4_step7.json").read_text(encoding="utf-8"))
    b = s["basis"]
    agree = sum(v for k, v in b.items() if k.startswith("first two agree"))
    third = sum(v for k, v in b.items() if k.startswith("third reader"))
    assert agree + third == s["rows"]
    return {"rows": s["rows"], "agree": agree, "third": third, "agreement": r(agree / s["rows"], 4),
            "consistency rows": sum(v for k, v in b.items() if "consistency" in k), "pairs": len(pd.read_csv(INTERIM / "funnel4_pairs.csv"))}


if __name__ == "__main__":
    main()
