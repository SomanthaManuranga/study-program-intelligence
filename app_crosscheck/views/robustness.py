import copy
import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import state
import story
import ui

rules, res = st.session_state.rules, st.session_state.res
R = res["ranking"]
base = res["winners"]
LV = {"BA": "bachelor", "MA": "master"}
NAME = {"demand": "student demand", "labour": "job market", "fit": "fit with EMI", "feasibility": "feasibility",
        "differentiation": "few competitors", "regional": "regional need"}

scen = [
    ("Relabel risk: flag instead of drop", "content_copy", lambda r: r["step2_relabel"].update(relabel_risk_action="flag")),
    ("Handbook test can only remove", "menu_book", lambda r: r["step3_fit"].update(handbook_check="drop")),
    ("Handbook test ignored", "menu_book", lambda r: r["step3_fit"].update(handbook_check="off")),
    ("Below-band subjects dropped", "filter_alt", lambda r: r["step3_fit"].update(below_band_action="drop")),
    ("Looser topic matching (tau 0.10)", "tune", lambda r: r["step3_fit"].update(tau=0.10)),
    ("Stricter topic matching (tau 0.20)", "tune", lambda r: r["step3_fit"].update(tau=0.20)),
    ("Less cannibalisation (alpha 0.25)", "groups", lambda r: r["step4_demand"].update(alpha=0.25)),
    ("More cannibalisation (alpha 0.75)", "groups", lambda r: r["step4_demand"].update(alpha=0.75)),
    ("Minimum cohort 30 instead of 20", "group_add", lambda r: r["step4_demand"].update(min_cohort=30)),
    ("Competition within 100 km", "map", lambda r: r["step5_region"].update(competition_radius_km=100)),
    ("Job ads from all of Germany", "work", lambda r: r["step6_jobs"].update(job_region="germany")),
    ("Equal weights", "balance", lambda r: r["step7_ranking"].update(weights={c: 1.0 for c in state.CRITERIA})),
    ("Demand weight doubled", "trending_up", lambda r: r["step7_ranking"]["weights"].update(demand=r["step7_ranking"]["weights"]["demand"] * 2)),
]
rows = []
for label, ic, f in scen:
    rr = copy.deepcopy(rules)
    f(rr)
    w = state.results(rr, quiet=True)["winners"]
    rows.append({"change": label, "icon": ic, "Bachelor winner": w.get("BA"), "Master winner": w.get("MA")})
t = pd.DataFrame(rows)
kept = {l: int((t[f"{n} winner"] == base.get(l)).sum()) for l, n in (("BA", "Bachelor"), ("MA", "Master"))}
loo = res["loo"].pivot(index="left_out", columns="level", values="winner")
loo_kept = {l: int((loo[l] == base.get(l)).sum()) for l in ("BA", "MA") if l in loo}
p1 = {l: R[(R.level == l) & R.eligible].p_first_eligible.max() for l in ("BA", "MA")}

answer = "".join(
    f"<p><b>{html.escape(str(base.get(l)))}</b> stays the {LV[l]} winner in <b>{kept[l]} of {len(t)}</b> one-rule changes, "
    f"{loo_kept.get(l, 0)} of {len(loo)} times when one criterion is left out, and in {p1[l]:.0%} of random weightings.</p>"
    for l in ("BA", "MA"))
weak = min(kept.values()) / len(t)
story.page(7, answer, tone="good" if weak >= 0.7 else "warn",
           how=[("casino", "Shake the weights", f"{rules['step7_ranking']['mc_draws']:,} random weightings around the agreed ones."),
                ("remove_circle", "Leave one criterion out", "Is the winner carried by a single criterion?"),
                ("tune", "Change one rule at a time", f"{len(t)} plausible alternatives to the agreed rules.")])

story.section("1. Random weights: who wins how often?", "Share of random weightings in which each subject comes first.")
c = st.columns(2)
for col, lvl, name in [(c[0], "BA", "Bachelor"), (c[1], "MA", "Master")]:
    g = R[(R.level == lvl) & R.eligible & (R.p_first_eligible > 0.005)].sort_values("p_first_eligible")
    fig = go.Figure(go.Bar(x=g.p_first_eligible, y=g.subject, orientation="h", text=[f"{v:.0%}" for v in g.p_first_eligible],
                           textposition="outside",
                           marker_color=[ui.BLUE if s == base.get(lvl) else "#9DB8D3" for s in g.subject]))
    fig.update_layout(title=name, height=110 + 34 * len(g), margin=dict(l=10, r=30, t=40, b=10),
                      xaxis=dict(range=[0, 1.1], tickformat=".0%", title=None), yaxis_title=None)
    col.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

story.section("2. Leave one criterion out", "Each card removes one criterion and ranks again.")
items = []
for crit, r in loo.iterrows():
    yn = [(f"{LV[l].capitalize()}: {r[l]}", r[l] == base.get(l)) for l in ("BA", "MA") if l in loo]
    items.append(dict(icon="remove_circle", title=f"Without {NAME.get(crit, crit)}", yn=yn,
                      tone="ok" if all(ok for _, ok in yn) else "warn"))
st.markdown(story.cards(items, cols=3), unsafe_allow_html=True)

story.section("3. Change one rule at a time",
              f"Green tick = same winner as now ({base.get('BA')} / {base.get('MA')}).")
items = []
for r in t.itertuples():
    yn = [(f"Bachelor: {r._3}", r._3 == base.get("BA")), (f"Master: {r._4}", r._4 == base.get("MA"))]
    items.append(dict(icon=r.icon, title=r.change, yn=yn, tone="ok" if all(ok for _, ok in yn) else "warn"))
st.markdown(story.cards(items, cols=3), unsafe_allow_html=True)

with story.details("Show the numbers"):
    r7 = rules["step7_ranking"]
    st.caption(f"{r7['mc_draws']:,} random weight sets (Dirichlet, concentration {r7['dirichlet_concentration']}) around the "
               "chosen weights; only eligible programmes compete.")
    st.dataframe(loo, width="stretch")
    st.dataframe(t.drop(columns=["icon"]), hide_index=True, width="stretch")

story.next_chapter(7)
