"""Step 4: can EMI teach the programmes? (programme_steps/RULES.md, section 12)

    python -m programme_steps.step4 order        # from the repository root: in which order handbooks are tried for the four new programmes

Texts of other universities stay in data/ and are never committed.
"""

from __future__ import annotations

import sys

import pandas as pd

from study_program_intelligence.analysis.funnel_units import load_step2

from .step1 import HERE, RES

NEW = ("Online-Medien BA", "Medienmanagement BA", "Elektrische Energiesysteme BA", "Elektromobilität BA")     # never compared before
APPLIED, TRIES = "Fachhochschule/Hochschule für angewandte Wissenschaften", 5


def programmes() -> pd.DataFrame:
    """The programmes that are left after step 3, most students first."""
    k = pd.read_csv(RES / "step3_kinds.csv")
    return k[k["stays"]].sort_values("students new to OTH", ascending=False).reset_index(drop=True)


def order() -> None:
    """Full-time programmes of the kind, without titles marked as another subject in step 2; universities of applied
    sciences first, then the nearest to Amberg, one per university."""
    d, p = load_step2()[0], programmes().set_index("name")
    other = pd.read_csv(HERE / "step2_marks.csv").set_index(["kind", "level"])["titles of another subject"].fillna("")
    out = []
    for name in NEW:
        r = p.loc[name]
        a = d[d["assigned_type"].isin([int(g) for g in r["groups"].split("; ")]) & d["level"].eq(r["level"]) & d["full_time"].astype(bool) & ~d["is_oth"].astype(bool)]
        a = a[~a["clean_title"].isin(other[(int(r["kind"]), r["level"])].split("|")) & ~a["study_models"].fillna("").str.contains("berufsbegleitend")]
        a = a.assign(applied=a["institution_type"].eq(APPLIED)).sort_values(["applied", "km_amberg", "programme_id"], ascending=[False, True, True]).drop_duplicates("institution").head(TRIES)
        out += [{"programme": name, "try": i, "university": x.institution, "city": x.city, "title": x.title, "km to Amberg": round(x.km_amberg), "university of applied sciences": x.applied,
                 "catalogue number": x.programme_id} for i, x in enumerate(a.itertuples(), 1)]
    out = pd.DataFrame(out)
    out.to_csv(RES / "step4_order.csv", index=False, encoding="utf-8", lineterminator="\n")
    print(out.to_string(index=False))


if __name__ == "__main__":
    {"order": order}[sys.argv[1]]()
