"""User Experience / Human-Computer Interaction BA: the kind the first grouping missed, scored as a best case (RULES.md, section 5)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from study_program_intelligence.analysis.funnel_units import load_step2, pool_weights
from study_program_intelligence.joint import embedding_check as E

from .students import YEARS, International

TITLES = r"User Experience|Human.Computer|Mensch.Computer"


def best_case() -> dict:
    """Students of the second grouping's group: German from the distance model, international without any loss to other
    OTH programmes. The jobs are added in run.py: the occupation rule (docs/joint_occupations_rule.md) puts the graduate
    titles UX and interface designer in group 232 (weight 0.6 at least); the best case gives the rest to group 431."""
    m = pd.read_csv(E.RES / "embedding_missed.csv")
    m = m[m["titles"].str.contains(TITLES, case=False, regex=True) & m["level"].eq("bachelor")]
    assert len(m) == 1, m["titles"].tolist()
    group = int(m["new group"].iloc[0])
    d, _, _, _ = load_step2()
    two = pd.read_csv(E.OUT / "offer_types2.csv", dtype={"programme_id": str})
    assert (two["programme_id"].to_numpy() == d["programme_id"].to_numpy()).all()
    a2 = two["assigned_type"].to_numpy()
    s = E.Students(d, np.load(E.OUT / "embeddings2.npy").astype(np.float64), np.load(E.OUT / "centroids2.npy").astype(np.float64), pd.read_csv(E.OUT / "types2.csv")["radius_90"].to_numpy(), a2)
    s.f = s.f * 0.0                                                       # German students only: the old international estimate is switched off
    german = s.of([group], "bachelor")
    i = International()
    x = i.of(pool_weights(d[(a2 == group) & d["level"].eq("bachelor")], i.smap))
    international = x["per programme in Germany"] * i.attraction["Amberg"] * (1 + x["trend"] / 200) ** YEARS
    return {"programme": "User Experience / Human-Computer Interaction BA", "titles": m["titles"].iloc[0], "offers in Germany": german["offers"],
            "German students 2032": german["new students 2032"], "international students 2032": international, "students 2032": german["new students 2032"] + international}
