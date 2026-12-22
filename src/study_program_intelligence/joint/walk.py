"""J4, J7: which candidates get a module check (docs/criteria_joint.md, "The walk").

    python -m study_program_intelligence.joint.walk            # nominees of both routes, the walk, the reference tries

Route A: the funnel's gate order (rules version 4), nominees = EMI-field (reader's mark), not mixed, at least 20
first-years; the reader marks exist for its first 20 positions, so route A nominates from those. Route B: the
cross-check's ranking per level with its handbook rule off and band / relabel as flags; nominees = eligible kinds.
The lists take turns (A, B bachelor, B master). Reference status comes from the reference registry (joint.refs): the
walk is rerun whenever a reference is found or given up.
Outputs: data/interim/joint/nominees.csv, walk.csv, tries.csv, walk.json.
"""

from __future__ import annotations

import copy
import warnings

import pandas as pd

from ..crosscheck import engine as E
from ..crosscheck.common import EMI_PROGRAMME_NAMES, load_universe, subjects_of
from .common import CHECKED_MIN, FIRST_A, HAW, INTERIM, LEVELS, MIN_COHORT, OUT, PART_TIME, TRIES_MAX, slug, write_json

ORDER4, LIST4, OFFERS = INTERIM / "funnel4_gate_order.csv", INTERIM / "funnel4_check_list.csv", INTERIM / "funnel2_offer_types.csv"
NAME_HALF, MIN_OFFERS = 0.5, 3
TITLE_STEMS = {                                    # how a title names the subject (German and English forms); fixed before any handbook was fetched
    "Sensortechnik": ["sensor"], "Mikrotechnik, Mikrosystemtechnik": ["mikrosystem", "mikrotechn", "microsystem", "mikroelektronik"],
    "Datenwissenschaft, Data Science": ["data science", "datenwissenschaft", "data analytics"], "Automatisierungstechnik": ["automatisierung", "automation"],
    "Softwaretechnik": ["software"], "Technische Informatik": ["technische informatik", "computer engineering", "embedded"],
    "Medien-, Multimediatechnik": ["medientechn", "media technolog", "multimedia", "media engineering"], "Druck-, Medientechnik": ["druck", "print", "medientechn", "media technolog"],
    "IT-Sicherheit": ["security", "sicherheit"], "Informatik": ["informatik", "computer science"], "Mediendesign, -kunst": ["mediendesign", "media design", "medienkunst"],
    "Film-, Fernsehproduktion": ["film", "fernseh"], "Umweltinformatik": ["umweltinformatik", "environmental informatics"], "Technomathematik": ["technomathematik"],
}


def route_b() -> pd.DataFrame:
    """The cross-check's ranking before its three rule changes of 29 Nov (J7): the module check decides those questions."""
    rules = copy.deepcopy(E.agreed_rules())
    rules["step2_relabel"]["relabel_risk_action"] = "flag"
    rules["step3_fit"]["above_band_action"] = "flag"
    rules["step3_fit"]["handbook_check"] = "off"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = E.run(E.prepare_for(rules), rules)
    r = res["ranking"].copy()
    r["rank"] = r.groupby("level")["score"].rank(ascending=False, method="first").astype(int)
    return r.sort_values(["level", "rank"]).reset_index(drop=True)


def at_oth(subject: str, level: str) -> bool:
    """Condition "not already at OTH": the same programme name at the same level (J2: the only name rule)."""
    norm = lambda s: s.lower().replace("ü", "ue").replace("ä", "ae").replace("ö", "oe").strip()
    return any(norm(n.rsplit(" (", 1)[0]) == norm(subject) and n.endswith(f"({level})") for n in EMI_PROGRAMME_NAMES.values())


def route_a(b_kinds: set[str]) -> pd.DataFrame:
    """Route A's first 20 positions with their crosswalk to a route-B kind: the B subject is the most frequent subject
    among the candidate's full-time offers of the level and listed by more than half of at least 3 offers, or it is
    listed by at least half of them and is part of the candidate's name."""
    order = pd.read_csv(ORDER4).set_index(["candidate", "level"])
    chk = pd.read_csv(LIST4)
    d = pd.read_csv(OFFERS, low_memory=False, dtype={"programme_id": str})
    d["subj"] = d["subjects"].map(subjects_of)
    rows = []
    for r in chk.to_dict("records"):
        key = (int(r["candidate"]), r["level"])
        gross = float(order.at[key, "gross central"])
        types = [int(t) for t in str(r["types"]).split("; ")]
        a = d[d["assigned_type"].isin(types) & (d["level"] == r["level"]) & d["full_time"].astype(bool)]
        counts = pd.Series([x for xs in a["subj"] for x in set(xs)], dtype=object).value_counts()
        lv = LEVELS[r["level"]]
        match = ""
        if len(counts):
            named = [s for s in counts.index if counts[s] / len(a) >= NAME_HALF and s.lower() in str(r["name"]).lower()]
            top = [counts.index[0]] if len(a) >= MIN_OFFERS and counts.iloc[0] / len(a) > NAME_HALF else []      # a majority of at least 3 offers
            for s in top + named:
                if f"{s} | {lv}" in b_kinds:
                    match = f"{s} | {lv}"
                    break
        control = bool(r["control"])
        nominee = bool(r["EMI-field"]) and not bool(r["mixed"]) and gross >= MIN_COHORT and int(r["gate order"]) <= FIRST_A
        why = [x for x, bad in (("outside EMI's field", not r["EMI-field"]), ("mixed type", bool(r["mixed"])), ("below 20 first-years", gross < MIN_COHORT),
                                ("beyond route A's first 20 (the funnel's control)", int(r["gate order"]) > FIRST_A)) if bad]
        rows.append({"route": "A", "list": "A", "rank": int(r["gate order"]), "a candidate": key[0], "level": lv, "name": str(r["name"])[:60],
                     "key": match or f"A{key[0]} {str(r['name']).split(';')[0].strip()} | {lv}", "b kind": match, "nominee": nominee, "not a nominee because": "; ".join(why),
                     "full-time offers": len(a), "of them part-time by study model": int(a["study_models"].fillna("").str.contains(PART_TIME).sum()), "control": control})
    return pd.DataFrame(rows)


def nominees() -> pd.DataFrame:
    b = route_b()
    a = route_a(set(b["kind"]))
    rows = a.to_dict("records")
    for r in b.to_dict("records"):
        oth = at_oth(r["subject"], r["level"])
        why = [x for x, bad in (("already at OTH (same name and level)", oth), ("not eligible in the cross-check (class size or topic coverage)", not bool(r["eligible"]))) if bad]
        rows.append({"route": "B", "list": f"B {r['level']}", "rank": int(r["rank"]), "a candidate": "", "level": r["level"], "name": r["subject"], "key": r["kind"], "b kind": r["kind"],
                     "nominee": not why, "not a nominee because": "; ".join(why), "full-time offers": int(r["offers_de"]), "of them part-time by study model": "", "control": False})
    return pd.DataFrame(rows)


def walk(nom: pd.DataFrame, status: dict) -> pd.DataFrame:
    """The turns. status: key -> "checked" | "no handbook"; anything else is still open."""
    lists = {name: g[g["nominee"]].sort_values("rank").to_dict("records") for name, g in nom.groupby("list")}
    pos = {name: 0 for name in lists}
    in_set, checked, turn = {}, 0, 0
    while checked < CHECKED_MIN and any(pos[n] < len(lists[n]) for n in lists):
        for name in ("A", "B BA", "B MA"):
            if checked >= CHECKED_MIN:
                break
            while pos[name] < len(lists[name]):
                r = lists[name][pos[name]]
                pos[name] += 1
                if r["key"] in in_set:                                   # the same programme, nominated by the other route: joins it
                    continue
                turn += 1
                st = status.get(r["key"], "open")
                in_set[r["key"]] = {"turn": turn, "list": name, "rank in its list": r["rank"], "key": r["key"], "level": r["level"], "name": r["name"],
                                    "a candidate": r["a candidate"], "status": st}
                checked += st == "checked"
                break
    by = {}
    for name, rows in lists.items():
        for r in rows:
            by.setdefault(r["key"], set()).add("A" if name == "A" else "B")
    w = pd.DataFrame(list(in_set.values()))
    w["found by"] = [{("A",): "route A", ("B",): "route B", ("A", "B"): "both routes"}[tuple(sorted(by[k]))] for k in w["key"]]
    return w


def extras(nom: pd.DataFrame, w: pd.DataFrame, status: dict) -> pd.DataFrame:
    """Candidates already checked by either team that the walk did not reach: they stay in the set (never smaller)."""
    rows = []
    for r in nom.to_dict("records"):
        if r["key"] not in set(w["key"]) and status.get(r["key"]) == "checked" and r["key"] not in {x["key"] for x in rows}:
            rows.append({"turn": "", "list": r["list"], "rank in its list": r["rank"], "key": r["key"], "level": r["level"], "name": r["name"], "a candidate": r["a candidate"],
                         "status": "checked", "found by": "already checked (control of the funnel)" if r["control"] else ("already checked, " + ("a nominee" if r["nominee"] else "not a nominee: " + r["not a nominee because"]))})
    return pd.DataFrame(rows)


def tries(nom: pd.DataFrame) -> pd.DataFrame:
    """Reference offers for a route-B kind: its full-time offers (not part-time by study model, not OTH), those whose
    title names the subject first (J2: a subject tag alone does not make a programme of that kind), then universities
    of applied sciences before universities, nearest OTH first, one per institution."""
    u = load_universe(exclude_part_time=True)
    u = u[~u["is_oth"].astype(bool)]
    rows = []
    for r in nom[(nom["route"] == "B") & nom["nominee"]].to_dict("records"):
        subject, lv = r["name"], r["level"]
        a = u[(u["level"] == lv) & u["subj"].map(lambda xs: subject in xs)].copy()
        a["haw"] = a["institution_type"] == HAW
        stems = TITLE_STEMS.get(subject, [w.lower() for w in subject.replace(",", " ").split() if len(w) >= 6])
        a["title names the subject"] = a["title"].str.lower().map(lambda t: any(x in t for x in stems))
        a = a.sort_values(["title names the subject", "haw", "km_oth", "programme_id"], ascending=[False, False, True, True], kind="mergesort").drop_duplicates("institution")
        for k, o in enumerate(a.head(3 * TRIES_MAX).to_dict("records"), 1):
            rows.append({"key": r["key"], "slug": slug(r["key"]), "try": k, "institution": o["institution"], "city": o["city"], "title": o["title"], "degree": o["degree"],
                         "programme_id": o["programme_id"], "km to OTH": round(float(o["km_oth"]), 0), "university of applied sciences": bool(o["haw"]), "title names the subject": bool(o["title names the subject"]),
                         "study models": o["study_models"], "all subjects": "; ".join(o["subj"])})
    return pd.DataFrame(rows)


def main() -> None:
    from .refs import status as ref_status
    OUT.mkdir(parents=True, exist_ok=True)
    nom = nominees()
    nom.to_csv(OUT / "nominees.csv", index=False)
    st = ref_status()
    w = walk(nom, st)
    w = pd.concat([w, extras(nom, w, st)], ignore_index=True)
    w.to_csv(OUT / "walk.csv", index=False)
    tries(nom).to_csv(OUT / "tries.csv", index=False)
    res = {"nominees": nom[nom["nominee"]].groupby("list").size().to_dict(), "in the set": len(w), "checked": int((w["status"] == "checked").sum()),
           "open": w.loc[w["status"] == "open", "key"].tolist(), "no handbook": w.loc[w["status"] == "no handbook", "key"].tolist(),
           "found by both routes": w.loc[w["found by"] == "both routes", "key"].tolist()}
    write_json(OUT / "walk.json", res)
    pd.set_option("display.width", 240)
    pd.set_option("display.max_colwidth", 60)
    print(w.to_string())
    print(res)


if __name__ == "__main__":
    main()
