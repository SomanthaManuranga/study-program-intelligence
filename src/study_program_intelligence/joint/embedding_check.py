"""Final analysis F1: the grouping of all offers again with a second language model (docs/criteria_final_analysis.md).

    python -m study_program_intelligence.joint.embedding_check group      # vectors, UMAP, HDBSCAN, 824-type procedure (about 40 minutes)
    python -m study_program_intelligence.joint.embedding_check compare    # kinds found again, new student numbers, missed programmes (also run by joint/final.py)

Same texts, settings and selection rule as analysis/funnel_types.py; only the model differs. The course comparison and the
job forecast do not depend on the grouping. Outputs: data/interim/final/ (vectors, groups), results/final/embedding_*.csv/json.
"""

from __future__ import annotations

import json
import sys
import warnings

import numpy as np
import pandas as pd

from ..analysis import funnel_types as T
from ..analysis.catchment import counties, haversine
from ..analysis.demand_split import load
from ..analysis.funnel_capture import NEW_SITE, ORIGINS, TRANSITION, anchor_of, huff, pool_tables, sites_of
from ..analysis.funnel_common import config
from ..analysis.funnel_demand import tables as demand_tables
from ..analysis.funnel_units import SERIES, SUBJECT_MAP, load_step2, pool_series, pool_weights, slope_pct
from ..analysis.options import origins
from .common import INTERIM, REPO
from .demand import CAP, HORIZON, LAST_STATS
from .route_a_total import OUT_T

SECOND = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
OUT, RES = INTERIM / "final", REPO / "results" / "final"
FOUND = 0.5                                   # F1: a kind is found again at Jaccard >= 0.5


def group() -> None:
    import umap
    from sentence_transformers import SentenceTransformer
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = config()["discovery"]
    d = pd.read_csv(T.OFFERS, low_memory=False, dtype={"programme_id": str})
    texts = sorted(d["text"].unique(), key=len)
    model = SentenceTransformer(SECOND)
    cut = sum(len(i) > model.max_seq_length for i in model.tokenizer(texts)["input_ids"])
    v = model.encode(texts, normalize_embeddings=True, batch_size=64, show_progress_bar=False)
    pos = {t: i for i, t in enumerate(texts)}
    emb = v[[pos[t] for t in d["text"]]].astype(np.float32)
    np.save(OUT / "embeddings2.npy", emb)
    print("vectors done; texts longer than the model reads:", cut, "of", len(texts), flush=True)
    emb = emb.astype(np.float64)
    fit = np.where(d["full_time"])[0]
    u = cfg["umap"]
    coords = [umap.UMAP(n_neighbors=u["n_neighbors"], n_components=u["n_components"], metric=u["metric"], min_dist=u["min_dist"], random_state=s).fit_transform(emb[fit]) for s in u["seeds"]]
    print("umap done", flush=True)
    grid, runs = T.grid_search(coords, cfg)
    pick = T.select(grid)
    mcs = int(pick["min_cluster_size"])
    ref, st = runs[(mcs, pick["method"])]
    good = sorted(c for c, s in st.items() if s >= cfg["stable_jaccard"])
    remap = {c: i for i, c in enumerate(good)}
    lab = np.full(len(d), -1)
    lab[fit] = [remap.get(int(r), -1) for r in ref]
    n_stable = len(remap)
    cutoff, _ = T.rare_cutoff(emb, lab)
    rare, mid, _ = T.rare_path(emb, d["institution"].to_numpy(), (lab < 0) & d["full_time"].to_numpy(), cutoff, mcs - 1, cfg["rare_path"]["min_institutions"])
    n_mid = int(mid.max() + 1)
    lab[mid >= 0] = mid[mid >= 0] + n_stable
    lab[rare >= 0] = rare[rare >= 0] + n_stable + n_mid
    g = T.centroids_and_assignment(emb, lab, n_stable, n_mid)
    ids = np.unique(lab[lab >= 0])
    np.save(OUT / "centroids2.npy", g["centroids"].astype(np.float32))
    pd.DataFrame({"programme_id": d["programme_id"], "type": lab, "assigned_type": g["assigned"]}).to_csv(OUT / "offer_types2.csv", index=False)
    pd.DataFrame({"type": ids, "radius_90": [g["radii"][90][int(c)] for c in ids]}).to_csv(OUT / "types2.csv", index=False)
    grid.to_csv(OUT / "grid2.csv", index=False)
    info = {"model": SECOND, "texts": len(texts), "texts longer than the model reads": int(cut), "offers grouped (full-time)": int(len(fit)), "offers in all": len(d),
            "setting": [mcs, str(pick["method"])], "types": int(len(ids)), "stable": n_stable, "mid-sized": n_mid, "rare": int(len(ids) - n_stable - n_mid)}
    (OUT / "group2.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps(info, indent=1))


class Students:
    """Students new to OTH for a set of offers: the steps of analysis/funnel_merge.py (pool, anchor, distance model) with
    international students and half the trend (joint/route_a_total.py, joint/simple.py)."""

    def __init__(self, d: pd.DataFrame, emb: np.ndarray, cent: np.ndarray, radius: np.ndarray, assigned: np.ndarray):
        self.d, self.assigned, self.radius = d, assigned, radius
        self.dist = 1 - emb @ cent.T
        self.smap = pd.read_csv(SUBJECT_MAP).set_index("label")["code"].to_dict()
        t = demand_tables()
        self.g, self.f = t[("BY", "German")], t[("BY", "foreign")]
        self.table = pool_tables(d, self.smap, load(), TRANSITION)
        self.pools = {lv: origins(o) for lv, o in ORIGINS.items()}
        self.w = config()["capture"]["w_substitute"]["central"]
        self.level, self.oth = d["level"].to_numpy(), d["is_oth"].to_numpy(bool)
        self.supply = ~self.oth & ~d["distance_only"].to_numpy(bool)

    def of(self, types: list[int], lv: str) -> dict:
        d, at = self.d, self.level == lv
        mine = np.isin(self.assigned, types) & at
        w = pool_weights(d[mine], self.smap)
        kind, y0, y1, last = SERIES[lv]
        G, Fo = pool_series(self.g.loc[kind], w), pool_series(self.f.loc[kind], w)
        ge, fo = float(G.get(last, np.nan)), float(Fo.get(last, np.nan))
        share = fo / (fo + ge) if np.isfinite(fo) and np.isfinite(ge) and 0 < fo + ge and ge > 0 else 0.0
        inside = at & (np.isin(self.assigned, types) | (self.dist[:, types] <= self.radius[types][None, :]).any(axis=1))
        comp = sites_of(d, self.supply & inside)
        own = self.oth & mine
        if not own.any():
            c = np.where(self.oth & at)[0]
            own = np.zeros(len(d), bool)
            own[c[np.argmin(self.dist[np.ix_(c, types)].min(axis=1))]] = True
        o = sites_of(d, own)
        flag = np.r_[np.zeros(len(comp), bool), np.ones(len(o), bool)]
        r = huff(self.pools[lv], np.r_[comp["lat"], o["lat"]], np.r_[comp["lon"], o["lon"]], np.where(flag, self.w, 1.0), flag, np.zeros(len(flag), bool), NEW_SITE[lv])
        bav = (comp["state"] == "Bayern").to_numpy()
        scale = r["new"] / float(r["sites"][:len(comp)][bav].mean()) if bav.any() else 1.0
        german = anchor_of(w, self.table, lv)["anchor"] * scale
        cap = lambda x: float(np.clip(x, -CAP, CAP)) if np.isfinite(x) else 0.0
        a, b, n = cap(slope_pct(G, y0, y1)), cap(slope_pct(Fo, y0, y1)), HORIZON - LAST_STATS
        keep = 1 - r["a"]
        inter = german / (1 - share) - german
        return {"offers": int(mine.sum()), "new students today": (german + inter) * keep,
                "new students 2032": (german * (1 + a / 200) ** n + inter * (1 + b / 200) ** n) * keep}


def compare() -> None:
    warnings.simplefilter("ignore")
    RES.mkdir(parents=True, exist_ok=True)
    d, t, emb, cent = load_step2()
    two = pd.read_csv(OUT / "offer_types2.csv", dtype={"programme_id": str})
    assert (two["programme_id"].to_numpy() == d["programme_id"].to_numpy()).all()
    a1, a2 = d["assigned_type"].to_numpy(), two["assigned_type"].to_numpy()
    first = Students(d, emb, cent, t["radius_90"].to_numpy(), a1)
    second = Students(d, np.load(OUT / "embeddings2.npy").astype(np.float64), np.load(OUT / "centroids2.npy").astype(np.float64), pd.read_csv(OUT / "types2.csv")["radius_90"].to_numpy(), a2)
    o = pd.read_csv(OUT_T / "order.csv").set_index(["candidate", "level"])
    main_ = pd.read_csv(RES / "ranking.csv")                              # of joint/final.py, which calls this step
    rows = []
    for r in main_.to_dict("records"):
        lv = r["level"]
        types = [int(x) for x in str(o.at[(r["candidate"], lv), "types"]).split("; ")]
        at = d["level"].to_numpy() == lv
        mine = np.isin(a1, types) & at
        counts = pd.Series(a2[mine & (a2 >= 0)]).value_counts()
        jac = {int(k): v / (mine.sum() + ((a2 == k) & at).sum() - v) for k, v in counts.items()}
        again = first.of(types, lv)
        best = max(jac, key=jac.get) if jac else -1
        new = second.of([best], lv) if jac else {"offers": 0, "new students 2032": np.nan}                     # no offer in any new group: not found again
        jac.setdefault(-1, 0.0)
        assert np.isclose(again["new students today"], r["new students today"], rtol=1e-6) and np.isclose(again["new students 2032"], r["new students 2032"], rtol=1e-6), r["programme"]
        titles = d.loc[(a2 == best) & at, "clean_title"].value_counts().index[:4]
        rows.append({"programme": r["programme"], "candidate": r["candidate"], "level": lv, "place": r["place"], "jaccard": jac[best], "found again": jac[best] >= FOUND, "offers": int(mine.sum()),
                     "offers in the new group": new["offers"], "titles in the new group": "; ".join(titles), "students 2032": r["new students 2032"], "students 2032, second model": new["new students 2032"],
                     "jobs to 2035 %": r["jobs to 2035 %"], "score": r["score"], "keeps the rules": r["keeps the rules"]})
    R = pd.DataFrame(rows)
    lo, hi = R["students 2032"].min(), R["students 2032"].max()
    jl, jh = R["jobs to 2035 %"].min(), R["jobs to 2035 %"].max()
    R["score, second model"] = 0.6 * (1 + 4 * (R["students 2032, second model"] - lo) / (hi - lo)) + 0.4 * (1 + 4 * (R["jobs to 2035 %"] - jl) / (jh - jl))
    R["place, second model"] = R["score, second model"].where(R["keeps the rules"]).rank(ascending=False, na_option="bottom")
    R.sort_values("place").to_csv(RES / "embedding_kinds.csv", index=False)

    smap = pd.read_csv(SUBJECT_MAP).set_index("label")["code"].to_dict()
    listed = np.zeros(len(d), bool)
    for (c, lv), x in o.iterrows():
        listed |= np.isin(a1, [int(k) for k in str(x["types"]).split("; ")]) & (d["level"].to_numpy() == lv)
    word = d["subjects"].astype(str).str.contains("nformatik|lektro|edien|omputer|omatisierung|echatronik|Data|ünstliche|Robotik|IT-|Software|Kommunikationstechnik", regex=True).to_numpy()
    miss = []
    for (k, lv), x in d.assign(a2=a2, listed=listed, word=word)[a2 >= 0].groupby(["a2", "level"]):
        if x["institution"].nunique() >= 2 and x["word"].mean() > 0.5 and x["listed"].mean() < 0.5 and not x["is_oth"].any():
            old = pd.Series(x["assigned_type"]).value_counts()
            miss.append({"new group": k, "level": lv, "offers": len(x), "titles": "; ".join(x["clean_title"].value_counts().index[:5]), "share in the 175 kinds": x["listed"].mean(),
                         "largest old kind": int(old.index[0]), "its share": old.iloc[0] / len(x),
                         "share in no old kind": float((x["assigned_type"] < 0).mean()), "students 2032": second.of([k], lv)["new students 2032"]})
    M = pd.DataFrame(miss).sort_values("offers", ascending=False)
    M.to_csv(RES / "embedding_missed.csv", index=False)
    info = json.loads((OUT / "group2.json").read_text(encoding="utf-8"))
    ok = R[R["keeps the rules"]].sort_values("place, second model")
    info |= {"kinds compared": len(R), "found again": int(R["found again"].sum()), "keep the rules": len(ok), "keep the rules and found again": int(ok["found again"].sum()),
             "order with the second model": ok["programme"].tolist(), "passed (IT-Sicherheit BA still first)": bool(ok["programme"].iloc[0] == "IT-Sicherheit BA"), "groups to read": len(M),
             "groups whose offers were mostly in no kind before": int((M["share in no old kind"] >= .5).sum()),
             "rank correlation of the student numbers": round(float(R[["students 2032", "students 2032, second model"]].corr("spearman").iloc[0, 1]), 3),
             "median ratio of the student numbers": round(float((R["students 2032, second model"] / R["students 2032"]).median()), 3),
             "programmes that keep the rules": ok[["programme", "jaccard", "students 2032", "students 2032, second model", "score", "score, second model"]].round(3).to_dict("records")}
    (RES / "embedding.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(info, indent=1, ensure_ascii=False))
    print(R.sort_values("place")[["place", "programme", "jaccard", "offers", "offers in the new group", "students 2032", "students 2032, second model", "score", "score, second model", "place, second model", "titles in the new group"]].head(14).round(2).to_string(max_colwidth=70))
    print(M.sort_values("offers", ascending=False).round(2).to_string(max_colwidth=130))


if __name__ == "__main__":
    {"group": group, "compare": compare}[sys.argv[1]]()
