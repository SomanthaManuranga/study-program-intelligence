"""Shared state for the cross-check app: cached engine, sidebar rule controls, official/what-if banner."""

from __future__ import annotations

import copy
import json
import logging
import sys
import time
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import importlib  # noqa: E402

from study_program_intelligence.crosscheck import engine as E  # noqa: E402

_PKG = "study_program_intelligence.crosscheck"
_SRC = Path(E.__file__).parent


def _fresh_engine():
    """Streamlit reloads app files, not src/. Reload the analysis modules when any of them changed on disk."""
    global E
    stamp = tuple((p.name, p.stat().st_mtime) for p in sorted(_SRC.glob("*.py")))
    if getattr(E, "_app_stamp", None) != stamp:
        for name in ("common", "steps", "timetable_link", "engine"):
            mod = sys.modules.get(f"{_PKG}.{name}")
            if mod is not None:
                importlib.reload(mod)
        E = sys.modules[f"{_PKG}.engine"]
        E._app_stamp = stamp
    return E


_fresh_engine()

CRITERIA = E.CRITERIA
# Public edition (CC_PUBLIC=1): hides everything that shows the internal timetables (lecturer codes, rooms,
# module-by-module schedule). Used for the PDF export and for any shared or hosted copy.
import os  # noqa: E402
PUBLIC = os.environ.get("CC_PUBLIC") == "1"

# ---- console log: one line per run in the terminal where streamlit was started
log = logging.getLogger("crosscheck")
if not log.handlers:
    _h = logging.StreamHandler()
    _h.setFormatter(logging.Formatter("%(asctime)s [cross-check] %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)
    log.propagate = False
_RUN = {"computed": False}


@st.cache_resource(show_spinner="Preparing data (once, about 20 s)...", max_entries=2)
def _prepared(fingerprint: str, exclude_part_time: bool = False):
    return E.prepare(exclude_part_time=exclude_part_time)


def prepared(exclude_part_time: bool = False):
    """Cached in memory, but rebuilt automatically when the code or the input data change."""
    _fresh_engine()
    return _prepared(E._fingerprint(exclude_part_time), exclude_part_time)


@st.cache_data(show_spinner=False, max_entries=64)
def _run(rules_json: str, fingerprint: str):
    r = json.loads(rules_json)
    _RUN["computed"] = True            # only reached when the result is not in the cache
    return E.run(prepared(bool(r.get("step1_universe", {}).get("exclude_part_time", False))), r)


def agreed() -> dict:
    return E.agreed_rules()


# ---- sidebar: one widget per rule; keys "r:<section>.<name>" so a reset can overwrite them
def _key(sec, name):
    return f"r:{sec}.{name}"


def _reset():
    a = agreed()
    for sec, vals in a.items():
        for name, v in vals.items():
            if name == "weights":
                for c, w in v.items():
                    st.session_state[_key(sec, f"w_{c}")] = float(w)
            elif name == "tau":
                st.session_state[_key(sec, "tau_auto")] = v == "auto"
                st.session_state[_key(sec, "tau_value")] = 0.15
            else:
                st.session_state[_key(sec, name)] = v
    st.session_state["band_pair"] = (float(a["step3_fit"]["band_low"]), float(a["step3_fit"]["band_high"]))


def sidebar_rules() -> dict:
    a = agreed()
    if "rules_init" not in st.session_state:
        _reset()
        st.session_state.rules_init = True
    sb = st.sidebar
    sb.header("Rules")
    sb.caption("Change any rule; the analysis re-runs at once. Reset brings back the agreed set.")
    sb.button("Reset to the agreed rules", on_click=_reset, width="stretch")
    r = copy.deepcopy(a)

    with sb.expander("Step 1 · Universe", expanded=False):
        r["step1_universe"]["exclude_part_time"] = st.checkbox(
            "Leave out part-time offers mislabelled as full-time ('berufsbegleitend')",
            key=_key("step1_universe", "exclude_part_time"),
            help="Open decision (decision log 2026-11-28). 728 offers; first use rebuilds the data (~20 s).")
        r["step1_universe"]["emi_fit_share"] = st.slider(
            "EMI fit: share of offers that co-list an EMI subject", 0.0, 1.0, step=0.05,
            key=_key("step1_universe", "emi_fit_share"))
        r["step1_universe"]["min_topics"] = st.number_input(
            "Minimum focus topics in the catalogue", 1, 20, key=_key("step1_universe", "min_topics"))

    with sb.expander("Step 2 · Relabel check", expanded=False):
        r["step2_relabel"]["max_one_programme"] = st.slider(
            "Max share of topics from ONE existing EMI programme", 0.5, 1.0, step=0.05,
            key=_key("step2_relabel", "max_one_programme"))
        r["step2_relabel"]["relabel_risk_action"] = st.radio(
            "OTH already runs a programme with this subject/name", ["flag", "drop"], horizontal=True,
            key=_key("step2_relabel", "relabel_risk_action"))

    with sb.expander("Step 3 · Fit with EMI", expanded=False):
        r["step3_fit"]["module_basis"] = st.radio(
            "What EMI teaches", ["handbook", "timetable"], horizontal=True, key=_key("step3_fit", "module_basis"),
            format_func={"handbook": "Handbooks (official)", "timetable": "Timetable (stricter)"}.get)
        auto = st.checkbox("Match threshold tau: calibrate on controls", key=_key("step3_fit", "tau_auto"))
        tv = st.slider("tau (used when not calibrated)", 0.05, 0.60, step=0.01, key=_key("step3_fit", "tau_value"),
                       disabled=auto)
        r["step3_fit"]["tau"] = "auto" if auto else float(tv)
        r["step3_fit"]["near_ratio"] = st.slider("'Nearly covered' = at least this share of tau", 0.3, 1.0, step=0.05,
                                                 key=_key("step3_fit", "near_ratio"))
        r["step3_fit"]["band_low"], r["step3_fit"]["band_high"] = st.slider(
            "Ideal coverage band (share of topics EMI already teaches)", 0.0, 1.0, step=0.05, key="band_pair")
        r["step3_fit"]["below_band_action"] = st.radio("Below the band", ["flag", "drop"], horizontal=True,
                                                       key=_key("step3_fit", "below_band_action"))
        r["step3_fit"]["above_band_action"] = st.radio("Above the band", ["flag", "drop"], horizontal=True,
                                                       key=_key("step3_fit", "above_band_action"))
        r["step3_fit"]["handbook_check"] = st.radio(
            "Handbook test (real module handbooks)", ["decide", "drop", "off"], horizontal=True,
            key=_key("step3_fit", "handbook_check"),
            help="decide: where a handbook test exists, it decides the 40-80 % check in both directions; "
                 "drop: it can only remove; off: topic measure only")

    with sb.expander("Step 4 · Demand", expanded=False):
        r["step4_demand"]["alpha"] = st.slider("Cannibalisation alpha (share of overlap that are OTH students anyway)",
                                               0.0, 1.0, step=0.05, key=_key("step4_demand", "alpha"))
        r["step4_demand"]["min_cohort"] = st.number_input("Minimum new students a year", 0, 200, step=5,
                                                          key=_key("step4_demand", "min_cohort"))
        r["step4_demand"]["demand_mix_size"] = st.slider("Demand score: weight of size vs trend", 0.0, 1.0, step=0.05,
                                                         key=_key("step4_demand", "demand_mix_size"))

    with sb.expander("Step 5 · Region", expanded=False):
        r["step5_region"]["competition_radius_km"] = st.radio(
            "Competition = same kind offered within", [100, 150], format_func=lambda x: f"{x} km", horizontal=True,
            key=_key("step5_region", "competition_radius_km"))
        st.caption("Feeds the differentiation score. The south gap feeds the regional score.")

    with sb.expander("Step 6 · Jobs", expanded=False):
        r["step6_jobs"]["job_region"] = st.radio(
            "Job ads counted in", ["amberg_100km", "bayern", "germany"], key=_key("step6_jobs", "job_region"),
            format_func={"amberg_100km": "100 km around Amberg", "bayern": "Bavaria", "germany": "Germany"}.get)
        r["step6_jobs"]["min_jobs"] = st.number_input("Minimum job ads (0 = off)", 0, 5000, step=10,
                                                      key=_key("step6_jobs", "min_jobs"))

    with sb.expander("Step 7 · Weights and ranking", expanded=True):
        for c in CRITERIA:
            r["step7_ranking"]["weights"][c] = st.slider(c, 0.0, 1.0, step=0.05, key=_key("step7_ranking", f"w_{c}"))
        tot = sum(r["step7_ranking"]["weights"].values())
        if tot == 0:
            st.error("All weights are 0; using the agreed weights.")
            r["step7_ranking"]["weights"] = a["step7_ranking"]["weights"]
        else:
            st.caption(f"Sum {tot:.2f}; weights are rescaled to 1.")
        r["step7_ranking"]["shortlist_size"] = st.number_input(
            "Candidates checked in depth (shortlist)", 1, 40, key=_key("step7_ranking", "shortlist_size"))
        r["step7_ranking"]["mc_draws"] = st.select_slider("Monte Carlo draws", [1000, 2000, 5000, 10000, 20000],
                                                          key=_key("step7_ranking", "mc_draws"))
        r["step7_ranking"]["dirichlet_concentration"] = st.select_slider(
            "Weight uncertainty (lower = wider)", [5, 10, 20, 50, 100, 200], key=_key("step7_ranking", "dirichlet_concentration"))
        r["step7_ranking"]["seed"] = st.number_input("Random seed", 0, 10_000, key=_key("step7_ranking", "seed"))
    return r


def results(rules: dict, quiet: bool = False) -> dict:
    """Run the analysis for these rules (cached per rule set) and log it."""
    _fresh_engine()
    _RUN["computed"] = False
    t0 = time.perf_counter()
    res = _run(json.dumps(rules, sort_keys=True), E._fingerprint())
    secs = time.perf_counter() - t0
    how = "computed" if _RUN["computed"] else "from cache"
    changed = "; ".join(res["changed"]) or "agreed rules"
    w = res["winners"]
    kind = "  scenario" if quiet else "run"
    log.info(f"{kind} {how} in {secs:.2f} s | {changed} | BA: {w.get('BA')} | MA: {w.get('MA')}")
    if not quiet:
        st.session_state.last_run = {"at": time.strftime("%H:%M:%S"), "secs": secs, "how": how,
                                     "official": not res["changed"], "winners": w}
    return res


def run_status():
    """Sidebar box: when the analysis last ran, how long it took, computed or reused."""
    lr = st.session_state.get("last_run")
    if not lr:
        return
    box = st.sidebar.container(border=True)
    icon = "⚙️" if lr["how"] == "computed" else "♻️"
    box.markdown(f"{icon} **Last run {lr['at']}** · {lr['secs']:.2f} s  \n"
                 f"{'newly computed' if lr['how'] == 'computed' else 'same rules as before: reused from cache'}  \n"
                 f"BA **{lr['winners'].get('BA')}** · MA **{lr['winners'].get('MA')}**")
    if box.button("Recompute now (ignore cache)", width="stretch"):
        _run.clear()
        log.info("cache cleared by the user")
        st.rerun()


def banner(res: dict):
    if not res["changed"]:
        st.success("**Official result**: the agreed rule set (configs/crosscheck_rules.yaml).", icon="✅")
    else:
        st.warning("**What-if**: not the agreed rules. Changed: " + "; ".join(res["changed"]), icon="🧪")


def official() -> dict:
    """Result with the agreed rules (for comparisons on the what-if pages)."""
    return results(agreed(), quiet=True)


def fmt_pct(x):
    return "" if x is None or x != x else f"{x:.0%}"


SOMA = E.REPO / "data" / "interim" / "funnel_results"
SOMA_SUBJECT = {312: "Informatik", 223: "IT-Sicherheit", 256: "Stadt-, Regionalplanung", 300: "Bauingenieurwesen",
                22: "Architektur", 242: "Informatik"}


@st.cache_data(show_spinner=False)
def somantha():
    """Somantha's stored funnel results (soma/funnel), or None if the export is missing."""
    try:
        gate = __import__("pandas").read_csv(SOMA / "step7_feasibility" / "gate.csv")
        refs = __import__("pandas").read_csv(SOMA / "step7_feasibility" / "gate_references.csv")
        inputs = __import__("pandas").read_csv(SOMA / "step8_decision" / "rank_inputs.csv")
        rank = __import__("pandas").read_csv(SOMA / "step8_decision" / "rank.csv")
    except FileNotFoundError:
        return None
    return {"gate": gate, "refs": refs, "inputs": inputs, "rank": rank}


@st.cache_data(show_spinner=False)
def somantha_final():
    """Somantha's 'final frame' (soma/funnel results/final_frame), or None if the export is missing."""
    import json
    import pandas as pd
    d = SOMA / "final_frame"
    try:
        dec = json.loads((d / "funnel5_decision.json").read_text())
        cand = pd.read_csv(d / "funnel5_candidates.csv")
    except FileNotFoundError:
        return None
    return {"decision": dec, "candidates": cand[cand.variant == "final frame"].copy(), "all": cand}


@st.cache_data(show_spinner=False)
def hand_check():
    import pandas as pd
    p = E.OUT / "hand_check_sheet.csv"
    return pd.read_csv(p) if p.exists() else None


@st.cache_data(show_spinner=False)
def lab_rooms() -> set:
    import pandas as pd
    p = E.REPO / "data" / "interim" / "timetable_rooms.csv"
    if not p.exists():
        return set()
    r = pd.read_csv(p)
    return set(r[r.lab_sessions > 0].room)


def current_prep():
    """Prepared data for the universe chosen in the sidebar (part-time offers in or out)."""
    r = st.session_state.get("rules") or agreed()
    return prepared(bool(r.get("step1_universe", {}).get("exclude_part_time", False)))


# ---- verification results (stored, not recomputed live)
VDIR = E.OUT / "verification"


@st.cache_data(show_spinner=False)
def verification(_stamp: float):
    import pandas as pd
    f = lambda n: pd.read_csv(VDIR / n) if (VDIR / n).exists() else None
    return {"sweep": f("sweep_winners.csv"), "eligible": f("sweep_eligible.csv"),
            "topic": f("topic_check_kinds.csv"), "topic_rows": f("topic_check_rows.csv"),
            "hb": f("handbook_results.csv"), "hb_rows": f("handbook_rows.csv"),
            "contenders": f("contenders_handbook_test.csv")}


def ver():
    stamp = max((p.stat().st_mtime for p in VDIR.glob("*.csv")), default=0.0)
    return verification(stamp)


def badges(kind: str) -> list[tuple[str, str]]:
    """(icon+label, tooltip) for one programme kind."""
    v = ver()
    out = []
    t = v["topic"]
    if t is not None and kind in set(t.kind):
        r = t.set_index("kind").loc[kind]
        out.append((f"🔎 topic-checked {r.checked:.0%}", f"Two AI reviewers + third reader; automatic {r.auto_coverage:.0%}"))
    hb = v["hb"]
    if hb is not None and kind in set(hb.kind):
        g = hb[hb.kind == kind]
        n, ok = len(g), int(g.passes.sum())
        icon = "✅" if ok == n else ("⚠️" if ok else "❌")
        out.append((f"{icon} handbook test {ok}/{n}", "; ".join(f"{x.reference}: {x.overlap:.0%}" for x in g.itertuples())))
    if not out:
        out.append(("· not verified", "automatic numbers only"))
    return out


def badge_text(kind: str) -> str:
    return "  ".join(b for b, _ in badges(kind))


def evidence(kind: str) -> list[tuple[str, str]]:
    """Stamps for the verdict board: (text, tone) with tone ok / warn / bad / neutral."""
    v = ver()
    out = []
    s = v["sweep"]
    if s is not None:
        subj, lvl = kind.split(" | ")
        share = float(s[(s.level == lvl) & (s.winner == subj)].win_share.sum())
        out.append((f"Wins {share:.0%} of rule sets", "ok" if share >= 0.5 else "warn" if share >= 0.1 else "neutral"))
    t = v["topic"]
    if t is not None and kind in set(t.kind):
        out.append((f"Topic check {t.set_index('kind').loc[kind, 'checked']:.0%}", "neutral"))
    hb = v["hb"]
    if hb is not None and kind in set(hb.kind):
        g = hb[hb.kind == kind]
        n, ok = len(g), int(g.passes.sum())
        why = ": relabel" if ok == 0 and (g.overlap > 0.80).all() else ": too little overlap" if ok == 0 else ""
        out.append((f"Handbook test {ok}/{n}{why}", "ok" if ok == n else "bad" if ok == 0 else "warn"))
    else:
        out.append(("Handbook test not run", "neutral"))
    return out
