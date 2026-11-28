import streamlit as st

import state
import ui

res = st.session_state.res
off = state.official()
R = res["ranking"]

st.title("Which new study programme for EMI?")
st.caption("Independent cross-check for OTH Amberg-Weiden, AI Project 3")

cells = []
for lvl, name in [("BA", "Bachelor"), ("MA", "Master")]:
    g = R[(R.level == lvl) & R.eligible]
    if g.empty:
        cells.append(f'<div class="cc-verdict"><div class="cc-level">{name}</div>'
                     f'<div class="cc-name">None eligible</div><p>No programme passes the current rules.</p></div>')
        continue
    top = g.iloc[0]
    facts = [(f"{top.new_to_oth:.0f}", "first-years new to OTH a year"),
             (f"{top.coverage:.0%}", "topics EMI already teaches"),
             (f"{int(top.within_150km)}", "similar offers within 150 km")]
    cells.append(ui.verdict(name, top.subject, top.score, top.p_first_eligible, facts, state.evidence(top.kind),
                            official_name=off["winners"].get(lvl)))
st.markdown(ui.board(*cells), unsafe_allow_html=True)
st.caption("Stamps: how often the programme wins across 2,000 alternative rule sets, the AI topic check, and the "
           "module-by-module handbook test (pass = 40-80 % already taught at EMI). Details on the Verification page.")

st.subheader("How the analysis works")
f = res["funnel"].pivot(index="stage", columns="level", values="remaining")
stages = list(res["funnel"].stage.unique())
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
cal = res["calibration"]
st.caption(f"Amber dots mark steps whose rules differ from the agreed set. Of {int(f.iloc[0].BA)} bachelor and "
           f"{int(f.iloc[0].MA)} master subject kinds, the counts show how many remain after each step. "
           f"Match threshold tau {cal['tau_used']:.2f}: OTH's own subjects {cal['mean_pos']:.0%} covered, unrelated "
           f"subjects {cal['mean_neg']:.0%}.")
