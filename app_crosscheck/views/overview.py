import streamlit as st

import state
import story
import ui

res = st.session_state.res
off = state.official()
R = res["ranking"]
v = state.ver()
hb, sweep = v["hb"], v["sweep"]
NAMES = {"BA": "bachelor", "MA": "master"}


def win_share(subject: str, lvl: str) -> float | None:
    if sweep is None:
        return None
    return float(sweep[(sweep.level == lvl) & (sweep.winner == subject)].win_share.sum())


def handbook(kind: str) -> str | None:
    """'pass', 'relabel', 'low' or None (not tested)."""
    if hb is None or kind not in set(hb.kind):
        return None
    g = hb[hb.kind == kind]
    if g.passes.all():
        return "pass"
    if not g.passes.any():
        return "relabel" if (g.overlap > 0.80).all() else "low"
    return "mixed"


def sentence(lvl: str) -> tuple[str, bool]:
    """One sentence per level; True when the top-ranked subject comes with a caveat."""
    g = R[(R.level == lvl) & R.eligible]
    if g.empty:
        return f"No {NAMES[lvl]} subject passes the current rules.", True
    top = g.iloc[0]
    test = handbook(top.kind)
    ws = win_share(top.subject, lvl)
    if test in ("relabel", "low"):
        why = ("is mostly OTH's existing programme under a new name" if test == "relabel"
               else "would need too much new teaching")
        alt = next((r for r in g.iloc[1:].itertuples() if handbook(r.kind) == "pass"), None)
        if alt is not None:
            ws_alt = win_share(alt.subject, lvl)
            extra = f" and wins {ws_alt:.0%} of alternative rule sets" if ws_alt else ""
            return (f"For the {NAMES[lvl]}, <b>{ui.e(top.subject)}</b> ranks first, but the handbook test shows it {why}. "
                    f"The runner-up <b>{ui.e(alt.subject)}</b> passes that test{extra}.", True)
        return f"For the {NAMES[lvl]}, <b>{ui.e(top.subject)}</b> ranks first, but the handbook test shows it {why}.", True
    proof = []
    if ws:
        proof.append(f"wins {ws:.0%} of 2,000 alternative rule sets")
    if test == "pass":
        proof.append("passes the handbook test")
    tail = f": it {' and '.join(proof)}" if proof else ""
    caveat = False
    if sweep is not None:
        sw = sweep[sweep.level == lvl].sort_values("win_share", ascending=False)
        if len(sw) and sw.iloc[0].winner != top.subject and ws is not None and sw.iloc[0].win_share > ws:
            tail += (f", but <b>{ui.e(sw.iloc[0].winner)}</b> wins more of the alternative rule sets "
                     f"({sw.iloc[0].win_share:.0%})")
            caveat = True
    if test is None:
        tail += "; its handbook test has not run yet"
        caveat = True
    return f"For the {NAMES[lvl]}, <b>{ui.e(top.subject)}</b> ranks first (score {top.score:.2f} of 5){tail}.", caveat


(ba, ba_c), (ma, ma_c) = sentence("BA"), sentence("MA")
story.page(1, f"<p>{ba}</p><p>{ma}</p>", tone="warn" if (ba_c or ma_c) else "good",
           how=[("database", "Collect public data", "Every study offer in Germany, student numbers, job ads and EMI's own modules."),
                ("rule", "Apply rules agreed in advance", "Remove what does not fit EMI, then score the rest on six criteria."),
                ("verified", "Check the answer", "2,000 alternative rule sets, AI topic checks and a module-by-module handbook test.")])

story.section("The two winners under the current rules",
              "The stamps show how the winner did in the three independent checks of chapter 8.")
_hb = state.ver().get("hb")


def _fit(top):
    """Handbook overlap where the handbook test ran (it decides the 40-80 % check), else the topic measure."""
    if _hb is not None and len(_hb) and (_hb.kind == top.kind).any():
        o = _hb[_hb.kind == top.kind].overlap
        txt = f"{o.min():.0%}" if round(o.min(), 2) == round(o.max(), 2) else f"{o.min():.0%}-{o.max():.0%}"
        return txt, "of its credits EMI already teaches (handbook test)"
    return f"{top.coverage:.0%}", "of its topics EMI already teaches"


cells = []
for lvl, name in [("BA", "Bachelor"), ("MA", "Master")]:
    g = R[(R.level == lvl) & R.eligible]
    if g.empty:
        cells.append(f'<div class="cc-verdict"><div class="cc-level">{name}</div>'
                     f'<div class="cc-name">None eligible</div><p>No programme passes the current rules.</p></div>')
        continue
    top = g.iloc[0]
    facts = [(f"{top.new_to_oth:.0f}", "first-years new to OTH a year"),
             _fit(top),
             (f"{int(top.within_150km)}", "similar offers within 150 km")]
    cells.append(ui.verdict(name, top.subject, top.score, top.p_first_eligible, facts, state.evidence(top.kind),
                            official_name=off["winners"].get(lvl)))
st.markdown(ui.board(*cells), unsafe_allow_html=True)

f = res["funnel"].pivot(index="stage", columns="level", values="remaining")
stages = list(res["funnel"].stage.unique())
tot = lambda i: int(f.loc[stages[i]].sum())
story.section("From hundreds of subjects to two answers",
              "Bachelor and master together. Chapter 3 shows where each subject leaves.")
st.markdown(story.shrink([(tot(0), "subject kinds in Germany"), (tot(1), "fit EMI's field"),
                          (tot(2), "have enough topic data"), (tot(3), "are not a copy of one OTH programme"),
                          (tot(4), "pass every rule"), (2, "winners, one per level")]), unsafe_allow_html=True)

story.section("The steps, in order", "Amber dots mark steps whose rules you changed in the sidebar.")
left = lambda i: f"BA {int(f.loc[stages[i], 'BA'])} left, MA {int(f.loc[stages[i], 'MA'])}"
changed_steps = {c.split(".")[0] for c in res["changed"]}
steps = [
    ("Rules", "Written before the code runs", "", False),
    ("Universe", "Subjects that fit EMI", left(2), "step1_universe" in changed_steps),
    ("Relabel", "Not a copy of one EMI programme", left(3), "step2_relabel" in changed_steps),
    ("Fit", "Share EMI already teaches", "", "step3_fit" in changed_steps),
    ("Demand", "First-years new to OTH", left(4), "step4_demand" in changed_steps),
    ("Region", "Competition near Amberg", "", "step5_region" in changed_steps),
    ("Jobs", "Job ads near Amberg", "", "step6_jobs" in changed_steps),
    ("Ranking", "Weights and Monte Carlo", "", "step7_ranking" in changed_steps),
]
st.markdown(ui.rail(steps), unsafe_allow_html=True)

story.section("The story in nine chapters", "Each page answers one question. Click to jump.")
cols = st.columns(4)
for i, (t, path, q) in enumerate(story.CHAPTERS[1:], 2):
    with cols[(i - 2) % 4]:
        st.page_link(path, label=f"{i}. {q}")

with story.details("Show the numbers: how topic matching was calibrated"):
    cal = res["calibration"]
    st.write(f"A topic counts as taught at EMI when the text match is at least tau = {cal['tau_used']:.2f}. "
             f"With that threshold OTH's own subjects come out {cal['mean_pos']:.0%} covered and unrelated subjects "
             f"{cal['mean_neg']:.0%}, so the measure separates the two groups clearly.")
    st.write("Stamps: share of 2,000 alternative rule sets the subject wins; AI topic check (share of topics two AI "
             "reviewers and a third reader confirm); handbook test (pass = 40-80 % of a real programme's credits "
             "already taught at EMI, and at most 80 % from one OTH programme).")

story.next_chapter(1)
