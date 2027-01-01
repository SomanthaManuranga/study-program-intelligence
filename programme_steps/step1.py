"""Step 1: count the offers and the groups again and show examples (programme_steps/RULES.md, section 6).

    python -m programme_steps.step1          # from the repository root; needs the project's data/ folder

No language model is used. Outputs in programme_steps/results/: step1.json, step1_groups.csv, step1_examples.csv.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
SPLIT_TITLES = ("informatik", "computer science")
LARGEST, NEAR, FAR = 3, 5, 2


def data_root() -> Path:
    """The folder with data/: this checkout, or the main checkout if this is a git worktree."""
    if (HERE.parent / "data" / "raw" / "studiensuche_full").exists():
        return HERE.parent
    git = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, check=True)
    return Path(git.stdout.strip()).parent


ROOT = data_root()
INTERIM = ROOT / "data" / "interim"


def catalogue() -> tuple[int, pd.DataFrame]:
    """Every entry of the saved catalogue replies once, read without the project's own reader."""
    lines, rows = 0, {}
    for page in sorted((ROOT / "data" / "raw" / "studiensuche_full").glob("*/page_*.json")):
        for item in json.loads(page.read_text(encoding="utf-8")).get("items", []):
            s = item.get("studienangebot", item)
            label = lambda key: (s.get(key) or {}).get("label")
            lines += 1
            rows.setdefault(str(s["id"]), {"programme_id": str(s["id"]), "title": s.get("studiBezeichnung"), "degree": label("abschlussgrad"), "study_form": label("studienform"),
                                           "institution": (s.get("studienanbieter") or {}).get("name"), "country": (s.get("studienort") or {}).get("staat")})
    return lines, pd.DataFrame(rows.values())


def tidy(titles: pd.Series) -> pd.Series:
    return titles.fillna("").str.lower().str.replace(r"\s+", " ", regex=True).str.strip()


def examples(o: pd.DataFrame, chosen: list[tuple[int, str]]) -> pd.DataFrame:
    """The titles closest to the centre of a group and the ones farthest away; the same title only once."""
    rows = []
    for g, why in chosen:
        m = o[o["type"] == g].sort_values(["dist_to_assigned", "programme_id"]).drop_duplicates("clean_title")
        near = m.head(NEAR)
        far = m.iloc[NEAR:].tail(FAR)
        for where, part in (("closest", near), ("farthest", far)):
            rows += [{"group": g, "why shown": why, "offers": int((o["type"] == g).sum()), "where": where, "title": t, "university": u} for t, u in zip(part["title"], part["institution"])]
    return pd.DataFrame(rows)


def main() -> None:
    RES.mkdir(exist_ok=True)
    lines, c = catalogue()
    o = pd.read_csv(INTERIM / "funnel2_offer_types.csv", low_memory=False, dtype={"programme_id": str}, float_precision="round_trip")
    t = pd.read_csv(INTERIM / "funnel2_types.csv", float_precision="round_trip").set_index("type")
    meta = json.loads((INTERIM / "funnel2_step2.json").read_text(encoding="utf-8"))

    # count again: bachelor and master in Germany, each university, title and degree once, full-time variant first
    u = c[c["degree"].isin(["Bachelor/Bakkalaureus", "Master"]) & (c["country"] == "Deutschland")].copy()
    before = len(u)
    u["full_time"], u["number"] = u["study_form"] == "Vollzeitstudium", pd.to_numeric(u["programme_id"])
    u = u.sort_values(["full_time", "number"], ascending=[False, True]).drop_duplicates(["institution", "title", "degree"])

    f = o[o["full_time"]]
    grouped = f[f["type"] >= 0]
    sizes = grouped.groupby("type").size()
    fingerprints = {n: hashlib.sha256((INTERIM / n).read_bytes()).hexdigest()[:16] == h for n, h in meta["files"].items()}
    same = pd.DataFrame({"institution": o["institution"], "level": o["level"], "title": tidy(o["clean_title"])})
    hidden = same.duplicated(keep="first")
    split = grouped[tidy(grouped["clean_title"]).isin(SPLIT_TITLES)].groupby("type").size().sort_values(ascending=False)
    split_all = int(tidy(f["clean_title"]).isin(SPLIT_TITLES).sum())

    checks = {
        "A same offers": set(u["programme_id"]) == set(o["programme_id"]) and set(u.loc[u["full_time"], "programme_id"]) == set(f["programme_id"]),
        "B no offer twice": not o["programme_id"].duplicated().any() and not o.duplicated(["institution", "title", "degree"]).any(),
        "C groups agree": set(sizes.index) == set(t.index) and bool((sizes.reindex(t.index) == t["members"]).all()) and not (o["type"].ge(0) & ~o["full_time"]).any(),
        "D files unchanged": all(fingerprints.values()),
    }
    by_kind = t.groupby("kind")["members"].agg(["size", "sum", "median", "min", "max"])
    out = {
        "catalogue lines": lines, "catalogue entries": len(c), "bachelor and master in Germany": before, "same university, title and degree removed": before - len(u),
        "all offers": len(u), "full-time offers": int(u["full_time"].sum()), "groups": len(sizes), "full-time offers in a group": len(grouped), "full-time offers without a group": len(f) - len(grouped),
        "fewest universities in a group": int(grouped.groupby("type")["institution"].nunique().min()),
        "groups with bachelor and master": int((grouped.groupby("type")["level"].nunique() == 2).sum()),
        "groups by kind": {k: {"groups": int(r["size"]), "full-time offers": int(r["sum"]), "median size": float(r["median"]), "smallest": int(r["min"]), "largest": int(r["max"])} for k, r in by_kind.iterrows()},
        "checks": {k: bool(v) for k, v in checks.items()}, "difference in all offers": len(u) - len(o), "difference in full-time offers": int(u["full_time"].sum()) - len(f),
        "offers in the group file without course content (title and subject only)": int((~o["has_focus"]).sum()),
        "possible hidden doubles, all offers": int(hidden.sum()), "possible hidden doubles, full-time": int((hidden & o["full_time"]).sum()),
        "Informatik / Computer Science": {"full-time offers with this exact title": split_all, "in a group": int(split.sum()), "groups": len(split), "largest": {int(k): int(v) for k, v in split.head(5).items()}},
    }

    read = pd.read_csv(HERE.parent / "docs" / "funnel_type_coherence.csv").set_index("type")
    out["groups judged by an AI reader"] = {"judged": len(read), "good": int((~read["mixed"]).sum()), "mixed": int(read["mixed"].sum())}
    order = t["members"].reindex(read.index).sort_index().sort_values(ascending=False, kind="stable")
    chosen = [(int(g), "good") for g in order[~read["mixed"].reindex(order.index)].index[:LARGEST]]
    chosen += [(int(g), "mixed") for g in order[read["mixed"].reindex(order.index)].index[:LARGEST]]
    chosen += [(int(g), "Informatik split") for g in split.index[:LARGEST]]
    e = examples(grouped, chosen)

    names = {"kind": "how found", "members": "full-time offers", "member institutions": "universities", "bachelor": "bachelor, all study forms", "master": "master, all study forms", "central titles": "central titles"}
    groups = t[list(names)].rename(columns=names)
    groups["AI reader"] = read["mixed"].map({True: "mixed", False: "good"}).reindex(groups.index).fillna("not read")
    groups.to_csv(RES / "step1_groups.csv", encoding="utf-8", lineterminator="\n")
    e.to_csv(RES / "step1_examples.csv", index=False, encoding="utf-8", lineterminator="\n")
    (RES / "step1.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    print(e.to_string(index=False, max_colwidth=90))


if __name__ == "__main__":
    main()
