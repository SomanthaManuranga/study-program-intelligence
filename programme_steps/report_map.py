"""Map of all programmes and sample calculations of rounds 1 and 2 for the written report (about three minutes).

    python -m programme_steps.report_map      # from the repository root; needs the project's data/ folder

Repeats round 1 of the grouping with the saved rules, checks that the same stable groups come out, and writes
Report/AI_Project_Report/figures/programme_map.png and, in programme_steps/results/, report_round1.json and
report_round2.json (every join of the group Embedded Systems in round 2 and the first programme that stays out).
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .step1 import INTERIM, RES
from .report import OUT

EXAMPLE_GROUP = 223                     # IT-Sicherheit
ORANGE = 235                            # Embedded Systems
# group -> (name, place of the label in points)
WHOLE = {ORANGE: ("Embedded Systems", (-46, 36)), 223: ("IT-Sicherheit", (-76, -14)), 99: ("Soziale Arbeit", (8, 6)), 22: ("Architektur", (-45, -18)), 0: ("Hebammenkunde", (-82, 10)), 275: ("Psychologie", (8, 6))}
NEAR = {ORANGE: ("Embedded Systems", (-88, -20)), 331: ("Elektrotechnik", (14, 8)), 207: ("Fahrzeugtechnik", (10, -4)), 221: ("Robotik", (8, 6)), 223: ("IT-Sicherheit", (-76, -16))}


def round_one(emb: np.ndarray, types: np.ndarray, stable: set[int], rules: dict, method: str = "eom", size: int = 10) -> dict:
    """Round 1 again: the number of groups, and the ten repeats of the stability test for the example group."""
    import umap
    from study_program_intelligence.analysis.funnel_types import fit_hdbscan
    u, boot, ms = rules["umap"], rules["bootstrap"], rules["hdbscan_grid"]["min_samples"]
    coords = [umap.UMAP(n_neighbors=u["n_neighbors"], n_components=u["n_components"], metric=u["metric"], min_dist=u["min_dist"], random_state=s).fit_transform(emb) for s in u["seeds"]]
    ref = fit_hdbscan(coords[0], size, method, ms)
    for c in stable:
        assert len(set(ref[types == c])) == 1 and (ref == ref[types == c][0]).sum() == (types == c).sum(), f"group {c} is not the saved one"
    rng, n, mine, repeats = np.random.default_rng(boot["seed"]), len(ref), types == EXAMPLE_GROUP, []
    for i in range(boot["refits"]):
        take = rng.choice(n, int(boot["subsample"] * n), replace=False)
        lab, a = fit_hdbscan(coords[i % len(coords)][take], size, method, ms), mine[take]
        pairs = [(int(((lab == b) & a).sum()), int((lab == b).sum()), int(((lab == b) | a).sum())) for b in set(lab[a]) if b >= 0]
        both, new, either = max(pairs, key=lambda p: p[0] / p[2])
        repeats.append({"old group": int(a.sum()), "new group": new, "in both": both, "in at least one": either, "agreement": round(both / either, 4)})
    return {"groups of round 1": int(ref.max() + 1), "example group": EXAMPLE_GROUP, "repeats": repeats, "mean agreement": round(float(np.mean([r["agreement"] for r in repeats])), 4)}


def round_two(emb: np.ndarray, o: pd.DataFrame) -> dict:
    """Round 2 again (average linkage of the programmes without a stable group): the joins of the group Embedded Systems."""
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import pdist
    types, stable = o["type"].to_numpy(), o["kind"].eq("stable").to_numpy()
    limit = float(np.median(np.concatenate([pdist(emb[types == c], "cosine") for c in np.unique(types[stable])])))
    d, x = o[~stable].reset_index(drop=True), emb[~stable]
    z = linkage(pdist(x, "cosine"), "average")
    of = pd.Series(fcluster(z, limit, "distance"))
    enough = d.groupby(of)["institution"].nunique().loc[lambda s: s >= 2].index
    mine = set(np.flatnonzero(d["type"] == ORANGE))
    assert len(enough) == d.loc[d["type"] >= 0, "type"].nunique() and mine == set(np.flatnonzero(of == of[min(mine)])), "round 2 does not give the saved groups"
    name = lambda k: f"{d['clean_title'][k]}, {d['level'][k]}, {d['institution'][k]}"
    inside, joins = {k: [k] for k in range(len(d))}, []
    for i, (a, b, height, _) in enumerate(z):
        left, right = inside.pop(int(a)), inside.pop(int(b))
        inside[len(d) + i] = left + right
        if mine & set(left + right):
            part = [float(1 - x[p] @ x[q]) for p in left for q in right]
            joins.append({"distance": round(float(height), 4), "joined": bool(height <= limit), "first": [name(k) for k in left], "second": [name(k) for k in right], "single distances": [round(v, 4) for v in part]})
            if height > limit:
                break
    return {"limit": round(limit, 4), "programmes": len(d), "groups": len(enough), "programmes in groups": int(of.isin(enough).sum()), "example group": ORANGE, "size": len(mine),
            "universities": int(d.loc[sorted(mine), "institution"].nunique()), "joins": joins}


def draw(emb: np.ndarray, types: np.ndarray) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.patheffects as pe
    import matplotlib.pyplot as plt
    import umap
    from matplotlib.patches import Rectangle
    xy = umap.UMAP(n_neighbors=15, n_components=2, metric="cosine", min_dist=0.1, random_state=42).fit_transform(emb)
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Palatino Linotype", "DejaVu Serif"]})
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.7))
    centre, half = np.median(xy[types == ORANGE], axis=0), 1.75
    for ax, groups, small, large in ((axes[0], WHOLE, 2, 8), (axes[1], NEAR, 8, 20)):
        ax.scatter(*xy.T, s=small, c="#cdd2da", lw=0)
        ax.set_xticks([])
        ax.set_yticks([])
        for c, (name, place) in groups.items():
            m = types == c
            ax.scatter(*xy[m].T, s=large, c="#d9480f" if c == ORANGE else "#1f5fa8", lw=0, zorder=4 if c == ORANGE else 3)
            ax.annotate(name, np.median(xy[m], axis=0), xytext=place, textcoords="offset points", fontsize=12, weight="bold", color="#111111", zorder=6,
                        path_effects=[pe.withStroke(linewidth=3, foreground="white")])
    axes[0].add_patch(Rectangle(centre - half, 2 * half, 2 * half, fill=False, ec="#333333", lw=1.1, zorder=5))
    axes[1].set_xlim(centre[0] - half, centre[0] + half)
    axes[1].set_ylim(centre[1] - half, centre[1] + half)
    axes[0].set_title(f"All {len(xy):,} programmes", fontsize=13)
    axes[1].set_title("The box on the left, larger", fontsize=13)
    fig.tight_layout()
    fig.savefig(OUT / "figures" / "programme_map.png", dpi=220)


def main() -> None:
    from study_program_intelligence.analysis.funnel_types import config
    o = pd.read_csv(INTERIM / "funnel2_offer_types.csv", usecols=["full_time", "type", "kind", "clean_title", "level", "institution"])
    full = o["full_time"].to_numpy()
    emb, types = np.load(INTERIM / "funnel2_embeddings.npy").astype(np.float64)[full], o.loc[full, "type"].to_numpy()
    kind = o.loc[full, "kind"]
    draw(emb, types)
    stable = set(o.loc[full & o["kind"].eq("stable"), "type"])
    r = round_one(emb, types, stable, config()["discovery"])
    r |= {"stable groups": len(stable), "programmes in stable groups": int(kind.eq("stable").sum()), "programmes left for round 2": int(kind.ne("stable").sum())}
    (RES / "report_round1.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
    two = round_two(emb, o[full].reset_index(drop=True))
    (RES / "report_round2.json").write_text(json.dumps(two, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(r | two, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
