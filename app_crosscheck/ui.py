"""Visual layer of the cross-check app: fonts, colours, and the HTML pieces (ribbon, verdict board, step rail)."""

from __future__ import annotations

import html

INK, PAPER, PANEL, LINE = "#1B2533", "#F5F7FA", "#FFFFFF", "#DCE3EB"
BLUE, BLUE_SOFT = "#1F4E79", "#E6EEF6"
GREEN, AMBER, RED, MUTED = "#2E7D5B", "#B7791F", "#B23A48", "#5B6B7D"
COLORWAY = ["#1F4E79", "#3E8ED0", "#2E7D5B", "#B7791F", "#8C5BA8", "#B23A48", "#6B7F94"]

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Sans+Condensed:wght@500;600;700&display=swap');
:root {{ --ink:{INK}; --paper:{PAPER}; --panel:{PANEL}; --line:{LINE}; --blue:{BLUE}; --blue-soft:{BLUE_SOFT};
         --green:{GREEN}; --amber:{AMBER}; --red:{RED}; --muted:{MUTED}; }}
html, body, .stApp, [class*="st-"], button, input, textarea, select {{ font-family: 'IBM Plex Sans', system-ui, sans-serif; }}
.stApp {{ background: var(--paper); color: var(--ink); }}
.block-container {{ padding-top: 2.2rem; max-width: 1280px; }}
h1, h2, h3 {{ color: var(--ink); letter-spacing: -0.01em; }}
h1 {{ font-family: 'IBM Plex Sans Condensed', sans-serif; font-weight: 700; font-size: 2.3rem; line-height: 1.1; }}
h2 {{ font-weight: 600; font-size: 1.35rem; margin-top: 1.6rem; }}
h3 {{ font-weight: 600; font-size: 1.1rem; }}
p, li {{ line-height: 1.55; }}
[data-testid="stSidebar"] {{ background: #EDF1F5; border-right: 1px solid var(--line); }}
[data-testid="stSidebar"] [data-testid="stExpander"] {{ background: var(--panel); border-radius: 8px; border-color: var(--line); }}
[data-testid="stSidebar"] h2 {{ font-size: 1.05rem; margin-top: .4rem; }}
[data-testid="stExpander"] summary p {{ font-weight: 600; }}
[data-testid="stDataFrame"] {{ border: 1px solid var(--line); border-radius: 6px; }}
[data-testid="stMetricValue"] {{ font-family: 'IBM Plex Sans Condensed', sans-serif; font-weight: 600; color: var(--ink); }}
[data-testid="stMetricLabel"] p {{ color: var(--muted); }}
.stTabs [data-baseweb="tab-list"] {{ gap: 1.4rem; border-bottom: 1px solid var(--line); }}
.stTabs [data-baseweb="tab"] {{ padding-left: 0; padding-right: 0; }}
.stTabs [aria-selected="true"] {{ color: var(--blue); }}
.stButton button {{ border-radius: 6px; border-color: var(--blue); color: var(--blue); }}
.stButton button:hover {{ background: var(--blue-soft); }}
*:focus-visible {{ outline: 2px solid var(--blue) !important; outline-offset: 2px; }}

/* status ribbon */
.cc-ribbon {{ display:flex; align-items:baseline; gap:.9rem; flex-wrap:wrap; padding:.7rem 1rem; border-radius:6px;
             border-left:5px solid var(--green); background:#EAF4EF; margin-bottom:1.4rem; }}
.cc-ribbon.whatif {{ border-left-color: var(--amber); background:#FBF3E4; }}
.cc-ribbon b {{ font-weight:600; }}
.cc-chip {{ font-size:.82rem; background:var(--panel); border:1px solid #E7D3AE; border-radius:4px; padding:.1rem .45rem; }}

/* verdict board */
.cc-board {{ display:grid; grid-template-columns: 1fr 1fr; border:1px solid var(--line); border-radius:10px;
            background:var(--panel); overflow:hidden; }}
.cc-verdict {{ padding:1.4rem 1.6rem 1.3rem; }}
.cc-verdict + .cc-verdict {{ border-left:1px solid var(--line); }}
.cc-level {{ color:var(--muted); font-size:.95rem; }}
.cc-name {{ font-family:'IBM Plex Sans Condensed',sans-serif; font-weight:700; font-size:3.1rem; line-height:1.02;
           color:var(--blue); margin:.15rem 0 .5rem; }}
.cc-official {{ color:var(--muted); font-size:.9rem; margin:-.3rem 0 .5rem; }}
.cc-score {{ font-size:1rem; }}
.cc-score b {{ font-family:'IBM Plex Sans Condensed',sans-serif; font-size:1.25rem; }}
.cc-facts {{ display:grid; grid-template-columns:repeat(3,1fr); gap:.6rem; margin:1rem 0 1.1rem; }}
.cc-fact strong {{ display:block; font-family:'IBM Plex Sans Condensed',sans-serif; font-weight:600; font-size:1.45rem; }}
.cc-fact span {{ color:var(--muted); font-size:.84rem; line-height:1.3; }}
.cc-stamps {{ display:flex; gap:.5rem; flex-wrap:wrap; }}
.cc-stamp {{ border:1.5px solid currentColor; border-radius:5px; padding:.25rem .55rem; font-size:.84rem; font-weight:500; }}
.cc-stamp.ok {{ color:var(--green); }} .cc-stamp.warn {{ color:var(--amber); }} .cc-stamp.bad {{ color:var(--red); }}
.cc-stamp.neutral {{ color:var(--muted); }}

/* step rail */
.cc-rail {{ display:grid; grid-template-columns:repeat(8,1fr); margin:.4rem 0 .6rem; }}
.cc-step {{ position:relative; padding:1.35rem .6rem 0 0; }}
.cc-step::before {{ content:""; position:absolute; top:.42rem; left:0; right:0; height:2px; background:var(--line); }}
.cc-step::after {{ content:""; position:absolute; top:0; left:0; width:.95rem; height:.95rem; border-radius:50%;
                  background:var(--panel); border:2px solid var(--blue); }}
.cc-step.changed::after {{ background:var(--amber); border-color:var(--amber); }}
.cc-step b {{ display:block; font-weight:600; font-size:.95rem; }}
.cc-step span {{ color:var(--muted); font-size:.82rem; line-height:1.3; display:block; }}
.cc-step em {{ font-style:normal; color:var(--ink); font-size:.82rem; display:block; margin-top:.3rem; }}

@media (max-width: 900px) {{
  .cc-board {{ grid-template-columns: 1fr; }} .cc-verdict + .cc-verdict {{ border-left:0; border-top:1px solid var(--line); }}
  .cc-rail {{ grid-template-columns: repeat(2,1fr); row-gap:1rem; }} .cc-name {{ font-size:2.4rem; }}
}}
</style>
"""

e = html.escape


RULE_LABELS = {
    "exclude_part_time": "Leave out part-time offers", "emi_fit_share": "EMI fit share", "min_topics": "Minimum topics",
    "max_one_programme": "Max share from one EMI programme", "relabel_risk_action": "Relabel risk",
    "module_basis": "What EMI teaches", "tau": "Match threshold tau", "near_ratio": "Nearly covered share",
    "band_low": "Coverage band, lower end", "band_high": "Coverage band, upper end", "below_band_action": "Below the band",
    "alpha": "Cannibalisation alpha", "min_cohort": "Minimum new students", "demand_mix_size": "Demand: size vs trend",
    "competition_radius_km": "Competition radius (km)", "job_region": "Job ads counted in", "min_jobs": "Minimum job ads",
    "shortlist_size": "Candidates checked in depth", "mc_draws": "Monte Carlo draws",
    "dirichlet_concentration": "Weight uncertainty", "seed": "Random seed",
}


def human_rule(change: str) -> str:
    """'step2_relabel.relabel_risk_action: flag -> drop'  ->  'Relabel risk: flag → drop'"""
    path, _, values = change.partition(": ")
    parts = path.split(".")
    name = f"Weight of {parts[-1]}" if len(parts) > 2 and parts[-2] == "weights" else RULE_LABELS.get(parts[-1], parts[-1])
    return f"{name}: {values.replace(' -> ', ' → ')}"


def ribbon(changed: list[str]) -> str:
    if not changed:
        return ('<div class="cc-ribbon"><b>Official result</b><span>Agreed rule set '
                '(configs/crosscheck_rules.yaml)</span></div>')
    chips = "".join(f'<span class="cc-chip">{e(human_rule(c))}</span>' for c in changed)
    n = len(changed)
    verb = "rule differs" if n == 1 else "rules differ"
    return f'<div class="cc-ribbon whatif"><b>What-if</b><span>{n} {verb} from the agreed set</span>{chips}</div>'


def stamp(text: str, tone: str) -> str:
    return f'<span class="cc-stamp {tone}">{e(text)}</span>'


def verdict(level: str, name: str, score: float, p_first: float, facts: list[tuple[str, str]],
            stamps: list[tuple[str, str]], official_name: str | None = None) -> str:
    off = (f'<div class="cc-official">Official winner: {e(official_name)}</div>'
           if official_name and official_name != name else "")
    fx = "".join(f'<div class="cc-fact"><strong>{e(v)}</strong><span>{e(k)}</span></div>' for v, k in facts)
    st_ = "".join(stamp(t, tone) for t, tone in stamps)
    return (f'<div class="cc-verdict"><div class="cc-level">{e(level)}</div><div class="cc-name">{e(name)}</div>{off}'
            f'<div class="cc-score">Score <b>{score:.2f}</b> of 5, first in <b>{p_first:.0%}</b> of weight draws</div>'
            f'<div class="cc-facts">{fx}</div><div class="cc-stamps">{st_}</div></div>')


def board(left: str, right: str) -> str:
    return f'<div class="cc-board">{left}{right}</div>'


def rail(steps: list[tuple[str, str, str, bool]]) -> str:
    out = "".join(f'<div class="cc-step{" changed" if ch else ""}"><b>{e(t)}</b><span>{e(d)}</span>'
                  f'{f"<em>{e(x)}</em>" if x else ""}</div>' for t, d, x, ch in steps)
    return f'<div class="cc-rail">{out}</div>'


def plotly_template():
    import plotly.graph_objects as go
    import plotly.io as pio
    t = go.layout.Template()
    t.layout = go.Layout(font=dict(family="IBM Plex Sans, sans-serif", color=INK, size=13), colorway=COLORWAY,
                         paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         xaxis=dict(gridcolor=LINE, zerolinecolor=LINE, linecolor=LINE),
                         yaxis=dict(gridcolor=LINE, zerolinecolor=LINE, linecolor=LINE),
                         title=dict(font=dict(size=15)), legend=dict(bgcolor="rgba(0,0,0,0)"))
    pio.templates["crosscheck"] = t
    pio.templates.default = "plotly_white+crosscheck"
