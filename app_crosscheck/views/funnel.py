import plotly.graph_objects as go
import streamlit as st

import state
import story
import ui

res, off = st.session_state.res, state.official()
dl = res["drop_log"].copy()
first = dl.groupby("kind").head(1)
fun = res["funnel"]

# plain words for each rule a programme kind can fail
DROP = {
    "emi_fit_share": "Outside EMI's field", "min_topics": "Too little topic data",
    "max_one_programme": "Copy of one OTH programme", "band_low": "EMI teaches too little of it",
    "band_high": "EMI already teaches almost all of it", "destatis_mapping": "No student statistics",
    "min_cohort": "Fewer than 20 new students a year", "min_jobs": "Too few job ads", "exclude_part_time": "Part-time only",
}
label = lambda r: DROP.get(r, ui.RULE_LABELS.get(r, r))


def counts(lvl):
    f = fun[fun.level == lvl].remaining.tolist()
    return f[0], f[-1]


n_all = sum(counts(l)[0] for l in ("BA", "MA"))
n_ok = {l: counts(l)[1] for l in ("BA", "MA")}
outside = int((first.rule == "emi_fit_share").sum())
story.page(
    3,
    f"Of <b>{n_all}</b> subject kinds taught in Germany, <b>{outside}</b> are outside EMI's field. "
    f"After all rules, <b>{n_ok['BA']} bachelor</b> and <b>{n_ok['MA']} master</b> subjects remain "
    "and go on to the ranking. Every removal is logged with its reason.",
    how=[("travel_explore", "Start with everything", "Every subject at bachelor and master level offered in Germany."),
         ("filter_alt", "Apply the rules in order", "Field fit, enough data, not a copy, coverage band, demand and jobs."),
         ("checklist", "Keep the survivors", "Only subjects that pass every rule can win.")],
)


def sankey(lvl: str) -> go.Figure:
    """Subjects inside EMI's field -> enough data -> not a copy -> eligible; each removal branches off downwards."""
    g = first[(first.level == lvl) & (first.rule != "emi_fit_share")]
    total = counts(lvl)[0] - int(((first.level == lvl) & (first.rule == "emi_fit_share")).sum())

    def gate(row):
        s = str(row.step)
        return 0 if s.startswith("1") else 1 if s.startswith("2") else 2

    g = g.assign(gate=g.apply(gate, axis=1))
    xs = [0.001, 0.34, 0.67, 0.999]
    nodes = ["In EMI's field", "Enough topic data", "Not a copy", "Eligible"]
    colors = [ui.BLUE, ui.BLUE, ui.BLUE, ui.GREEN]
    nx, ny = list(xs), [0.32, 0.30, 0.28, 0.25]
    src, dst, val, lcol = [], [], [], []
    left = total
    for k in range(3):
        drops = g[g.gate == k].groupby("rule").size().sort_values(ascending=False)
        y = 0.72
        for rule, n in drops.items():
            nodes.append(label(rule)); colors.append("#AEBBCB"); nx.append(xs[k] + 0.13); ny.append(min(y, 0.97))
            y += 0.1
            src.append(k); dst.append(len(nodes) - 1); val.append(int(n)); lcol.append("rgba(174,187,203,.5)")
        left -= int(drops.sum())
        src.append(k); dst.append(k + 1); val.append(left)
        lcol.append("rgba(46,125,91,.45)" if k == 2 else "rgba(62,142,208,.4)")
    inflow = {i: 0 for i in range(len(nodes))}
    for d, v in zip(dst, val):
        inflow[d] += v
    inflow[0] = total
    text = [f"{n}: {inflow[i]}" for i, n in enumerate(nodes)]
    fig = go.Figure(go.Sankey(
        arrangement="fixed",
        node=dict(label=text, color=colors, x=nx, y=ny, pad=18, thickness=18, line=dict(width=0),
                  hovertemplate="%{label}<extra></extra>"),
        link=dict(source=src, target=dst, value=val, color=lcol, hovertemplate="%{value} subjects<extra></extra>"),
    ))
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10), font=dict(size=14, color=ui.INK))
    return fig


def dots(lvl: str) -> str:
    """One square per subject kind: blue inside EMI's field, grey outside."""
    n_all = counts(lvl)[0]
    out_n = int(((first.level == lvl) & (first.rule == "emi_fit_share")).sum())
    inside = n_all - out_n
    sq = '<i class="in"></i>' * inside + "<i></i>" * out_n
    return (f'<div class="st-dots-wrap"><div class="st-dots">{sq}</div><div class="st-dots-key">'
            f'<strong>{inside}</strong><span>of {n_all} subjects are inside EMI\'s field</span>'
            f'<em>about 1 in {round(n_all / max(inside, 1))}</em></div></div>')


def fates(lvl: str) -> str:
    """Name chips for every subject inside EMI's field, grouped by what happened to it."""
    g = first[(first.level == lvl) & (first.rule != "emi_fit_share")]
    elig = res["ranking"]
    elig = elig[(elig.level == lvl) & elig.eligible].sort_values("score", ascending=False)
    groups = [("Eligible, go on to the ranking", f"{len(elig)} subject" + ("s" if len(elig) != 1 else ""),
               [(s, f"score {sc:.2f}") for s, sc in zip(elig.subject, elig.score)], "ok")]
    for rule, part in sorted(g.groupby("rule"), key=lambda x: -len(x[1])):
        groups.append((label(rule), f"{len(part)} subject" + ("s" if len(part) != 1 else ""), [(s, r) for s, r in zip(part.subject, part.reason)], "out"))
    return story.chips(groups)


tabs = st.tabs(["Bachelor", "Master"])
for tab, lvl in zip(tabs, ["BA", "MA"]):
    with tab:
        story.section("First cut: does the subject belong to EMI's field?",
                      "One square per subject. Medicine, law, languages and the like leave here.")
        st.markdown(dots(lvl), unsafe_allow_html=True)
        story.section("Then the finer rules", "Band width = number of subjects. Grey bands leave the analysis.")
        st.plotly_chart(sankey(lvl), width="stretch", config={"displayModeBar": False})
        story.section("Who stayed and who left",
                      f"Every subject inside EMI's field, by name. The {int(((first.level == lvl) & (first.rule == 'emi_fit_share')).sum())} "
                      "subjects outside the field are left out here. Hover a name for the exact reason.")
        st.markdown(fates(lvl), unsafe_allow_html=True)

if res["changed"]:
    a = off["kinds"].set_index("kind")[["ranked", "eligible"]]
    b = res["kinds"].set_index("kind")[["ranked", "eligible"]]
    d = a.join(b, lsuffix="_official", rsuffix="_now", how="outer")
    for c_ in d.columns:
        d[c_] = d[c_].astype("boolean").fillna(False).astype(bool)
    d = d[(d.eligible_official != d.eligible_now) | (d.ranked_official != d.ranked_now)]
    story.section("What your rule change did", "Compared with the official rules.")
    if not (d.eligible_now != d.eligible_official).any():
        st.info("This what-if leaves the same subjects eligible as the official rules.")
    else:
        reasons = res["first_reason"].set_index("kind").reason
        st.markdown(story.chips([
            ("Now eligible", "", [(k.replace(" | ", ", "), "") for k in d.index[d.eligible_now & ~d.eligible_official]], "ok"),
            ("No longer eligible", "", [(k.replace(" | ", ", "), reasons.get(k, "")) for k in d.index[~d.eligible_now & d.eligible_official]], "out"),
        ]), unsafe_allow_html=True)

with story.details("Show the numbers: every removal with its reason"):
    dl["value"] = dl["value"].astype(str)
    dl["threshold"] = dl["threshold"].astype(str)
    summary = first.assign(rule=first.rule.map(label)).groupby(["step", "rule", "level"]).size().unstack("level", fill_value=0)
    st.dataframe(summary, width="stretch")
    f1, f2, f3, f4 = st.columns([1, 1, 1, 2])
    lvl = f1.selectbox("Level", ["all", "BA", "MA"])
    step = f2.selectbox("Step", ["all"] + sorted(first.step.unique()))
    allr = f3.checkbox("Show every failed rule", help="Off: only the first rule each kind fails")
    q = f4.text_input("Search a subject", placeholder="e.g. Medizin, Robotik, Wirtschaft")
    t = (dl if allr else first).astype({"value": str, "threshold": str})
    if lvl != "all":
        t = t[t.level == lvl]
    if step != "all":
        t = t[t.step == step]
    if q:
        t = t[t.subject.str.contains(q, case=False, regex=False)]
    st.dataframe(t[["subject", "level", "step", "rule", "value", "threshold", "reason"]], hide_index=True,
                 width="stretch", height=380)
    st.caption(f"{len(t)} rows.")

story.next_chapter(3)
