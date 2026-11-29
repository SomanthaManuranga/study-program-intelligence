"""Human spot check of the AI handbook marking: read Poovallal's blind verdicts and compare them with the AI's.

The sheet (verification/spot_check_poovallal.xlsx, sheet 'Check') is read by column name, so added columns
(translations) do not matter. The key (spot_check_key.csv) holds the AI's final verdict per check_id and is never
shown in the sheet.
"""

from __future__ import annotations

import pandas as pd

from . import engine as E

VDIR = E.OUT / "verification"
SHEET = VDIR / "spot_check_poovallal.xlsx"
KEY = VDIR / "spot_check_key.csv"
CATS = ["covered", "partly", "new", "unclear"]


def kappa(a: pd.Series, b: pd.Series) -> float:
    po = (a.values == b.values).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in CATS)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def load() -> pd.DataFrame | None:
    """Rows with both verdicts; None if the sheet or key is missing."""
    if not SHEET.exists() or not KEY.exists():
        return None
    s = pd.read_excel(SHEET, sheet_name="Check")
    col = next((c for c in s.columns if str(c).strip().upper().startswith("YOUR VERDICT")), None)
    if col is None:
        return None
    s = s.rename(columns={col: "human"})
    s["human"] = s.human.astype(str).str.strip().str.lower().replace({"nan": None, "none": None, "": None})
    key = pd.read_csv(KEY)
    return s[["check_id", "programme", "module", "human"]].merge(key, on="check_id", how="left")


def summary() -> dict:
    """Status and, once verdicts exist, agreement figures."""
    d = load()
    if d is None:
        return {"status": "missing"}
    done = d[d.human.isin(CATS)]
    if done.empty:
        return {"status": "pending", "rows": len(d)}
    agree = (done.human == done.final).mean()
    # 'covered' vs the rest is what moves the overlap most
    cov = ((done.human == "covered") == (done.final == "covered")).mean()
    conf = pd.crosstab(done.final.rename("AI"), done.human.rename("Poovallal")).reindex(index=CATS, columns=CATS, fill_value=0)
    by_kind = done.assign(ok=done.human == done.final).groupby("kind").ok.agg(["mean", "size"]).reset_index()
    return {"status": "done" if len(done) == len(d) else "partial", "rows": len(d), "marked": len(done),
            "agreement": float(agree), "kappa": float(kappa(done.final, done.human)), "covered_agreement": float(cov),
            "confusion": conf, "by_kind": by_kind}
