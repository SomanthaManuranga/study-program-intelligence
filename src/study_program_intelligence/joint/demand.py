"""J1, J3, J5: full-time offers, class size with international students, northern Germany (docs/criteria_joint.md).

    python -m study_program_intelligence.joint.demand            # after joint.walk

For every candidate of the joint set:
- J1: its full-time offers in Germany and within 150 km, with and without the offers that are part-time by study model.
- J3: first-years = German first-years + international first-years. German first-years come from the funnel's
  distance model where the funnel has the candidate (also beyond its first 20), otherwise from the cross-check's
  size per Bavarian programme (flagged as a different measure). International first-years = German x f / (1 - f) x k:
  f = foreign share of first-years of the candidate's subjects in Bavaria in the last year, k = (foreign students per
  German student at OTH's Amberg campus, where EMI is) / (the same at all Bavarian state universities of applied
  sciences), capped at 1 for the central value (the rule's range ends at k = 1); the measured k is the high value.
- J5: first-years per full-time bachelor offer in EMI's subjects by Land and region; for rare candidates (at most 5
  full-time offers in Germany at the level) the Germany-wide first-years per offer of its subject.
Outputs: data/interim/joint/demand.csv, north_laender.csv, north_subjects.csv, demand.json.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from ..crosscheck import steps as S
from ..crosscheck.common import RAW, destatis_match, load_universe, subjects_of
from .common import INTERIM, LEVELS, LONG, OUT, PART_TIME, write_json
from .walk import MIN_OFFERS, NAME_HALF, OFFERS, route_b

CANDIDATES4 = INTERIM / "funnel4_candidates.csv"
CAPTURE, DEMAND4 = INTERIM / "funnel2_capture.csv", INTERIM / "funnel2_demand.csv"
UNIT_SHARE = 0.25
HS = RAW / "destatis" / "21311-0002_HS.csv"
HS_YEAR, LAST = "2024-10P6M", 2024
RARE = 5
EMI_CAMPUS = "Ostbayerische TH Amberg-Weiden in Amberg (FH)"
OTH_ALL = ("Ostbayerische TH Amberg-Weiden in Amberg (FH)", "Ostbayerische TH Amberg-Weiden in Weiden (FH)")
BAVARIAN_HAW = ("Ansbach", "Weihenstephan-Triesdorf", "Coburg", "Wissenschaften Hof", "Kempten", "Landshut", "Wissenschaften München (FH)", "Neu-Ulm", "Amberg-Weiden",
                "Technische Hochschule Regensburg", "TH Aschaffenburg", "TH Augsburg", "TH Deggendorf", "TH Nürnberg", "TH Rosenheim", "TH Würzburg-Schweinfurt", "Technische H Ingolstadt")
REGIONS = {"north": ("Schleswig-Holstein", "Hamburg", "Bremen", "Niedersachsen", "Mecklenburg-Vorpommern"), "south": ("Bayern", "Baden-Württemberg"),
           "east": ("Berlin", "Brandenburg", "Sachsen", "Sachsen-Anhalt", "Thüringen"), "west": ("Nordrhein-Westfalen", "Hessen", "Rheinland-Pfalz", "Saarland")}


def k_factor() -> dict:
    d = pd.read_csv(HS, sep=";", dtype=str)
    d = d[(d["time"] == HS_YEAR) & (d["3_variable_attribute_label"] == "Insgesamt")]
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    p = d.pivot_table(index="4_variable_attribute_label", columns="2_variable_attribute_label", values="value", aggfunc="first").fillna(0)
    ratio = lambda t: float(t["Ausländer"].sum() / t["Deutsche"].sum())
    haw = p[p.index.map(lambda s: any(n in s for n in BAVARIAN_HAW) and "(FH)" in s and "Priv" not in s and "IU Int" not in s and "Kath" not in s and "Evang" not in s)]
    amberg, oth, by = ratio(p.loc[[EMI_CAMPUS]]), ratio(p.loc[list(OTH_ALL)]), ratio(haw)
    return {"year": HS_YEAR[:4], "foreign per German student, OTH Amberg campus": amberg, "foreign per German student, OTH both campuses": oth,
            "foreign per German student, Bavarian state universities of applied sciences": by, "sites counted": int(len(haw)),
            "k measured (Amberg campus)": amberg / by, "k measured (both campuses)": oth / by, "k central (capped at 1)": min(amberg / by, 1.0)}


def unit_match(subject: str, level: str, d: pd.DataFrame) -> tuple[int, float, int] | None:
    """J3 as amended (docs/joint_notes.md, N8): the funnel unit (type x level) with the most full-time offers that carry
    the subject; at least 3 such offers and at least a quarter of the unit's offers. Returns (type, share, offers)."""
    a = d[d["level"] == level]
    best = None
    for t, g in a.groupby("assigned_type"):
        if t < 0:
            continue
        n = int(g["subj"].map(lambda xs: subject in xs).sum())
        if n >= MIN_OFFERS and n / len(g) >= UNIT_SHARE and (best is None or (n, n / len(g)) > (best[2], best[1])):
            best = (int(t), n / len(g), n)
    return best


def offers_of(u: pd.DataFrame, subject: str, level: str) -> pd.DataFrame:
    return u[(u["level"] == level) & u["subj"].map(lambda xs: subject in xs) & ~u["is_oth"].astype(bool)]


def demand(w: pd.DataFrame | None = None) -> tuple[pd.DataFrame, dict]:
    if w is None:
        w = pd.read_csv(OUT / "walk.csv", keep_default_na=False)
    w = w[w["status"] == "checked"].astype({"a candidate": str})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        b = route_b().set_index("kind")
    c = pd.read_csv(CANDIDATES4).set_index(["candidate", "level"])
    cap = pd.read_csv(CAPTURE).set_index(["type", "level"])
    dm = pd.read_csv(DEMAND4).set_index(["type", "level"])
    du = pd.read_csv(OFFERS, low_memory=False, dtype={"programme_id": str})
    du = du[du["full_time"].astype(bool)]
    du["subj"] = du["subjects"].map(subjects_of)
    k = k_factor()
    u = load_universe()
    u["part"] = u["study_models"].fillna("").str.contains(PART_TIME)
    lo_ratio, hi_ratio = float((c["gross low"] / c["gross central"]).median()), float((c["gross high"] / c["gross central"]).median())
    d = pd.read_csv(OFFERS, low_memory=False, dtype={"programme_id": str})
    rows = []
    for r in w.to_dict("records"):
        key, lv = r["key"], r["level"]
        cand = int(r["a candidate"]) if str(r["a candidate"]).strip() else None
        um = unit_match(b.at[key, "subject"], LONG[lv], du) if cand is None and key in b.index else None
        rec = {"key": key, "level": lv, "funnel candidate": cand if cand is not None else "", "funnel unit": f"type {um[0]} ({um[2]} offers, {um[1]:.0%} carry the subject)" if um else ""}
        if um is not None:
            x, f = cap.loc[(um[0], LONG[lv])], dm.loc[(um[0], LONG[lv])]
            rec.update({"class size from": "funnel model (unit carrying the subject" + (", weak match" if um[1] <= NAME_HALF else "") + ")",
                        "German first-years": float(x["gross central"]), "German low": float(x["gross low"]), "German high": float(x["gross high"]),
                        "share from OTH": float(x["share from OTH (central)"]), "foreign share in Bavaria": float(f["foreign share last BY"]), "trend German %/yr": float(f["trend German BY %/yr"])})
        if cand is not None:
            x = c.loc[(cand, LONG[lv])]
            rec.update({"class size from": "funnel model" if str(r["a candidate"]).strip() else "funnel model (same programme beyond its first 20)",
                        "German first-years": float(x["gross central"]), "German low": float(x["gross low"]), "German high": float(x["gross high"]),
                        "share from OTH": float(x["share from OTH (central)"]), "foreign share in Bavaria": float(x["foreign share"]), "trend German %/yr": float(x["trend"]),
                        "jobs within 100 km": float(x["ads"]), "similar offers within 150 km (funnel, not validated)": float(x["similar_150"])})
            types = [int(t) for t in str(x["types"]).split("; ")]
            a = d[d["assigned_type"].isin(types) & (d["level"] == LONG[lv]) & d["full_time"].astype(bool) & ~d["is_oth"].astype(bool)]
            pt = a["study_models"].fillna("").str.contains(PART_TIME)
            rec.update({"full-time offers in Germany": int(len(a)), "of them part-time by study model": int(pt.sum()),
                        "offers within 150 km": int((a["km_oth"] <= 150).sum()), "within 150 km without part-time": int(((a["km_oth"] <= 150) & ~pt).sum())})
        if key in b.index:
            y = b.loc[key]
            a = offers_of(u, y["subject"], lv)
            if cand is None:
                g = float(y["size_per_programme"]) * float(y["pool_german"]) / float(y["pool"])
                if um is None:                                   # no funnel unit: the cross-check measure, scaled to the funnel model's level (N8)
                    rec.update({"class size from": "cross-check measure, scaled to the funnel model", "cross-check measure unscaled": g, "German first-years": g, "German low": g * lo_ratio,
                                "German high": g * hi_ratio, "share from OTH": 1 - float(y["new_to_oth"]) / float(y["size_per_programme"]),
                                "foreign share in Bavaria": 1 - float(y["pool_german"]) / float(y["pool"]), "trend German %/yr": 100 * float(y["trend_german"])})
                rec.update({"jobs within 100 km": float(y["jobs_100km"]) if pd.notna(y["jobs_100km"]) else np.nan,
                            "full-time offers in Germany": int(len(a)), "of them part-time by study model": int(a["part"].sum()),
                            "offers within 150 km": int((a["km_oth"] <= 150).sum()), "within 150 km without part-time": int(((a["km_oth"] <= 150) & ~a["part"]).sum())})
            rec["cross-check measure (German, per Bavarian programme)"] = float(y["size_per_programme"]) * float(y["pool_german"]) / float(y["pool"])
            rec.update({"cross-check: size per Bavarian programme": float(y["size_per_programme"]), "cross-check: same-subject offers within 150 km": int(y["within_150km"]),
                        "cross-check: jobs within 100 km": float(y["jobs_100km"]) if pd.notna(y["jobs_100km"]) else np.nan,
                        "south gap (offers per first-year, rest of Germany / south)": float(y["south_gap"]) if pd.notna(y["south_gap"]) else np.nan,
                        "cross-check: trend German %/yr": 100 * float(y["trend_german"]) if pd.notna(y["trend_german"]) else np.nan,
                        "cross-check: trend foreign %/yr": 100 * float(y["trend_foreign"]) if pd.notna(y["trend_foreign"]) else np.nan})
        rows.append(rec)
    rows = scale(rows)
    out = []
    for rec in rows:
        f = rec["foreign share in Bavaria"]
        base = rec["German first-years"] * f / (1 - f) if np.isfinite(f) and f < 1 else 0.0
        rec.update({"international first-years": base * k["k central (capped at 1)"], "international low": 0.0, "international high": rec["German high"] * f / (1 - f) * k["k measured (Amberg campus)"] if np.isfinite(f) and f < 1 else 0.0})
        rec["first-years"] = rec["German first-years"] + rec["international first-years"]
        rec["first-years low"], rec["first-years high"] = rec["German low"], rec["German high"] + rec["international high"]
        rec["new to OTH"] = rec["first-years"] * (1 - rec["share from OTH"])
        rec["new to OTH, German only"] = rec["German first-years"] * (1 - rec["share from OTH"])
        rec["rare (at most 5 full-time offers)"] = bool(rec["full-time offers in Germany"] - rec["of them part-time by study model"] <= RARE)
        out.append(rec)
    return pd.DataFrame(out), k


def scale(rows: list[dict]) -> list[dict]:
    """N8: the cross-check measure is about twice the funnel model for the same programme; where only the cross-check
    measure exists it is scaled by the median ratio (funnel model / cross-check measure) of the candidates of the same
    level that have both."""
    for lv in ("BA", "MA"):
        both = [r["German first-years"] / r["cross-check measure (German, per Bavarian programme)"] for r in rows
                if r["level"] == lv and r.get("cross-check measure (German, per Bavarian programme)") and not str(r["class size from"]).startswith("cross-check")]
        ratio = float(np.median(both)) if both else 1.0
        for r in rows:
            if r["level"] == lv and str(r["class size from"]).startswith("cross-check"):
                r["scale ratio"] = ratio
                for c in ("German first-years", "German low", "German high"):
                    r[c] *= ratio
    return rows


HORIZON, LAST_STATS, CAP = 2032, 2024, 10.0


def horizon(dem: pd.DataFrame) -> pd.DataFrame:
    """C4 (rules version 2): first-years new to OTH at the 2032 horizon. German first-years grow by the German trend of the
    candidate's subjects in Bavaria (the funnel's slope; low and high from its alternative windows), international
    first-years by the foreign trend (low: no growth). Trends are capped at +-10 % a year (weak evidence, short series).
    The funnel unit gives the trend: a route-A candidate its own, a cross-check kind the unit carrying its subject;
    without a unit the cross-check's 2019-2024 growth rates (German range +-50 %)."""
    c4 = pd.read_csv(CANDIDATES4).set_index(["candidate", "level"])
    dm = pd.read_csv(DEMAND4).set_index(["type", "level"])
    by_type = {}
    for (cand, lv), r in c4.iterrows():
        for t in str(r["types"]).split("; "):
            by_type.setdefault((int(t), lv), (cand, lv))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        b = route_b().set_index("kind")
    cap = lambda x: float(np.clip(x, -CAP, CAP)) if pd.notna(x) else np.nan
    out = []
    for r in dem.to_dict("records"):
        lv = LONG[r["level"]]
        cand = int(r["funnel candidate"]) if str(r["funnel candidate"]).strip() not in ("", "nan") else None
        unit = int(str(r.get("funnel unit", "")).split()[1]) if str(r.get("funnel unit", "")).startswith("type ") else None
        if cand is None and unit is not None and (unit, lv) in by_type:
            cand = by_type[(unit, lv)][0]
        if cand is not None:
            x = c4.loc[(cand, lv)]
            g, glo, ghi = x["trend"], x["trend low"], x["trend high"]
            t0 = int(str(x["types"]).split("; ")[0])
            f = dm.at[(t0, lv), "trend foreign BY %/yr"] if (t0, lv) in dm.index else np.nan
            src = "funnel candidate"
        elif unit is not None and (unit, lv) in dm.index:
            g = dm.at[(unit, lv), "trend German BY %/yr"]
            glo, ghi, f, src = g * 1.5 if g < 0 else g * 0.5, g * 0.5 if g < 0 else g * 1.5, dm.at[(unit, lv), "trend foreign BY %/yr"], "funnel unit"
        else:
            y = b.loc[r["key"]]
            g, f = 100 * y["trend_german"], 100 * y["trend_foreign"]
            (glo, ghi), src = ((g * 1.5, g * 0.5) if g < 0 else (g * 0.5, g * 1.5)), "cross-check growth rate"
        g_raw, f_raw = float(g), float(f) if pd.notna(f) else 0.0
        g, glo, ghi, f = cap(g), cap(min(glo, ghi)), cap(max(glo, ghi)), cap(f)
        f = 0.0 if not np.isfinite(f) else f
        n = HORIZON - LAST_STATS
        grow = lambda v, t: v * (1 + t / 100) ** n if np.isfinite(t) else v
        G, I, keep = r["German first-years"], r["international first-years"], 1 - r["share from OTH"]
        c5 = lambda x: float(np.clip(x, -5.0, 5.0))
        extra = {"German trend uncapped %/yr": g_raw, "foreign trend uncapped %/yr": f_raw,
                 "new to OTH 2032, German only": grow(G, g) * keep,                                   # review fix: German students grow by the German trend only
                 "new to OTH 2032, cap 5": (grow(G, c5(g_raw)) + grow(I, c5(f_raw))) * keep,
                 "new to OTH 2032, no cap": (grow(G, g_raw) + grow(I, f_raw)) * keep}
        out.append({**r, "trend source": src, "German trend %/yr": g, "German trend low": glo, "German trend high": ghi, "foreign trend %/yr": f,
                    "first-years 2032": grow(G, g) + grow(I, f), "first-years 2032 low": grow(G, glo) + I, "first-years 2032 high": grow(G, ghi) + grow(I, max(f, 0.0)),
                    "new to OTH 2032": (grow(G, g) + grow(I, f)) * keep, "new to OTH 2032 low": (grow(G, glo) + I) * keep,
                    "new to OTH 2032 high": (grow(G, ghi) + grow(I, max(f, 0.0))) * keep,
                    "new to OTH 2032, half trend": (grow(G, g / 2) + grow(I, f / 2)) * keep, **extra})
    return pd.DataFrame(out)


def laender() -> pd.DataFrame:
    """One table of first-years by Destatis subject, Land, year and nationality (all 16 Laender)."""
    frames = []
    for code, land in S.STATES.items():
        p = RAW / "destatis" / f"21311-0015_{code}.csv"
        if p.exists():
            frames.append(S.destatis_series(p, "first").assign(land=land))
    return pd.concat(frames, ignore_index=True)


def north(dem: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        b = route_b()
    fy = laender()
    labels = sorted(fy["fach"].unique())
    u = load_universe(exclude_part_time=True)
    u = u[u["level"] == "BA"]
    ex = u.explode("subj").dropna(subset=["subj"])
    ex["fach"] = ex["subj"].map(lambda s: destatis_match(s, labels)[0])
    emi = sorted({destatis_match(s, labels)[0] for s in b["subject"]} - {None})          # the Destatis subjects of the EMI-fit kinds
    region_of = {l: r for r, ls in REGIONS.items() for l in ls}
    y = fy[fy["fach"].isin(emi)]
    by_land = []
    for land in sorted(region_of):
        now, then = y[(y["land"] == land) & (y["year"] == LAST)], y[(y["land"] == land) & (y["year"] == 2019)]
        offers = ex[(ex["state"] == land) & ex["fach"].isin(emi)]["programme_id"].nunique()
        tot, ger, forg = float(now["Insgesamt"].sum()), float(now["Deutsche"].sum()), float(now["Ausländer"].sum())
        by_land.append({"Land": land, "region": region_of[land], "first-years 2024": tot, "German": ger, "foreign": forg, "foreign share": forg / tot if tot else np.nan,
                        "full-time bachelor offers": int(offers), "first-years per offer": tot / offers if offers else np.nan, "German first-years per offer": ger / offers if offers else np.nan,
                        "change of German first-years 2019-2024 %": 100 * (ger / float(then["Deutsche"].sum()) - 1) if float(then["Deutsche"].sum()) else np.nan,
                        "change of foreign first-years 2019-2024 %": 100 * (forg / float(then["Ausländer"].sum()) - 1) if float(then["Ausländer"].sum()) else np.nan})
    L = pd.DataFrame(by_land)
    agg = L.groupby("region")[["first-years 2024", "German", "foreign", "full-time bachelor offers"]].sum()
    agg["first-years per offer"] = agg["first-years 2024"] / agg["full-time bachelor offers"]
    agg["German first-years per offer"] = agg["German"] / agg["full-time bachelor offers"]
    agg["foreign share"] = agg["foreign"] / agg["first-years 2024"]
    for reg, ls in REGIONS.items():
        then = y[y["land"].isin(ls) & (y["year"] == 2019)]
        agg.loc[reg, "change of German first-years 2019-2024 %"] = 100 * (agg.at[reg, "German"] / float(then["Deutsche"].sum()) - 1)
        agg.loc[reg, "change of foreign first-years 2019-2024 %"] = 100 * (agg.at[reg, "foreign"] / float(then["Ausländer"].sum()) - 1)
    # by subject: north against south
    subj = []
    for f in emi:
        rec = {"Destatis subject": f}
        for reg in ("north", "south"):
            ls = REGIONS[reg]
            now = y[(y["fach"] == f) & y["land"].isin(ls) & (y["year"] == LAST)]
            offers = ex[ex["state"].isin(ls) & (ex["fach"] == f)]["programme_id"].nunique()
            rec.update({f"{reg}: first-years": float(now["Insgesamt"].sum()), f"{reg}: offers": int(offers), f"{reg}: first-years per offer": float(now["Insgesamt"].sum()) / offers if offers else np.nan,
                        f"{reg}: foreign share": float(now["Ausländer"].sum()) / float(now["Insgesamt"].sum()) if float(now["Insgesamt"].sum()) else np.nan})
        subj.append(rec)
    Sj = pd.DataFrame(subj)
    # rare candidates: Germany-wide first-years per offer of the subject (J5, a sensitivity)
    rare = {}
    for r in dem[dem["rare (at most 5 full-time offers)"]].to_dict("records"):
        name = r["key"].rsplit(" | ", 1)[0]
        f = destatis_match(name, labels)[0]
        if f is None or r["level"] != "BA":
            rare[r["key"]] = "no Destatis subject of its own or a master: not computed"
            continue
        n = ex[ex["fach"] == f]["programme_id"].nunique()
        rare[r["key"]] = {"Destatis subject": f, "first-years in Germany 2024": float(fy[(fy["fach"] == f) & (fy["year"] == LAST)]["Insgesamt"].sum()), "full-time bachelor offers in Germany of that subject": int(n)}
    return L, Sj, {"EMI subjects (Destatis)": emi, "regions": agg.round(3).reset_index().to_dict("records"), "rare candidates": rare}


def main() -> None:
    dem, k = demand()
    dem = horizon(dem)
    dem.to_csv(OUT / "demand.csv", index=False)
    L, Sj, res = north(dem)
    L.to_csv(OUT / "north_laender.csv", index=False)
    Sj.to_csv(OUT / "north_subjects.csv", index=False)
    u = load_universe()
    pt = u["study_models"].fillna("").str.contains(PART_TIME)
    out = {"k": k, "full-time bachelor and master offers in Germany (teacher training removed)": int(len(u)), "of them part-time by study model": int(pt.sum()),
           "share part-time by study model": float(pt.mean()), "north": res}
    write_json(OUT / "demand.json", out)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 44)
    pd.set_option("display.max_columns", 40)
    print(dem[["key", "class size from", "German first-years", "foreign share in Bavaria", "international first-years", "first-years", "share from OTH", "new to OTH",
               "full-time offers in Germany", "of them part-time by study model", "offers within 150 km", "within 150 km without part-time"]].round(2).to_string())
    print({a: (round(v, 3) if isinstance(v, float) else v) for a, v in k.items()})
    print(pd.DataFrame(res["regions"]).to_string())
    print(L.round(2).to_string())
    print(Sj.round(2).to_string())
    print(res["rare candidates"])


if __name__ == "__main__":
    main()
