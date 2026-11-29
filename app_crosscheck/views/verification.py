import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import state
import story
import ui
from study_program_intelligence.crosscheck.verify import kappa

v = state.ver()
hb, t, s = v["hb"], v["topic"], v["sweep"]
hr, tr = v["hb_rows"], v["topic_rows"]
_res = st.session_state.res
KINDS = [f"{w} | {l}" for l, w in _res["winners"].items() if w]
KINDS += [k for k in (list(dict.fromkeys(hb.kind)) if hb is not None else []) if k not in KINDS]
LV = {"BA": "bachelor", "MA": "master"}
nice = lambda k: f"{k.split(' | ')[0]} {LV[k.split(' | ')[1]]}"


def wins(kind):
    if s is None:
        return None
    subj, lvl = kind.split(" | ")
    return float(s[(s.level == lvl) & (s.winner == subj)].win_share.sum())


# ---- answer
parts = []
if hb is not None:
    for kind in KINDS:
        g = hb[hb.kind == kind]
        if not len(g):
            continue
        lo, hi = g.overlap.min(), g.overlap.max()
        rng = f"{lo:.0%}" if abs(hi - lo) < 0.005 else f"{lo:.0%}-{hi:.0%}"
        if g.passes.all():
            parts.append(f"<b>{nice(kind)}</b> passes {len(g)} of {len(g)} handbook tests ({rng} already taught at EMI)")
        elif not g.passes.any() and (g.overlap > 0.80).all():
            parts.append(f"<b>{nice(kind)}</b> fails: {rng} already taught, above the 80 % limit in every handbook")
        else:
            parts.append(f"<b>{nice(kind)}</b> passes {int(g.passes.sum())} of {len(g)} ({rng})")
        _dl = st.session_state.res["drop_log"]
        _rl = _dl[(_dl.kind == kind) & (_dl.rule == "relabel_risk_action")] if len(_dl) else _dl
        if g.passes.any() and len(_rl):
            parts[-1] += f", but it is removed: {_rl.reason.iloc[0]}"
answer = "".join(f"<p>{p_[0].upper() + p_[1:] if not p_.startswith('<') else p_}.</p>" for p_ in parts) if parts else "<p>No stored handbook-test results.</p>"
if hr is not None:
    answer += (f"<p>Two AI reviewers marked {len(hr)} modules blind and agreed on {hr.agree.mean():.0%} of them "
               f"(Cohen's kappa {kappa(hr.a, hr.b):.2f}).</p>")
story.page(8, answer, tone="good",
           how=[("casino", "Can it win at all?", "2,000 random but defensible rule sets: how often does each subject come first?"),
                ("fact_check", "Are the topic matches right?", "Two AI reviewers, blind to each other, re-mark every match."),
                ("menu_book", "Does a real degree fit?", "Real handbooks of comparable programmes, marked module by module.")])

story.section(f"{len(KINDS)} contenders, three checks", "Stored results, fixed in a protocol before they ran. They do not change with the sidebar.")
items = []
for kind in KINDS:
    g = hb[hb.kind == kind] if hb is not None else pd.DataFrame()
    w = wins(kind)
    stamps = []
    if w is not None:
        stamps.append((f"Wins {w:.0%} of rule sets", "ok" if w >= 0.5 else "warn" if w >= 0.1 else "neutral"))
    if t is not None and kind in set(t.kind):
        stamps.append((f"Topic check {t.set_index('kind').loc[kind, 'checked']:.0%}", "neutral"))
    tone = "info"
    if len(g):
        ok = int(g.passes.sum())
        stamps.append((f"Handbook {ok}/{len(g)}", "ok" if ok == len(g) else "bad" if ok == 0 else "warn"))
        tone = "ok" if ok == len(g) else "bad" if ok == 0 else "warn"
    refs = "<br>".join(f"{html.escape(r.reference.split(',')[0])}: <b>{r.overlap:.0%}</b> {'pass' if r.passes else 'fail'}"
                       for r in g.itertuples()) if len(g) else "Handbook test not run"
    items.append(dict(icon="school", title=nice(kind), body=refs, stamps=stamps, tone=tone))
st.markdown(story.cards(items, cols=3), unsafe_allow_html=True)

if hb is not None:
    story.section("The 40-80 % rule in one picture",
                  "Each dot is one real handbook. Inside the green band = enough already taught, but not a copy. "
                  "Above the dashed line = most of it from a single EMI programme.")
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0.40, x1=0.80, y0=0, y1=0.80, fillcolor=ui.GREEN, opacity=0.09, line_width=0)
    fig.add_hline(y=0.80, line_dash="dash", line_color=ui.MUTED)
    palette = dict(zip(KINDS, [ui.BLUE, "#3E8ED0", ui.RED, ui.AMBER, ui.GREEN, "#8C5BA8", "#6B7F94"]))
    for kind, g in hb.groupby("kind"):
        fig.add_scatter(x=g.overlap, y=g.one_programme, mode="markers+text", name=nice(kind),
                        text=g.reference.str.split(",").str[0],
                        textposition=["top center" if i % 2 == 0 else "bottom center" for i in range(len(g))],
                        marker=dict(size=16, color=palette.get(kind, ui.MUTED), line=dict(width=2, color="#fff")))
    fig.add_annotation(x=0.6, y=0.04, text="pass zone", showarrow=False, font=dict(color=ui.GREEN))
    fig.update_layout(height=460, xaxis=dict(range=[0, 1], tickformat=".0%", title="share of the degree EMI already teaches"),
                      yaxis=dict(range=[0, 1], tickformat=".0%", title="most from one EMI programme"),
                      legend=dict(orientation="h", y=1.08, title=None), margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

if s is not None:
    story.section("Who can win when the rules change?", "Share of 2,000 random rule sets each subject wins.")
    c = st.columns(2)
    for col, lvl, name in [(c[0], "BA", "Bachelor"), (c[1], "MA", "Master")]:
        g = s[(s.level == lvl) & (s.win_share >= 0.005)].sort_values("win_share")
        fig = go.Figure(go.Bar(x=g.win_share, y=g.winner, orientation="h", text=[f"{x:.0%}" for x in g.win_share],
                               textposition="outside", marker_color=[ui.BLUE if x == g.win_share.max() else "#9DB8D3" for x in g.win_share]))
        fig.update_layout(title=name, height=110 + 32 * len(g), margin=dict(l=10, r=30, t=40, b=10),
                          xaxis=dict(range=[0, 1.1], tickformat=".0%", title=None), yaxis_title=None)
        col.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

story.section("How much the AI reviewers agree", "Kappa above 0.8 counts as almost perfect agreement.")
nn = []
if hr is not None:
    nn += [(f"{len(hr)}", "handbook modules marked", ""), (f"{kappa(hr.a, hr.b):.2f}", "kappa, handbook test", f"{hr.agree.mean():.0%} agreement")]
if tr is not None:
    nn += [(f"{len(tr)}", "topic matches re-marked", ""), (f"{kappa(tr.a, tr.b):.2f}", "kappa, topic check", f"{tr.agree.mean():.0%} agreement")]
if nn:
    st.markdown(story.nums(nn, cols=len(nn)), unsafe_allow_html=True)

from study_program_intelligence.crosscheck import spotcheck as SC
sc = SC.summary()
story.section("The human spot check", "A person marks a blind sample of the AI's module verdicts. The only check "
                                      "that does not rely on AI.")
if sc["status"] in ("done", "partial"):
    st.markdown(story.nums([(f"{sc['marked']} / {sc['rows']}", "modules marked by Poovallal", ""),
                            (f"{sc['agreement']:.0%}", "same verdict as the AI", ""),
                            (f"{sc['kappa']:.2f}", "kappa, human vs AI", ""),
                            (f"{sc['covered_agreement']:.0%}", "agree on 'covered' or not", "what moves the overlap")],
                           cols=4), unsafe_allow_html=True)
else:
    st.markdown(story.cards([dict(icon="schedule", title="Pending: planned for the Christmas break", tone="warn",
        body=f"{sc.get('rows', 0)} modules, blind (the AI verdicts are not in the sheet). The page fills in by itself "
             "once the sheet is saved with verdicts.")], cols=1), unsafe_allow_html=True)

with story.details("Show the numbers: handbook test"):
    if hb is not None and hr is not None:
        h = hb.copy()
        h["result"] = h.passes.map({True: "passes", False: "fails"})
        st.dataframe(h[["kind", "reference", "result", "compulsory_overlap", "overlap", "overlap_worst_electives",
                        "overlap_best_electives", "new_teaching_credits", "one_programme", "one_programme_name"]],
                     hide_index=True, width="stretch",
                     column_config={**{c_: st.column_config.NumberColumn(format="percent") for c_ in
                                       ["compulsory_overlap", "overlap", "overlap_worst_electives",
                                        "overlap_best_electives", "one_programme"]},
                                    "new_teaching_credits": st.column_config.NumberColumn("new teaching (credits)", format="%.0f"),
                                    "overlap_worst_electives": "worst elective choice",
                                    "overlap_best_electives": "best elective choice"})
        st.caption("Modules are marked covered (EMI teaches at least two thirds), partly, new, or unclear (thesis, "
                   "internship, placeholder). Electives count at the average mark of the listed electives.")
        ref = st.selectbox("Show the modules of", sorted(hr.reference.unique()))
        st.dataframe(hr[hr.reference == ref][["title", "ects", "type", "a", "b", "final", "final_mod", "settled_by"]].rename(
            columns={"a": "reviewer A", "b": "reviewer B", "final_mod": "EMI modules"}), hide_index=True, width="stretch")

with story.details("Show the numbers: topic check"):
    if t is not None and tr is not None:
        st.dataframe(t[["kind", "rows", "unclear_rows", "auto_coverage", "checked", "checked_strict", "one_programme",
                        "one_programme_name"]], hide_index=True, width="stretch",
                     column_config={c_: st.column_config.NumberColumn(format="percent")
                                    for c_ in ["auto_coverage", "checked", "checked_strict", "one_programme"]})
        st.caption("Limit: IT-Sicherheit has only 7-9 catalogue topics, too few to judge; the handbook test decides.")
        kind = st.selectbox("Show the verdicts for", sorted(tr.kind.unique()))
        st.dataframe(tr[tr.kind == kind][["topic", "a", "b", "final", "final_mod", "settled_by"]].rename(
            columns={"a": "reviewer A", "b": "reviewer B", "final_mod": "EMI module"}), hide_index=True, width="stretch")

if sc["status"] in ("done", "partial"):
    with story.details("Show the numbers: human spot check"):
        st.dataframe(sc["confusion"], width="stretch")
        st.dataframe(sc["by_kind"].rename(columns={"mean": "agreement", "size": "rows"}), hide_index=True, width="stretch")

with story.details("Known limits"):
    st.markdown("""
- AI reviewers read module descriptions, not lectures. The human spot check is the only fully independent check; it is planned for the Christmas break.
- The third reader ran on the same model as reviewer A (Opus) and sided with A in most cases; the cautious values
  before the third reader are reported in the decision log and also pass/fail the same way.
- Cyber-security master references (Deggendorf, Aalen) are part-time programmes: the nearest full-time ones do not
  exist within 150 km. Decided before marking (decision log 2026-11-24).
- The topic check covers the contenders and their batch neighbours (12 programme kinds), not all 58.
""")

story.next_chapter(8)
