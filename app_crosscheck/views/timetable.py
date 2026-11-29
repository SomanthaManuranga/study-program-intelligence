import copy
import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import state
import story
import ui
from study_program_intelligence.crosscheck.common import EMI_PROGRAMME_NAMES

rules, prep = st.session_state.rules, state.current_prep()
hb_rules, tt_rules = copy.deepcopy(rules), copy.deepcopy(rules)
hb_rules["step3_fit"]["module_basis"], tt_rules["step3_fit"]["module_basis"] = "handbook", "timetable"
hb, tt = state.results(hb_rules, quiet=True), state.results(tt_rules, quiet=True)
LV = {"BA": "bachelor", "MA": "master"}

H, T = hb["kinds"].set_index("kind"), tt["kinds"].set_index("kind")
same = {l: hb["winners"].get(l) == tt["winners"].get(l) for l in ("BA", "MA")}
lost_n = int((H.eligible & ~T.eligible.reindex(H.index, fill_value=False)).sum())
if all(same.values()):
    answer = (f"Yes. Counting only modules on this year's timetables, the winners stay "
              f"<b>{html.escape(str(hb['winners'].get('BA')))}</b> (bachelor) and "
              f"<b>{html.escape(str(hb['winners'].get('MA')))}</b> (master).")
else:
    parts = [f"the {LV[l]} winner changes from <b>{html.escape(str(hb['winners'].get(l)))}</b> to "
             f"<b>{html.escape(str(tt['winners'].get(l)))}</b>" for l in ("BA", "MA") if not same[l]]
    answer = "Partly. Counting only modules on this year's timetables, " + " and ".join(parts) + "."
answer += (f" {lost_n} subject{'s' if lost_n != 1 else ''} lose{'s' if lost_n == 1 else ''} eligibility "
           "because some of their topics are taught only in modules not running this year." if lost_n else "")
story.page(6, answer, tone="good" if all(same.values()) else "warn",
           how=[("menu_book", "Handbook: what EMI may teach", "Every module in the official handbooks. This is the official basis."),
                ("calendar_month", "Timetable: what EMI teaches now", "Only modules scheduled in WS 2026/27 and SS 2026."),
                ("compare_arrows", "Run both and compare", "Same rules, two module lists. Where do the answers differ?")])

story.section("The winners under both views")
items = []
for l in ("BA", "MA"):
    a, b = hb["winners"].get(l), tt["winners"].get(l)
    items.append(dict(icon="check_circle" if same[l] else "swap_horiz", title=f"{LV[l].capitalize()} winner",
                      big=html.escape(str(a)) if same[l] else f"{html.escape(str(a))} → {html.escape(str(b))}",
                      body="Same with the handbook and with the timetable." if same[l]
                      else "Handbook winner first, timetable winner second.", tone="ok" if same[l] else "warn"))
st.markdown(story.cards(items, cols=2), unsafe_allow_html=True)

if state.PUBLIC:
    st.info("The subject-by-subject comparison uses the internal timetables and is shown only in the local app.")
    story.next_chapter(6)
    st.stop()

HR, TR = hb["ranking"].set_index("kind"), tt["ranking"].set_index("kind")
reason_tt = tt["first_reason"].set_index("kind").reason
tau_h, tau_t = hb["calibration"]["tau_used"], tt["calibration"]["tau_used"]
rows = []
for kind in H.index[H.ranked | T.ranked]:
    tp = prep.topics[kind]
    if not tp:
        continue
    lost = [f"{tp[i][0]} → {prep.best_module[kind][i][0]}" for i in range(len(tp))
            if prep.best_all[kind][i] >= tau_h and prep.tt["best_all"][kind][i] < tau_t]
    st_h = (f"rank {int(HR.loc[kind, 'rank'])}" + ("" if H.loc[kind, "eligible"] else ", not eligible")) if kind in HR.index else "removed"
    st_t = (f"rank {int(TR.loc[kind, 'rank'])}" + ("" if T.loc[kind, "eligible"] else ", not eligible")) if kind in TR.index else "removed"
    why = "; ".join(lost[:4]) + (f" (+{len(lost) - 4} more)" if len(lost) > 4 else "")
    if H.loc[kind, "eligible"] and not T.loc[kind, "eligible"]:
        why = reason_tt.get(kind, "") + (" · topics lost: " + why if why else "")
    rows.append({"kind": kind, "subject": kind.split(" | ")[0], "level": H.loc[kind, "level"], "handbook": st_h, "timetable": st_t,
                 "coverage handbook": H.loc[kind, "coverage"], "coverage timetable": T.loc[kind, "coverage"],
                 "eligible change": ("survives both" if H.loc[kind, "eligible"] and T.loc[kind, "eligible"] else
                                     "fails with timetable" if H.loc[kind, "eligible"] else
                                     "only with timetable" if T.loc[kind, "eligible"] else "fails both"),
                 "why (topics covered only by modules not scheduled)": why})
d = pd.DataFrame(rows).sort_values(["level", "coverage handbook"], ascending=[True, False])
d["drop"] = d["coverage handbook"] - d["coverage timetable"]


COLS = {"survives both": ui.GREEN, "fails with timetable": ui.RED, "only with timetable": ui.AMBER, "fails both": "#AEBBCB"}
for tab, lvl in zip(st.tabs(["Bachelor", "Master"]), ["BA", "MA"]):
    with tab:
        v = d[(d.level == lvl) & (d["eligible change"] != "fails both")].head(20)
        story.section("Coverage: handbook against timetable",
                      "Light dot = handbook, dark dot = timetable. A long line means many topics are taught only in "
                      "modules that are not running this year.")
        fig = go.Figure()
        for sj, a, b in zip(v.subject, v["coverage handbook"], v["coverage timetable"]):
            fig.add_shape(type="line", x0=a, x1=b, y0=sj, y1=sj, line=dict(color="#C9D3DE", width=5))
        fig.add_scatter(x=v["coverage handbook"], y=v.subject, mode="markers", name="handbook",
                        marker=dict(size=13, color="#9DB8D3", line=dict(width=2, color="#fff")))
        for status, col in COLS.items():
            s = v[v["eligible change"] == status]
            if len(s):
                fig.add_scatter(x=s["coverage timetable"], y=s.subject, mode="markers", name=f"timetable: {status}",
                                marker=dict(size=13, color=col, line=dict(width=2, color="#fff")))
        band = rules["step3_fit"]
        fig.add_vrect(x0=band["band_low"], x1=band["band_high"], fillcolor=ui.GREEN, opacity=0.06, line_width=0)
        fig.update_layout(height=120 + 28 * len(v), margin=dict(l=10, r=10, t=10, b=10),
                          xaxis=dict(range=[0, 1.02], tickformat=".0%", title="share of topics EMI teaches"),
                          yaxis=dict(autorange="reversed", title=None), legend=dict(orientation="h", y=1.08, title=None))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

L = prep.tt["link"]
q = L.assign(programme=L.programme_id.map(EMI_PROGRAMME_NAMES)).groupby("programme").agg(
    modules=("title", "size"), scheduled=("scheduled", "mean"),
    unsure=("how", lambda s: int((s == "unsure").sum())),
    not_scheduled_lectures=("scheduled", lambda s: int((~s & ~L.loc[s.index, "structural"]).sum())))
story.section("How much of each handbook is on the timetable",
              "Thesis, internship and elective placeholders are never scheduled, so no programme reaches 100 %.")
qs = q.sort_values("scheduled")
fig = go.Figure(go.Bar(x=qs.scheduled, y=qs.index, orientation="h", text=[f"{x:.0%}" for x in qs.scheduled],
                       textposition="outside", marker_color="#3E8ED0"))
fig.update_layout(height=90 + 26 * len(qs), margin=dict(l=10, r=30, t=10, b=10), xaxis=dict(range=[0, 1.08], tickformat=".0%"),
                  yaxis_title=None)
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with story.details("Show the numbers: every subject, both views"):
    f1, f2 = st.columns([1, 2])
    lvl = f1.radio("Level", ["BA", "MA"], horizontal=True)
    show = f2.multiselect("Show", ["survives both", "fails with timetable", "only with timetable", "fails both"],
                          default=["survives both", "fails with timetable", "only with timetable"])
    v = d[(d.level == lvl) & d["eligible change"].isin(show)]
    st.dataframe(v.drop(columns=["level", "subject"]), hide_index=True, width="stretch", height=420,
                 column_config={"coverage handbook": st.column_config.NumberColumn(format="percent"),
                                "coverage timetable": st.column_config.NumberColumn(format="percent"),
                                "drop": st.column_config.NumberColumn("coverage lost", format="percent")})
    st.caption(f"tau: handbook {tau_h:.2f}, timetable {tau_t:.2f} (each calibrated on its own module set). Decided before "
               "the run: the handbook stays official, because some electives run only every other year.")
    st.dataframe(q.sort_values("scheduled"), width="stretch",
                 column_config={"scheduled": st.column_config.ProgressColumn("share scheduled", format="percent", min_value=0, max_value=1),
                                "not_scheduled_lectures": "not scheduled (excl. thesis, internship, electives)"})
    st.caption("Linked by exact title, then by module code, then by a close title. Applied Research (MA) is barely in "
               "these two timetables, so the stricter check is unfair to it.")
    st.write("Matches to check by hand (unsure)")
    st.dataframe(L[L.how == "unsure"][["programme_id", "title", "tt_module", "match_score"]], hide_index=True, width="stretch")
    st.write("All handbook modules not found in the timetable")
    st.dataframe(L[~L.scheduled][["programme_id", "title", "structural"]], hide_index=True, width="stretch")

story.next_chapter(6)
