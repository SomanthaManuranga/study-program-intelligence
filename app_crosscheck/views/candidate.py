import html

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import state
import story
import ui
from study_program_intelligence.crosscheck.common import EMI_PROGRAMME_NAMES

res, prep = st.session_state.res, state.current_prep()
K = res["kinds"].set_index("kind")
R = res["ranking"].set_index("kind")
short = res["ranking"][res["ranking"].shortlist].kind.tolist()
opts = short + sorted(set(K.index) - set(short))
default = res["ranking"][res["ranking"].eligible].kind.iloc[0]
if st.session_state.get("cand_kind") not in opts:
    st.session_state.cand_kind = default
kind = st.session_state.cand_kind
x = K.loc[kind]
subj, lvl = kind.split(" | ")
lv = {"BA": "bachelor", "MA": "master"}[lvl]
reasons = res["drop_log"][res["drop_log"].kind == kind].reason.tolist()

# ---- the answer sentence
facts = []
if not pd.isna(x.coverage):
    facts.append(f"EMI already teaches <b>{x.coverage:.0%}</b> of its topics")
if not pd.isna(x.new_to_oth):
    facts.append(f"about <b>{x.new_to_oth:.0f}</b> first-years a year would be new to OTH")
facts.append(f"<b>{int(x.within_150km)}</b> similar offers exist within 150 km")
if kind in R.index:
    r = R.loc[kind]
    head = (f"<b>{html.escape(subj)}</b> ({lv}) is rank <b>{int(r['rank'])}</b> with a score of {r.score:.2f}"
            + ("" if x.eligible else ", but it is not eligible") + ". ")
else:
    head = f"<b>{html.escape(subj)}</b> ({lv}) does not reach the ranking. "
answer = head + "; ".join(facts) + "."
if reasons:
    answer += f"</p><p>Why it drops out: {html.escape(reasons[0])}."
story.page(5, answer, tone="good" if (kind in R.index and x.eligible) else "warn",
           how=[("list", "Take its topics", "The focus topics that German universities list for this subject."),
                ("join", "Find the EMI module for each", "Text matching against every module description in EMI's handbooks."),
                ("donut_large", "Count what is covered", "Share of topics EMI already teaches, and who teaches it today.")])

st.selectbox("Choose a subject (the shortlist comes first)", opts, key="cand_kind")
stamps = state.evidence(kind)
if stamps:
    st.markdown('<div class="cc-stamps">' + "".join(ui.stamp(t, tn) for t, tn in stamps) + "</div>", unsafe_allow_html=True)

story.section("In five numbers")
st.markdown(story.nums([
    (state.fmt_pct(x.coverage), "of its topics EMI already teaches", f"+{state.fmt_pct(x.near)} nearly"),
    (state.fmt_pct(x.max_one_programme), "comes from one EMI programme", "above 80 % = a copy"),
    ("" if pd.isna(x.new_to_oth) else f"{x.new_to_oth:.0f}", "first-years a year new to OTH", "demand estimate"),
    (f"{int(x.within_150km)}", "similar offers within 150 km", "competition"),
    ("" if pd.isna(x.jobs_100km) else f"{int(x.jobs_100km)}", "job ads within 100 km", "Federal Employment Agency"),
], cols=5), unsafe_allow_html=True)
if x.relabel_risk:
    st.caption(f"Relabel risk: OTH already runs {x.oth_programmes_same_subject}.")

tau = res["calibration"]["tau_used"]
nr = st.session_state.rules["step3_fit"]["near_ratio"]
tp = prep.topics[kind]
if not tp:
    st.info("No focus topics in the catalogue for this subject.")
else:
    best = prep.best_all[kind]
    status = np.where(best >= tau, "covered", np.where(best >= nr * tau, "nearly", "not covered"))
    story.section("Topic by topic", "Green: an EMI module covers it. Light: nearly. Grey: new teaching needed. "
                                    "Hover a topic for the matching module.")
    groups = []
    for label, key, tone in [("Covered", "covered", "ok"), ("Nearly covered", "nearly", "out"), ("Not covered", "not covered", "out")]:
        items = [(a, f"{m} ({p})") for (a, _), s, (m, p) in zip(tp, status, prep.best_module[kind]) if s == key]
        groups.append((label, f"{len(items)} topic" + ("s" if len(items) != 1 else ""), items, tone))
    st.markdown(story.chips(groups), unsafe_allow_html=True)

    w = np.array([n for _, n in tp], float)
    per = [(w * (prep.best_prog[kind][:, j] >= tau)).sum() / w.sum() for j in range(len(prep.programmes))]
    pp = pd.DataFrame({"p": [EMI_PROGRAMME_NAMES.get(p, p) for p in prep.programmes], "share": per})
    pp = pp[pp.share > 0].sort_values("share")
    if len(pp):
        lim = st.session_state.rules["step2_relabel"]["max_one_programme"]
        story.section("Which EMI programme already teaches it",
                      f"Share of its topics each programme covers on its own. Past the line ({lim:.0%}) it would be a copy.")
        fig = go.Figure(go.Bar(x=pp.share, y=pp.p, orientation="h", text=[f"{v:.0%}" for v in pp.share], textposition="outside",
                               marker_color=[ui.RED if v > lim else "#3E8ED0" for v in pp.share]))
        fig.add_vline(x=lim, line_dash="dash", line_color=ui.MUTED)
        fig.update_layout(height=90 + 30 * len(pp), margin=dict(l=10, r=30, t=10, b=10), xaxis=dict(range=[0, 1.05], tickformat=".0%"),
                          yaxis_title=None)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

if tp and not state.PUBLIC:
    L = prep.tt["link"]
    covered = [i for i in range(len(tp)) if prep.tt["best_all"][kind][i] >= tau]
    idx = [prep.tt["best_idx"][kind][i] for i in covered]
    rows = L.iloc[sorted(set(idx))] if idx else L.iloc[0:0]
    lect = sorted({y.strip() for v in rows.lecturers for y in str(v).split(";") if y.strip()})
    rooms = sorted({y.strip() for v in rows.rooms for y in str(v).split(";") if y.strip()})
    labs = state.lab_rooms()
    story.section("Who teaches it today", "From this semester's timetables. Lecturers appear only as codes.")
    st.markdown(story.nums([
        (f"{len(covered)} / {len(tp)}", "topics taught in scheduled modules", ""),
        (f"{len(lect)}", "lecturers already teaching them", "one or two = a staffing risk"),
        (f"{len([r_ for r_ in rooms if r_ in labs])}", "lab rooms in use for them", ""),
    ], cols=3), unsafe_allow_html=True)

with story.details("Show the numbers: topic matches and timetable modules"):
    if tp:
        t = pd.DataFrame({"topic": [a for a, _ in tp], "offers listing it": [n for _, n in tp], "status": status,
                          "similarity": best.round(3), "best EMI module": [m for m, _ in prep.best_module[kind]],
                          "programme": [p for _, p in prep.best_module[kind]]})
        st.dataframe(t, hide_index=True, width="stretch", height=360,
                     column_config={"similarity": st.column_config.ProgressColumn(min_value=0, max_value=max(0.5, best.max()), format="%.2f")})
        st.caption(f"Covered = text similarity ≥ tau ({tau:.2f}); nearly = ≥ {nr:.0%} of tau.")
    if tp and not state.PUBLIC:
        st.dataframe(rows[["title", "tt_module", "semesters", "lecturers", "rooms"]].rename(
            columns={"title": "handbook module", "tt_module": "timetable module"}), hide_index=True, width="stretch")
    soma = state.somantha()
    if soma is not None:
        ids = [k_ for k_, s in state.SOMA_SUBJECT.items() if s == subj]
        g = soma["gate"][soma["gate"].type.isin(ids) & (soma["gate"].level == lv)]
        for _, row in g.iterrows():
            st.markdown(f"**Handbook test (Somantha):** type {row.type}: overlap {row['overlap (mean)']:.0%} "
                        f"(range {row['overlap low']:.0%}-{row['overlap high']:.0%}), most from one programme "
                        f"{row['largest share from one programme']:.0%}, about {row['professor-equivalents (mean)']:.1f} "
                        f"professor-equivalents of new teaching → **{row.verdict}**")

story.next_chapter(5)
