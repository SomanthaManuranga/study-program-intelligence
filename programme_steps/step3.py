"""Step 3: students new to OTH today, for the 62 kinds (programme_steps/RULES.md, sections 8, 10 and 11).

    python -m programme_steps.step3        # from the repository root; needs the project's data/ folder

One function counts every kind, so the added and the joined kinds are treated like the others. All assumptions stand in
`Setting`; step3_whatif.py changes them one at a time. The earlier results are kept: the first run and the extra test
(RULES.md, section 9) in results/step3_first_run/, the second run (section 10) in results/step3_second_run/. Outputs in
programme_steps/results/: step3.json, step3_kinds.csv.
"""

from __future__ import annotations

import json
import warnings
from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np
import pandas as pd

from programme_decision.health import FIRST_YEARS, YEAR
from programme_decision.students import CAMPUS, International
from study_program_intelligence.analysis.catchment import haversine
from study_program_intelligence.analysis.demand_split import load as statistics
from study_program_intelligence.analysis.funnel_capture import BETA, ORIGINS, TRANSITION, anchor_of, huff, pool_tables, sites_of
from study_program_intelligence.analysis.funnel_common import config
from study_program_intelligence.analysis.funnel_units import load_step2, map_label, pool_weights
from study_program_intelligence.analysis.options import AMBERG, WEIDEN, origins

from .step1 import HERE, RES

LIMIT, WORDS = 20.0, ((25.0, "clearly above"), (20.0, "just above"), (16.0, "just below"), (-np.inf, "clearly below"))
JOINED = {(160, "master"): [160, 226]}                                    # two kinds of step 2 that are one subject
ADDED = {1001: ("yes", r"^(?:technische informatik|computer engineering)\b|(?:/|fachrichtung )technische informatik"),
         1002: ("partly", r"\bbioinformati"), 1003: ("partly", r"kommunikationsdesign|visuelle kommunikation|communication design")}      # AI mark for EMI's field, title rule
MAIN_SUBJECT = 0.5                                                         # a subject that at least half of a kind's programmes have
TOO_HIGH = 1.6                                                             # German numbers against OTH's official average, earlier check H2
FIRST, SECOND = RES / "step3_first_run", RES / "step3_second_run"
SUBJECTS, GROUPS = HERE / "step3_exams_subjects.csv", HERE / "step3_exams_groups.csv"     # official exam numbers, Bavaria 2024
LATER, EXAM_YEAR = "exams after a first degree", 2024                      # later exams: master exams and doctorates


@dataclass(frozen=True)
class Setting:
    """The assumptions of the calculation. The defaults are the rule of RULES.md, sections 10 and 11."""

    weiden: bool = False          # True: a new bachelor is in Amberg or Weiden, whichever is nearer
    oth: str = "related"          # OTH programmes that count: "related" (one place per city), "closest", "each" (each on its own), "both sides" (related ones of other universities too)
    pull: float = 0.5             # pull of a related programme; the new programme and a similar programme have 1
    strength: float = 1.6         # strength of the distance: twice as far = about a third of the pull
    shortest: float = 5.0         # km; nobody is nearer than this
    region: str = "BY"            # German students of Bavaria ("BY") or Germany ("DE")
    to_master: float | str = "subject"   # Germans who start a master per German final exam: "subject" (every official subject has its own number), "group" (one per subject group), or one number for all
    stop: float = 0.07            # part of the people who start a master and stop it
    campus: bool = True           # international students as at the campus Amberg; False: as in Germany on average


RULE, SECOND_RUN, FIRST_RUN = Setting(), Setting(to_master=0.5), Setting(weiden=True, oth="closest", to_master=0.5)


@lru_cache
def start_a_master(how: float | str, stop: float) -> pd.Series | float:
    """Germans who start a master for every German final exam, per official subject (RULES.md, section 11)."""
    if not isinstance(how, str):
        return how
    t, g = pd.read_csv(SUBJECTS).set_index("code"), pd.read_csv(GROUPS).set_index("group")
    german = g["German master exams"] / g["German exams"]                   # German master exams per German exam, whole group
    part = german / (g[LATER] / g["exams"])                                 # the same per later exam (German and foreign, with doctorates)
    group = t["group"].map(german)
    finish = group if how == "group" else (t[LATER] / t["exams"] * t["group"].map(part)).fillna(group)
    return finish / (1 - stop)                                              # more people start than finish


def distance_model(people: pd.DataFrame, places: np.ndarray, pull: np.ndarray, is_oth: np.ndarray, new: list[tuple[float, float]], strength: float, shortest: float) -> dict:
    """Who would choose the new programme? The young people of every district are shared among all places by
    pull / distance ** strength (Huff model). people: number ("mass") and position of every district; for a master the
    students at every university of applied sciences. places: lat and lon of the existing programmes. The new programme has
    the pull 1. Without it, its students would be shared among the other places in the same way."""
    number = people["mass"].to_numpy(float)

    def reach(where: np.ndarray) -> np.ndarray:
        km = haversine(people["lat"].to_numpy()[:, None], people["lon"].to_numpy()[:, None], where[:, 0], where[:, 1])
        return np.maximum(km, shortest) ** -strength

    others, own = reach(places) * pull, reach(np.array(new)).max(axis=1)
    everything = others.sum(axis=1) + own
    chosen = number * own / everything                                      # of every district: how many choose the new programme
    at_oth = others[:, is_oth].sum(axis=1) / others.sum(axis=1)             # the part of them that would be at OTH without it
    return {"new": float(chosen.sum()), "places": (number[:, None] * others / everything[:, None]).sum(axis=0), "from OTH": float((chosen * at_oth).sum() / chosen.sum()),
            "districts": np.c_[number, chosen, (number - chosen) * at_oth, chosen * at_oth]}     # young people; choose the new programme; choose a related OTH programme; of the second: would be at OTH anyway


def old_model(people, places, pull, is_oth, new, strength, shortest) -> dict:
    """The same with the function of the earlier analyses (shortest distance fixed at 5 km), for check B."""
    h = huff(people, places[:, 0], places[:, 1], pull, is_oth, np.zeros(len(pull), bool), new, beta=strength)
    return {"new": h["new"], "places": h["sites"], "from OTH": h["a"]}


class Count:
    """Students new to OTH today for a set of programmes of one level."""

    def __init__(self) -> None:
        self.d, self.t, self.emb, self.cent = load_step2()
        self.inter = International()
        self.table = pool_tables(self.d, self.inter.smap, statistics(), 1.0)     # German beginners (bachelor) or German final exams (master), and the programmes, per official subject
        self.people = {lv: origins(o) for lv, o in ORIGINS.items()}
        self.subjects = self.d["subjects"].astype(str).map(lambda s: {self.inter.smap[map_label(x)] for x in s.split("; ")})
        assert (config()["capture"]["w_substitute"]["central"], BETA, TRANSITION) == (RULE.pull, RULE.strength, SECOND_RUN.to_master)

    def titled(self, pattern: str) -> np.ndarray:
        """Master programmes by title, without teacher training."""
        d = self.d
        teacher = d["title"].str.contains("Lehramt|Master of Education", case=False)
        return (d["level"].eq("master") & d["clean_title"].str.lower().str.contains(pattern, regex=True) & ~teacher).to_numpy()

    def kind(self, r: dict, s: Setting = RULE, model=distance_model) -> dict:
        """The numbers of one row of the_list()."""
        if r["kind"] in ADDED:
            return self.of(r["level"], [], self.titled(ADDED[r["kind"]][1]), s, model)
        return self.of(r["level"], [int(g) for g in r["groups"].split("; ")], None, s, model)

    def of(self, level: str, groups: list[int], members: np.ndarray | None, s: Setting, model) -> dict:
        d, at = self.d, self.d["level"].eq(level).to_numpy()
        if members is None:
            members, centre, radius = d["assigned_type"].isin(groups).to_numpy() & at, self.cent[groups], self.t["radius_90"].to_numpy()[groups]
        else:                                                              # a kind defined by title gets its own centre and radius
            own = self.emb[members & d["full_time"].to_numpy(bool)]
            centre = own.mean(axis=0, keepdims=True)
            centre = centre / np.linalg.norm(centre)
            radius = np.array([np.percentile(1 - own @ centre[0], 90)])
        dist, oth, taught = 1 - self.emb @ centre.T, d["is_oth"].to_numpy(bool), ~d["distance_only"].to_numpy(bool)
        similar = ~oth & taught & at & (members | (dist <= radius[None, :]).any(axis=1))

        # the OTH programmes of this level that count: the closest by text, and those with a main subject of the kind
        there = np.where(oth & at)[0]
        closest = np.zeros(len(d), bool)
        closest[there[np.argmin(dist[there].min(axis=1))]] = True
        share = self.subjects[members].explode().value_counts() / members.sum()
        main = set(share.index[share >= MAIN_SUBJECT])
        same = self.subjects.map(lambda x: bool(x & main)).to_numpy() & at
        count = closest if s.oth == "closest" else closest | (oth & same)

        comp, others = sites_of(d, similar), []
        if s.oth == "both sides":                                          # related programmes of the others, at places not counted yet
            o, known = sites_of(d, same & ~oth & ~similar & taught), set(zip(comp["institution"], comp["city"]))
            others = [o[np.array([x not in known for x in zip(o["institution"], o["city"])], dtype=bool)]]
        site = d.loc[count & d["lat"].notna().to_numpy(), ["lat", "lon"]] if s.oth == "each" else sites_of(d, count)
        places = pd.concat([x[["lat", "lon"]] for x in (comp, *others, site)]).to_numpy(float)
        n = np.arange(len(places))
        m = model(self.people[level], places, np.where(n < len(comp), 1.0, s.pull), n >= len(places) - len(site), [AMBERG, WEIDEN] if s.weiden and level == "bachelor" else [AMBERG], s.strength, s.shortest)

        bav = comp["state"].eq("Bayern").to_numpy()
        average = float(m["places"][:len(comp)][bav].mean()) if bav.any() else np.nan
        place = m["new"] / average if bav.any() else 1.0                    # nothing to compare with in Bavaria: an average place
        w = pool_weights(d[members], self.inter.smap)
        table = {(level, "BY"): self.table[(level, s.region)], (level, "DE"): self.table[(level, "DE")]}
        a, start = anchor_of(w, table, level), np.nan
        if level == "master":                                              # so far final exams per programme; only a part of them starts a master
            part, exams = start_a_master(s.to_master, s.stop), a["anchor"]
            assert not isinstance(part, pd.Series) or set(w) <= set(part.index)
            a = anchor_of(w, {k: (x.mul(part, fill_value=0.0), offers) for k, (x, offers) in table.items()}, level)
            start = 100 * a["anchor"] / exams
        german = a["anchor"]
        abroad = self.inter.of(w)["per programme in Germany"] * (self.inter.attraction["Amberg"] if s.campus else 1.0)
        keep, f = 1 - m["from OTH"], d[members & d["full_time"].to_numpy(bool)]
        return {"full-time programmes": len(f), "universities, full-time": f["institution"].nunique(), "OTH programmes in it": int((members & oth).sum()), "German per Bavarian programme": german, "start a master per 100 German exams": start,
                "similar places in Germany": len(comp), "similar places in Bavaria": int(bav.sum()), "young people for OTH": m["new"], "young people for an average similar place": average, "place factor": place,
                "international per programme": abroad, "would come to OTH anyway %": 100 * m["from OTH"], "closest OTH programme by text": d.loc[closest, "title"].iloc[0],
                "related OTH programmes": "; ".join(d.loc[count, "title"] + " (" + d.loc[count, "city"].str.split(r"[ ,]", regex=True).str[0] + ")"),
                "German new to OTH": german * place * keep, "international new to OTH": abroad * keep, "students new to OTH": (german * place + abroad) * keep,
                "thin data": bool(a["offers"] < 2 or bav.sum() <= 1), "districts": m.get("districts"),
                "others": comp[bav].assign(**{"young people": m["places"][:len(comp)][bav]})[["institution", "city", "young people"]].to_dict("records")}


def the_list() -> pd.DataFrame:
    """The 62 kinds with their groups and the marks of step 2."""
    k = pd.read_csv(RES / "step2_kinds.csv", keep_default_na=False)
    k = k[k["left at"] == ""].set_index(["kind", "level"])
    rows = []
    for r in pd.read_csv(HERE / "step3_list.csv", keep_default_na=False).to_dict("records"):
        parts = JOINED.get((r["kind"], r["level"]), [r["kind"]])
        if r["kind"] in ADDED:
            rows.append({**r, "change": "added", "groups": "", "EMI's field (AI mark)": ADDED[r["kind"]][0], "mixed": False})
            continue
        x = k.loc[[(p, r["level"]) for p in parts]]
        rows.append({**r, "change": "joined" if len(parts) > 1 else "", "groups": "; ".join(x["groups"]), "EMI's field (AI mark)": x["EMI's field (AI mark)"].iloc[0], "mixed": bool(x["reading R1"].eq("mixed").any())})
    out = pd.DataFrame(rows)
    used = {(p, lv) for (kd, lv) in zip(out["kind"], out["level"]) if kd not in ADDED for p in JOINED.get((kd, lv), [kd])}
    assert used == set(k.index) and len(out) == len(k) - 1 + 3
    return out


def official() -> dict:
    """OTH's official beginners per programme at the campus Amberg: German per bachelor programme, foreign per programme."""
    h = pd.read_csv(FIRST_YEARS, sep=";", dtype=str)
    h = h[(h["3_variable_attribute_label"] == "Insgesamt") & (h["4_variable_attribute_label"] == CAMPUS["Amberg"][0]) & (h["time"] == YEAR)].set_index("2_variable_attribute_label")["value"].astype(int)
    return h.to_dict()


def main() -> None:
    warnings.simplefilter("ignore")
    c, k = Count(), the_list()
    rows = k.to_dict("records")
    k = pd.concat([k, pd.DataFrame([c.kind(r) for r in rows]).drop(columns=["districts", "others"])], axis=1)
    total = k["students new to OTH"]
    number = lambda s, model=distance_model: np.array([c.kind(r, s, model)["students new to OTH"] for r in rows])
    old, second = (k[["kind", "level"]].merge(pd.read_csv(f), on=["kind", "level"], how="left", validate="1:1") for f in (FIRST / "step3_related.csv", SECOND / "step3_kinds.csv"))
    second = second["students new to OTH"]
    before = {"closest": "step 3", "related": "A related, one place per city", "each": "B related, each on its own", "both sides": "C related, both sides"}
    gap_a = max([float(np.abs(number(SECOND_RUN) - second).max()), *(float(np.abs(number(replace(FIRST_RUN, oth=o)) - old[col].to_numpy()).max()) for o, col in before.items())])
    gap_b = float(np.abs(number(RULE, old_model) - total).max())
    ba = k["level"].eq("bachelor").to_numpy()
    gap_c = float(np.abs(total - second)[ba].max())
    st, report = statistics(), pd.read_csv(SUBJECTS).dropna(subset=["exams"]).set_index("code")["exams"]
    st = st[(st["kind"] == "graduates") & (st["region"] == "BY") & (st["year"] == EXAM_YEAR)].groupby("code")["value"].sum()
    gap_g = int((st.reindex(report.index) - report).abs().max())

    k["first run"], k["second run"] = old["step 3"], second
    k["size"] = [next(word for low, word in WORDS if x >= low) for x in total]
    k["stays"] = total >= LIMIT
    o, stay = official(), k[k["stays"]]
    at = c.d["is_oth"] & c.d["city"].eq(CAMPUS["Amberg"][1])
    new, part = stay[stay["level"] == "bachelor"], 1 - stay["would come to OTH anyway %"] / 100
    size = {"German per bachelor programme, OTH": o["Deutsche"] / int((at & c.d["level"].eq("bachelor")).sum()), "German per bachelor programme, ours": float((new["German new to OTH"] / part[new.index]).median()),
            "international per programme, OTH": o["Ausländer"] / int(at.sum()), "international per programme, ours": float((stay["international new to OTH"] / part).median())}
    bachelors = k[k["level"] == "bachelor"]
    size["German per bachelor programme, ours, all bachelors that were counted"] = float((bachelors["German new to OTH"] / (1 - bachelors["would come to OTH anyway %"] / 100)).median())
    size |= {"German, factor": size["German per bachelor programme, ours"] / size["German per bachelor programme, OTH"], "international, factor": size["international per programme, ours"] / size["international per programme, OTH"]}
    lower = k["German new to OTH"] / TOO_HIGH + k["international new to OTH"]
    checks = {"A the settings of the first and the second run give their numbers": gap_a <= 0.001, "B the old function gives the same numbers": gap_b <= 0.001, "C no bachelor changes": gap_c <= 0.001 and int(ba.sum()) == 25,
              "D numbers above 0 and they add up": bool((k[["German new to OTH", "international new to OTH"]] > 0).all().all()) and len(k) == 62 == int(k["stays"].sum() + (~k["stays"]).sum()),
              "E realistic size": max(max(size[x], 1 / size[x]) for x in ("German, factor", "international, factor")) <= 2, "F no OTH programme in a changed kind": int(k.loc[k["change"] != "", "OTH programmes in it"].sum()) == 0,
              "G the two official sources have the same exams per subject": gap_g == 0}
    since = {}
    for run in ("first", "second"):
        was = k[f"{run} run"] >= LIMIT
        since |= {f"stay in the {run} run": int(was.sum()), f"leave since the {run} run": k.loc[was & ~k["stays"], "name"].tolist(), f"stay since the {run} run": k.loc[~was & k["stays"], "name"].tolist()}
    out = {"kinds": len(k), "stay": int(k["stays"].sum()), "leave": int((~k["stays"]).sum()), "stay by level": stay["level"].value_counts().to_dict(), "size": {w: int((k["size"] == w).sum()) for _, w in WORDS},
           **since,
           "stay and mixed": int(stay["mixed"].sum()), "stay and close to an OTH programme": int(stay["close to OTH programme (AI reading)"].ne("").sum()), "stay with thin data": int(stay["thin data"].sum()),
           "campus factor for international students": c.inter.attraction["Amberg"], "largest differences in the checks A, B, C": [round(x, 5) for x in (gap_a, gap_b, gap_c)], "official subjects compared in check G": len(report), "size check": {a: round(b, 2) for a, b in size.items()},
           f"stay if the German numbers are {TOO_HIGH} times too high": int((lower >= LIMIT).sum()), "these": k.loc[lower >= LIMIT, "name"].tolist(), "checks": {a: bool(b) for a, b in checks.items()}}
    num = k.select_dtypes("float").columns
    k[num] = k[num].round(3)
    k.sort_values("students new to OTH", ascending=False).to_csv(RES / "step3_kinds.csv", index=False, encoding="utf-8", lineterminator="\n")
    (RES / "step3.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
