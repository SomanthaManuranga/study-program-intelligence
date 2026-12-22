"""Joint analysis of the funnel (soma/funnel) and the cross-check (poovallal/dev): shared paths and small helpers.

Rules and criteria: docs/criteria_joint.md. Working tables: data/interim/joint/ (git-ignored); final tables:
results/joint/ (committed, derived data only).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[3]
INTERIM = REPO / "data" / "interim"
OUT = INTERIM / "joint"
REFS = OUT / "refs"                                   # module tables of the new reference handbooks (module text: not committed)
RAW_REFS = REPO / "data" / "raw" / "joint_refs"
RESULTS = REPO / "results" / "joint"
DOCS = REPO / "docs"
LEVELS = {"bachelor": "BA", "master": "MA"}
LONG = {v: k for k, v in LEVELS.items()}
HAW = "Fachhochschule/Hochschule für angewandte Wissenschaften"
PART_TIME = "berufsbegleitend"                         # J1: a full-time label with this study model is not full-time
MIN_COHORT, FIRST_A, CHECKED_MIN, TRIES_MAX = 20.0, 20, 20, 5

# funnel candidates whose joint key is a cross-check kind (walk.route_a derives the same crosswalk from the offers)
CROSSCHECK_REFS = {"itsec_ba_thd": "IT-Sicherheit | BA", "itsec_ba_thws": "IT-Sicherheit | BA", "itsec_ma_thd": "IT-Sicherheit | MA",
                   "itsec_ma_aalen": "IT-Sicherheit | MA", "inf_ba_othr": "Informatik | BA", "inf_ba_thn": "Informatik | BA",
                   "inf_ma_othr": "Informatik | MA", "inf_ma_thn": "Informatik | MA", "mmt_ba_thd": "Medien-, Multimediatechnik | BA",
                   "mmt_ba_ilmenau": "Medien-, Multimediatechnik | BA", "ti_ma_bht": "Technische Informatik | MA", "ti_ma_koeln": "Technische Informatik | MA"}
CROSSCHECK_PART_TIME = {"itsec_ma_thd", "itsec_ma_aalen"}                                 # stated in the cross-check's own reference names
CROSSCHECK_TOTAL = {"itsec_ba_thd": 210, "itsec_ba_thws": 210, "itsec_ma_thd": 90, "itsec_ma_aalen": 90, "inf_ba_othr": 210, "inf_ba_thn": 210,
                    "inf_ma_othr": 90, "inf_ma_thn": 90, "mmt_ba_thd": 210, "mmt_ba_ilmenau": 180, "ti_ma_bht": 90, "ti_ma_koeln": 120}
FUNNEL_NO_HANDBOOK = {425, 662, 736}                   # the funnel's three masters without a complete public handbook (final frame)


def slug(key: str) -> str:
    """A file-safe name of a joint key ("Medien-, Multimediatechnik | BA" -> "medien_multimediatechnik_ba")."""
    s = key.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")


def md_table(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    rows = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in df.itertuples(index=False):
        rows.append("| " + " | ".join("" if (isinstance(x, float) and pd.isna(x)) else str(x) for x in r) + " |")
    return "\n".join(rows)
