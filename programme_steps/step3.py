"""Step 3: students new to OTH today, for the 62 kinds (programme_steps/RULES.md, section 8).

    python -m programme_steps.step3        # from the repository root; needs the project's data/ folder

One function counts every kind, so the added and the joined kinds are treated like the others. The 58 unchanged kinds are
compared with the numbers of the earlier version. Outputs in programme_steps/results/: step3.json, step3_kinds.csv.
"""

from __future__ import annotations

import json
import warnings

import numpy as np
import pandas as pd

from programme_decision.health import FIRST_YEARS, YEAR
from programme_decision.students import CAMPUS, International
from study_program_intelligence.analysis.demand_split import load as statistics
from study_program_intelligence.analysis.funnel_capture import NEW_SITE, ORIGINS, TRANSITION, anchor_of, huff, pool_tables, sites_of
from study_program_intelligence.analysis.funnel_common import config
from study_program_intelligence.analysis.funnel_units import load_step2, map_label, pool_weights
from study_program_intelligence.analysis.options import origins

from .step1 import HERE, RES

LIMIT, WORDS = 20.0, ((25.0, "clearly above"), (20.0, "just above"), (16.0, "just below"), (-np.inf, "clearly below"))
JOINED = {(160, "master"): [160, 226]}                                    # two kinds of step 2 that are one subject
ADDED = {1001: ("yes", r"^(?:technische informatik|computer engineering)\b|(?:/|fachrichtung )technische informatik"),
         1002: ("partly", r"\bbioinformati"), 1003: ("partly", r"kommunikationsdesign|visuelle kommunikation|communication design")}      # AI mark for EMI's field, title rule
MAIN_SUBJECT = 0.5                                                         # extra test: a subject that half of a kind's programmes have
TOO_HIGH = 1.6                                                             # German numbers against OTH's official average, earlier check H2


class Count:
    """Students new to OTH today for a set of programmes of one level."""

    def __init__(self) -> None:
        self.d, self.t, self.emb, self.cent = load_step2()
        self.inter = International()
        self.table = pool_tables(self.d, self.inter.smap, statistics(), TRANSITION)
        self.pools = {lv: origins(o) for lv, o in ORIGINS.items()}
        self.w = config()["capture"]["w_substitute"]["central"]
        self.subjects = self.d["subjects"].astype(str).map(lambda s: {self.inter.smap[map_label(x)] for x in s.split("; ")})

    def titled(self, pattern: str) -> np.ndarray:
        """Master programmes by title, without teacher training."""
        d = self.d
        teacher = d["title"].str.contains("Lehramt|Master of Education", case=False)
        return (d["level"].eq("master") & d["clean_title"].str.lower().str.contains(pattern, regex=True) & ~teacher).to_numpy()

    def of(self, level: str, groups: list[int], members: np.ndarray | None = None, version: str = "step 3") -> dict:
        """The numbers of one kind. version: "step 3" counts the closest OTH programme; "A", "B" and "C" are the extra test
        with all related OTH programmes (RULES.md, section 9)."""
        d, at = self.d, self.d["level"].eq(level).to_numpy()
        if members is None:
            members, centre, radius = d["assigned_type"].isin(groups).to_numpy() & at, self.cent[groups], self.t["radius_90"].to_numpy()[groups]
        else:                                                              # a kind defined by title gets its own centre and radius
            own = self.emb[members & d["full_time"].to_numpy(bool)]
            centre = own.mean(axis=0, keepdims=True)
            centre = centre / np.linalg.norm(centre)
            radius = np.array([np.percentile(1 - own @ centre[0], 90)])
        dist, oth = 1 - self.emb @ centre.T, d["is_oth"].to_numpy(bool)
        similar = ~oth & ~d["distance_only"].to_numpy(bool) & at & (members | (dist <= radius[None, :]).any(axis=1))
        there = np.where(oth & at)[0]                                       # the closest OTH programme of this level
        near = np.zeros(len(d), bool)
        near[there[np.argmin(dist[there].min(axis=1))]] = True
        comp, related, others = sites_of(d, similar), near, []
        if version != "step 3":
            share = self.subjects[members].explode().value_counts() / members.sum()
            main = set(share.index[share >= MAIN_SUBJECT])
            same = self.subjects.map(lambda s: bool(s & main)).to_numpy() & at
            related = near | (oth & same)
            if version == "C":                                              # related programmes of the others, at places not counted yet
                o = sites_of(d, same & ~oth & ~similar & ~d["distance_only"].to_numpy(bool))
                known = set(zip(comp["institution"], comp["city"]))
                others = [o[np.array([x not in known for x in zip(o["institution"], o["city"])], dtype=bool)]]
        site = d.loc[related & d["lat"].notna().to_numpy(), ["lat", "lon"]] if version == "B" else sites_of(d, related)
        places = pd.concat([x[["lat", "lon"]] for x in (comp, *others, site)])
        is_oth = np.arange(len(places)) >= len(places) - len(site)
        pull = np.where(np.arange(len(places)) < len(comp), 1.0, self.w)
        h = huff(self.pools[level], places["lat"].to_numpy(), places["lon"].to_numpy(), pull, is_oth, np.zeros(len(is_oth), bool), NEW_SITE[level])
        bav = comp["state"].eq("Bayern").to_numpy()
        place = h["new"] / h["sites"][:len(comp)][bav].mean() if bav.any() else 1.0
        w = pool_weights(d[members], self.inter.smap)
        a, i = anchor_of(w, self.table, level), self.inter.of(w)
        keep, abroad = 1 - h["a"], i["per programme in Germany"] * self.inter.attraction["Amberg"]
        f = d[members & d["full_time"].to_numpy(bool)]
        return {"full-time programmes": len(f), "universities, full-time": f["institution"].nunique(), "OTH programmes in it": int((members & oth).sum()), "German per Bavarian programme": a["anchor"], "place factor": place,
                "international per programme": abroad, "from the closest OTH programme %": 100 * h["a"], "closest OTH programme by text": d.loc[near, "title"].iloc[0],
                "German new to OTH": a["anchor"] * place * keep, "international new to OTH": abroad * keep, "students new to OTH": (a["anchor"] * place + abroad) * keep,
                "thin data": bool(a["offers"] < 2 or bav.sum() <= 1)} | ({} if version == "step 3" else {"related": "; ".join(d.loc[related, "title"] + " (" + d.loc[related, "city"].str.split(r"[ ,]", regex=True).str[0] + ")")})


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
    n = pd.DataFrame([c.of(r["level"], [int(g) for g in r["groups"].split("; ")] if r["groups"] else [], c.titled(ADDED[r["kind"]][1]) if r["kind"] in ADDED else None) for r in k.to_dict("records")])
    k = pd.concat([k, n], axis=1)
    s = k["students new to OTH"]
    k["size"] = [next(word for low, word in WORDS if x >= low) for x in s]
    k["stays"] = s >= LIMIT
    old = pd.read_csv(HERE.parent / "programme_decision" / "results" / "ranking.csv").set_index(["candidate", "level"])["students 2024"]
    same = k[k["change"] == ""]
    gap = max(abs(x - old[(kd, lv)]) for x, kd, lv in zip(same["students new to OTH"], same["kind"], same["level"]))
    o, stay = official(), k[k["stays"]]
    at = c.d["is_oth"] & c.d["city"].eq(CAMPUS["Amberg"][1])
    ba, part = stay[stay["level"] == "bachelor"], 1 - stay["from the closest OTH programme %"] / 100
    size = {"German per bachelor programme, OTH": o["Deutsche"] / int((at & c.d["level"].eq("bachelor")).sum()), "German per bachelor programme, ours": float((ba["German new to OTH"] / part[ba.index]).median()),
            "international per programme, OTH": o["Ausländer"] / int(at.sum()), "international per programme, ours": float((stay["international new to OTH"] / part).median())}
    size |= {"German, factor": size["German per bachelor programme, ours"] / size["German per bachelor programme, OTH"], "international, factor": size["international per programme, ours"] / size["international per programme, OTH"]}
    lower = k["German new to OTH"] / TOO_HIGH + k["international new to OTH"]
    checks = {"A same numbers as the earlier version": len(same) == 58 and gap <= 0.05, "B German and international above 0": bool((k[["German new to OTH", "international new to OTH"]] > 0).all().all()),
              "C the numbers add up": len(k) == 62 and int(k["stays"].sum() + (~k["stays"]).sum()) == 62, "D no OTH programme in a changed kind": int(k.loc[k["change"] != "", "OTH programmes in it"].sum()) == 0,
              "E realistic size": max(max(size[x], 1 / size[x]) for x in ("German, factor", "international, factor")) <= 2}
    out = {"kinds": len(k), "stay": int(k["stays"].sum()), "leave": int((~k["stays"]).sum()), "stay by level": stay["level"].value_counts().to_dict(), "size": {w: int((k["size"] == w).sum()) for _, w in WORDS},
           "stay and mixed": int(stay["mixed"].sum()), "stay and close to an OTH programme": int(stay["close to OTH programme (AI reading)"].ne("").sum()), "stay with thin data": int(stay["thin data"].sum()),
           "campus factor for international students": c.inter.attraction["Amberg"], "largest difference to the earlier version": round(gap, 4), "size check": {a: round(b, 2) for a, b in size.items()},
           f"stay if the German numbers are {TOO_HIGH} times too high": int((lower >= LIMIT).sum()), "these": k.loc[lower >= LIMIT, "name"].tolist(), "checks": {a: bool(b) for a, b in checks.items()}}
    num = k.select_dtypes("float").columns
    k[num] = k[num].round(3)
    k.sort_values("students new to OTH", ascending=False).to_csv(RES / "step3_kinds.csv", index=False, encoding="utf-8", lineterminator="\n")
    (RES / "step3.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
