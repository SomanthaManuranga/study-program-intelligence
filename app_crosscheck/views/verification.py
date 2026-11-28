import pandas as pd
import plotly.express as px
import streamlit as st

import state

v = state.ver()
st.title("Verification")
st.write("Three checks of the automatic analysis, fixed in a protocol before they ran "
         "(docs/crosscheck/verification_protocol.md). Stored results: they do not change with the sidebar.")

# ---------------------------------------------------------------- summary
hb, t = v["hb"], v["topic"]
st.subheader("Result in one table")
rows = []
for kind in ["IT-Sicherheit | BA", "IT-Sicherheit | MA", "Informatik | BA", "Informatik | MA"]:
    s = v["sweep"]; subj, lvl = kind.split(" | ")
    win = s[(s.level == lvl) & (s.winner == subj)].win_share.sum() if s is not None else None
    tk = t.set_index("kind").loc[kind] if t is not None and kind in set(t.kind) else None
    g = hb[hb.kind == kind] if hb is not None else pd.DataFrame()
    rows.append({"programme": kind, "wins in sweep": win,
                 "topic check (AI)": None if tk is None else tk.checked,
                 "handbook overlap": " / ".join(f"{x:.0%}" for x in g.overlap) if len(g) else "",
                 "handbook test": f"{int(g.passes.sum())}/{len(g)} pass" if len(g) else "not run",
                 "badges": state.badge_text(kind)})
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch",
             column_config={"wins in sweep": st.column_config.NumberColumn(format="percent"),
                            "topic check (AI)": st.column_config.NumberColumn(format="percent")})
st.info("Rule for the final programme: 40-80 % of its content already taught at EMI, at most 80 % from one EMI "
        "programme. IT-Sicherheit passes all four reference handbooks; Informatik BA is above 80 % at both "
        "(a relabel); Informatik MA passes one and fails one.", icon="📌")

tab1, tab2, tab3 = st.tabs(["1 · Sweep (who can win?)", "2 · Topic check", "3 · Handbook test"])

# ---------------------------------------------------------------- sweep
with tab1:
    st.write("2,000 random but defensible rule sets. How often each programme comes first.")
    s = v["sweep"]
    if s is None:
        st.warning("No sweep results found.")
    else:
        c = st.columns(2)
        for col, lvl, name in [(c[0], "BA", "Bachelor"), (c[1], "MA", "Master")]:
            g = s[(s.level == lvl) & (s.win_share >= 0.005)].sort_values("win_share")
            fig = px.bar(g, x="win_share", y="winner", orientation="h", text_auto=".0%", title=name, range_x=[0, 1])
            fig.update_layout(height=120 + 28 * len(g), margin=dict(l=10, r=10, t=40, b=10), xaxis_tickformat=".0%",
                              xaxis_title="share of rule sets won", yaxis_title=None)
            col.plotly_chart(fig, width="stretch")
        st.caption("Programmes winning at least 2 % went to the handbook test (protocol). The official rules are one "
                   "of many defensible settings; this shows how much the answer depends on them.")

# ---------------------------------------------------------------- topic check
with tab2:
    st.write("Each focus topic from the catalogue, judged by two blind AI reviewers (Opus and Sonnet) against EMI's "
             "module descriptions; a third reader settles disagreements.")
    tr = v["topic_rows"]
    if t is None or tr is None:
        st.warning("No topic-check results found.")
    else:
        from study_program_intelligence.crosscheck.verify import kappa
        c = st.columns(3)
        c[0].metric("Rows marked", len(tr))
        c[1].metric("Reviewers agree", f"{tr.agree.mean():.0%}")
        c[2].metric("Cohen's kappa", f"{kappa(tr.a, tr.b):.2f}")
        tt = t[["kind", "rows", "unclear_rows", "auto_coverage", "checked", "checked_strict", "one_programme",
                "one_programme_name"]]
        st.dataframe(tt, hide_index=True, width="stretch",
                     column_config={c_: st.column_config.NumberColumn(format="percent")
                                    for c_ in ["auto_coverage", "checked", "checked_strict", "one_programme"]})
        st.caption("Limit: IT-Sicherheit has only 7-9 catalogue topics, too few to judge; the handbook test decides.")
        kind = st.selectbox("Show the verdicts for", sorted(tr.kind.unique()))
        st.dataframe(tr[tr.kind == kind][["topic", "a", "b", "final", "final_mod", "settled_by"]].rename(
            columns={"a": "reviewer A", "b": "reviewer B", "final_mod": "EMI module"}), hide_index=True, width="stretch")

# ---------------------------------------------------------------- handbook test
with tab3:
    st.write("Real module handbooks of comparable programmes elsewhere, marked module by module: covered (EMI "
             "teaches at least two thirds), partly, new, or unclear (thesis, internship, placeholder).")
    hr = v["hb_rows"]
    if hb is None or hr is None:
        st.warning("No handbook-test results found.")
    else:
        from study_program_intelligence.crosscheck.verify import kappa
        c = st.columns(3)
        c[0].metric("Modules marked", len(hr))
        c[1].metric("Reviewers agree", f"{hr.agree.mean():.0%}")
        c[2].metric("Cohen's kappa", f"{kappa(hr.a, hr.b):.2f}")
        h = hb.copy()
        h["result"] = h.passes.map({True: "✅ passes", False: "❌ fails"})
        st.dataframe(h[["kind", "reference", "result", "compulsory_overlap", "overlap", "overlap_worst_electives",
                        "overlap_best_electives", "new_teaching_credits", "one_programme", "one_programme_name"]],
                     hide_index=True, width="stretch",
                     column_config={**{c_: st.column_config.NumberColumn(format="percent") for c_ in
                                       ["compulsory_overlap", "overlap", "overlap_worst_electives",
                                        "overlap_best_electives", "one_programme"]},
                                    "new_teaching_credits": st.column_config.NumberColumn("new teaching (credits)", format="%.0f"),
                                    "overlap_worst_electives": "worst elective choice",
                                    "overlap_best_electives": "best elective choice"})
        fig = px.scatter(h, x="overlap", y="one_programme", color="kind", text=h.reference.str.split(",").str[0],
                         range_x=[0, 1], range_y=[0, 1])
        fig.add_vrect(x0=0.40, x1=0.80, fillcolor="green", opacity=0.08, line_width=0)
        fig.add_hline(y=0.80, line_dash="dash")
        fig.update_traces(textposition="top center")
        fig.update_layout(height=420, xaxis_tickformat=".0%", yaxis_tickformat=".0%", xaxis_title="overlap with EMI",
                          yaxis_title="most from one EMI programme", legend_title=None, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch")
        st.caption("Green band = agreed 40-80 %. Electives: the credits a student must take count at the average "
                   "mark of the listed electives; best/worst choice shown as a range.")
        ref = st.selectbox("Show the modules of", sorted(hr.reference.unique()))
        st.dataframe(hr[hr.reference == ref][["title", "ects", "type", "a", "b", "final", "final_mod", "settled_by"]].rename(
            columns={"a": "reviewer A", "b": "reviewer B", "final_mod": "EMI modules"}), hide_index=True, width="stretch")

with st.expander("Known limits"):
    st.markdown("""
- AI reviewers read module descriptions, not lectures. Your human spot check is the only fully independent check.
- The third reader ran on the same model as reviewer A (Opus) and sided with A in most cases; the cautious values
  before the third reader are reported in the decision log and also pass/fail the same way.
- Cyber-security Master references (Deggendorf, Aalen) are part-time programmes: the nearest full-time ones do not
  exist within 150 km. Decided before marking (decision log 2026-11-24).
- The topic check covers the contenders and their batch neighbours (12 programme kinds), not all 58.
""")
