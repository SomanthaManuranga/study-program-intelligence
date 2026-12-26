"""Students new to OTH, German and international estimated separately (programme_decision/RULES.md, section 3)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from study_program_intelligence.analysis.demand_split import load
from study_program_intelligence.analysis.funnel_capture import TRANSITION, pool_tables
from study_program_intelligence.analysis.funnel_demand import tables as demand_tables
from study_program_intelligence.analysis.funnel_units import OFFER_TYPES, SUBJECT_MAP, pool_series, pool_weights, slope_pct
from study_program_intelligence.joint import final
from study_program_intelligence.joint.demand import CAP, HORIZON, HS, HS_YEAR, LAST_STATS
from study_program_intelligence.joint.route_a_total import OUT_T

YEARS = HORIZON - LAST_STATS                          # 2024 to 2032
CAMPUS = {"Amberg": ("Ostbayerische TH Amberg-Weiden in Amberg (FH)", "Amberg, Oberpfalz"),
          "Weiden": ("Ostbayerische TH Amberg-Weiden in Weiden (FH)", "Weiden in der Oberpfalz")}


def attraction(offers: pd.DataFrame) -> dict:
    """Foreign students per programme at an OTH campus over foreign students per programme in Germany (all study forms)."""
    h = pd.read_csv(HS, sep=";", dtype=str)
    h = h[(h["time"] == HS_YEAR) & (h["3_variable_attribute_label"] == "Insgesamt") & (h["2_variable_attribute_label"] == "Ausländer")]
    foreign = pd.to_numeric(h["value"], errors="coerce").fillna(0).groupby(h["4_variable_attribute_label"]).sum()
    out = {"foreign students in Germany": int(foreign.sum()), "programmes in Germany": len(offers), "per programme in Germany": foreign.sum() / len(offers)}
    for name, (campus, city) in CAMPUS.items():
        n = int((offers["is_oth"] & offers["city"].eq(city)).sum())
        out |= {f"foreign students {name}": int(foreign[campus]), f"programmes {name}": n, name: foreign[campus] / n / out["per programme in Germany"]}
    return out


class International:
    """First-years from abroad of a subject pool in all of Germany per programme of that pool, times OTH's attraction."""

    def __init__(self) -> None:
        self.offers = pd.read_csv(OFFER_TYPES, low_memory=False, dtype={"programme_id": str})
        self.smap = pd.read_csv(SUBJECT_MAP).set_index("label")["code"].to_dict()
        self.first = demand_tables()[("DE", "foreign")].loc["first-years"]
        t = pool_tables(self.offers, self.smap, load(), TRANSITION)
        self.supply = t[("bachelor", "DE")][1].add(t[("master", "DE")][1], fill_value=0.0)
        self.attraction = attraction(self.offers)

    def weights(self, types: list[int], level: str) -> dict:
        return pool_weights(self.offers[self.offers["assigned_type"].isin(types) & self.offers["level"].eq(level)], self.smap)

    def of(self, w: dict) -> dict:
        y = pool_series(self.first, w)
        programmes = sum(v * float(self.supply.get(c, 0.0)) for c, v in w.items())
        t = slope_pct(y, 2019, LAST_STATS)
        per = float(y[LAST_STATS]) / programmes
        return {"per programme in Germany": per, "trend": float(np.clip(t, -CAP, CAP)) if np.isfinite(t) else 0.0}


def grow(x, trend, share):
    return x * (1 + share * trend / 100) ** YEARS


def students() -> tuple[pd.DataFrame, dict]:
    """One row per kind: German (G, g) and international (I, i) students new to OTH in 2024 and their yearly trends; the
    international numbers of the last analysis (I_old, i_old)."""
    d = final.order().reset_index(drop=True)
    p = final.parts(d)
    o = pd.read_csv(OUT_T / "order.csv", float_precision="round_trip").set_index(["candidate", "level"])
    inter = International()
    rows = []
    for r in d.to_dict("records"):
        k = o.loc[(r["candidate"], r["level"])]
        x = inter.of(inter.weights([int(t) for t in str(k["types"]).split("; ")], r["level"]))
        keep = 1 - k["share from OTH (central)"]
        rows.append({"I": x["per programme in Germany"] * inter.attraction["Amberg"] * keep, "i": x["trend"], "international first-years per programme in Germany": x["per programme in Germany"], "share new to OTH": keep})
    d = pd.concat([d[["candidate", "level", "name", "jobs to 2035 %", "new students 2032"]].rename(columns={"jobs to 2035 %": "old job growth", "new students 2032": "old students 2032"}),
                   pd.DataFrame({"G": p["G"], "g": p["g"], "I_old": p["I"], "i_old": p["i"]}), pd.DataFrame(rows)], axis=1)
    return d, inter.attraction


def settings(d: pd.DataFrame, att: dict) -> dict[str, np.ndarray]:
    """Students new to OTH in 2032 under every student setting of test 2."""
    g = lambda s: grow(d["G"], d["g"], s).to_numpy()
    i = lambda s: grow(d["I"], d["i"], s).to_numpy()
    return {"main": g(.5) + i(.5), "no trend": g(0.) + i(0.), "full trend": g(1.) + i(1.), "German students only": g(.5), "half of the internationals": g(.5) + i(.5) / 2,
            "internationals as in Weiden": g(.5) + i(.5) * att["Weiden"] / att["Amberg"], "internationals as in the last analysis": g(.5) + grow(d["I_old"], d["i_old"], .5).to_numpy()}
