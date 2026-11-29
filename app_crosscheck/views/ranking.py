import html

import plotly.graph_objects as go
import streamlit as st

import state
import story
import ui

res, off = st.session_state.res, state.official()
R = res["ranking"]
rules = st.session_state.rules
w = rules["step7_ranking"]["weights"]
tot = sum(w.values()) or 1
CRIT = state.CRITERIA
NAME = {"demand": "Student demand", "labour": "Job market", "fit": "Fit with EMI", "feasibility": "Feasibility",
        "differentiation": "Few competitors", "regional": "Regional need"}
nm = lambda c: NAME.get(c, c)
COL = dict(zip(CRIT, ["#1F4E79", "#3E8ED0", "#2E7D5B", "#B7791F", "#8C5BA8", "#6B7F94"]))
LV = {"BA": "bachelor", "MA": "master"}


def pts(row, c):
    return row[f"s_{c}"] * w[c] / tot


def duel(lvl):
    g = R[(R.level == lvl) & R.eligible]
    if len(g) < 2:
        return None
    a, b = g.iloc[0], g.iloc[1]
    d = {c: pts(a, c) - pts(b, c) for c in CRIT}
    return a, b, max(d, key=d.get), min(d, key=d.get), d


def sentence(lvl):
    x = duel(lvl)
    if x is None:
        return f"<p>Fewer than two {LV[lvl]} subjects are eligible, so there is no race.</p>"
    a, b, best, worst, d = x
    s = (f"<p>In the {LV[lvl]}, <b>{html.escape(a.subject)}</b> ({a.score:.2f}) beats <b>{html.escape(b.subject)}</b> "
         f"({b.score:.2f}). Its lead comes from <b>{nm(best).lower()}</b>")
    s += f"; {html.escape(b.subject)} is stronger on {nm(worst).lower()}." if d[worst] < 0 else "."
    return s + f" It comes first in {a.p_first_eligible:.0%} of random weightings.</p>"


story.page(4, sentence("BA") + sentence("MA"),
           how=[("star_rate", "Score six criteria", "Each subject gets 1 to 5 per criterion, compared with the other subjects of its level."),
                ("balance", "Weigh them", "The weights below were agreed before the analysis ran."),
                ("casino", "Vary the weights", f"{rules['step7_ranking']['mc_draws']:,} random weightings: how often does each subject win?")])

story.section("How the score is built", "Share of the final score that each criterion carries.")
seg = "".join(f'<div style="flex:{w[c]};background:{COL[c]}" title="{nm(c)} {w[c] / tot:.0%}">'
              f'<b>{w[c] / tot:.0%}</b><span>{nm(c)}</span></div>' for c in CRIT if w[c] > 0)
st.markdown(f'<style>.rk-w{{display:flex;gap:3px;border-radius:10px;overflow:hidden;margin:.3rem 0 1.2rem}}'
            f'.rk-w div{{color:#fff;padding:.6rem .7rem;min-width:0}}.rk-w b{{display:block;font-size:1.25rem;'
            f'font-family:"IBM Plex Sans Condensed",sans-serif}}.rk-w span{{font-size:.8rem;white-space:nowrap;overflow:hidden;'
            f'text-overflow:ellipsis;display:block}}</style><div class="rk-w">{seg}</div>', unsafe_allow_html=True)

n = int(rules["step7_ranking"]["shortlist_size"])
for tab, lvl in zip(st.tabs(["Bachelor", "Master"]), ["BA", "MA"]):
    with tab:
        g = R[(R.level == lvl) & R.eligible].head(n)
        story.section(f"The top {len(g)} {LV[lvl]} subjects", "Bar length = final score (max 5), split by criterion.")
        fig = go.Figure()
        for c in CRIT:
            fig.add_bar(y=g.subject, x=[pts(r, c) for _, r in g.iterrows()], orientation="h", name=nm(c),
                        marker_color=COL[c], hovertemplate=f"{nm(c)}: %{{x:.2f}}<extra>%{{y}}</extra>")
        fig.update_layout(barmode="stack", height=110 + 30 * len(g), margin=dict(l=10, r=10, t=10, b=10),
                          yaxis=dict(autorange="reversed", title=None), xaxis=dict(title="score", range=[0, 5]),
                          legend=dict(orientation="h", y=-0.12 if len(g) > 6 else -0.3, title=None, traceorder="normal"))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

        x = duel(lvl)
        if x:
            a, b, *_ = x
            story.section(f"Head to head: {a.subject} against {b.subject}",
                          "Score 1 to 5 on each criterion. The further right, the better.")
            fig = go.Figure()
            for c in CRIT:
                fig.add_shape(type="line", x0=a[f"s_{c}"], x1=b[f"s_{c}"], y0=nm(c), y1=nm(c), line=dict(color="#C9D3DE", width=6))
            fig.add_scatter(x=[b[f"s_{c}"] for c in CRIT], y=[nm(c) for c in CRIT], mode="markers", name=b.subject,
                            marker=dict(size=16, color="#9DB8D3", line=dict(width=2, color="#fff")))
            fig.add_scatter(x=[a[f"s_{c}"] for c in CRIT], y=[nm(c) for c in CRIT], mode="markers", name=a.subject,
                            marker=dict(size=16, color=ui.BLUE, line=dict(width=2, color="#fff")))
            fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), xaxis=dict(range=[0.5, 5.5], dtick=1, title=None),
                              yaxis=dict(autorange="reversed", title=None), legend=dict(orientation="h", y=1.12, title=None))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

with story.details("Show the numbers: the full ranking table"):
    lvl = st.radio("Level", ["BA", "MA"], horizontal=True, format_func=lambda x: {"BA": "Bachelor", "MA": "Master"}[x])
    only_el = st.toggle("Only eligible programmes", value=True)
    g = R[R.level == lvl]
    if only_el:
        g = g[g.eligible]
    g = g.head(n)
    crit = [f"s_{c}" for c in CRIT]
    tbl = g.assign(
        **{"P(first)": g.p_first_eligible.map(state.fmt_pct), "coverage": g.coverage.map(state.fmt_pct),
           "new to OTH / year": g.new_to_oth.round(0), "relabel risk": g.relabel_risk.map({True: "yes", False: ""}),
           "eligible": g.eligible.map({True: "yes", False: "no"})})
    tbl["verified"] = [state.badge_text(k) for k in g.kind]
    offr = off["ranking"].set_index("kind")["rank"]
    tbl["official rank"] = [offr.get(k) for k in g.kind]
    cols = ["rank", "subject", "verified", "score", "P(first)", "eligible", "band", "coverage", "new to OTH / year",
            "within_150km", "jobs_100km", "relabel risk"] + (["official rank"] if res["changed"] else []) + crit
    st.dataframe(tbl[cols], hide_index=True, width="stretch",
                 column_config={"score": st.column_config.NumberColumn(format="%.2f"),
                                "within_150km": "offers ≤150 km", "jobs_100km": "jobs ≤100 km"})
    st.caption("Scores are 1-5 within each level (quintiles). P(first) = share of random weightings (Dirichlet) in "
               "which the subject comes first. Relabel risk = OTH already runs a programme with this subject at this level.")

story.next_chapter(4)
