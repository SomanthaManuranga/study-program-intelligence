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
.cc-board, .cc-ribbon, .cc-rail {{ font-family: 'IBM Plex Sans', system-ui, sans-serif; }}
[data-testid="stIconMaterial"] {{ font-family: 'Material Symbols Rounded' !important; }}
.stApp {{ background: var(--paper); color: var(--ink); }}
[data-testid="stMain"], [data-testid="stHeader"] {{ background: transparent; position: relative; z-index: 1; }}
[data-testid="stSidebar"] {{ z-index: 2; }}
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
.stButton button {{ background: var(--blue); color: #fff; border: 0; border-radius: 8px; font-weight: 500;
                   box-shadow: 0 1px 2px rgba(31,78,121,.25); transition: transform .12s ease, box-shadow .12s ease; }}
.stButton button:hover {{ background: #183F63; color: #fff; transform: translateY(-1px); box-shadow: 0 4px 12px rgba(31,78,121,.25); }}
.stButton button:active {{ transform: translateY(0); }}
.stButton button p {{ color: #fff; }}
/* navigation as pills with a marker on the active page */
[data-testid="stSidebarNav"] a {{ border-radius: 8px; margin: 1px 0; transition: background .12s ease; }}
[data-testid="stSidebarNav"] a:hover {{ background: #E3EAF2; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: var(--panel); box-shadow: inset 3px 0 0 var(--blue), 0 1px 2px rgba(27,37,51,.08); }}
[data-testid="stSidebarNav"] a[aria-current="page"] span {{ color: var(--blue); font-weight: 600; }}
/* tables and charts as panels */
[data-testid="stDataFrame"], [data-testid="stPlotlyChart"] {{ background: var(--panel); border-radius: 10px;
     box-shadow: 0 1px 2px rgba(27,37,51,.06), 0 4px 16px rgba(27,37,51,.05); padding: 4px; }}
[data-testid="stPlotlyChart"] {{ padding: 8px 6px; }}
/* metrics as small cards */
[data-testid="stMetric"] {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: .7rem .9rem; }}
/* tabs as pills */
.stTabs [data-baseweb="tab-list"] {{ gap: .4rem; border-bottom: 0; background: #E8EDF3; padding: 4px; border-radius: 10px; width: fit-content; }}
.stTabs [data-baseweb="tab"] {{ padding: .35rem .9rem; border-radius: 8px; height: auto; }}
.stTabs [aria-selected="true"] {{ background: var(--panel); box-shadow: 0 1px 2px rgba(27,37,51,.1); }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}
*:focus-visible {{ outline: 2px solid var(--blue) !important; outline-offset: 2px; }}

/* status ribbon */
.cc-ribbon {{ display:flex; align-items:baseline; gap:.9rem; flex-wrap:wrap; padding:.7rem 1rem; border-radius:6px;
             border-left:5px solid var(--green); background:#EAF4EF; margin-bottom:1.4rem; }}
.cc-ribbon.whatif {{ border-left-color: var(--amber); background:#FBF3E4; }}
.cc-ribbon b {{ font-weight:600; }}
.cc-chip {{ font-size:.82rem; background:var(--panel); border:1px solid #E7D3AE; border-radius:4px; padding:.1rem .45rem; }}

/* verdict board */
.cc-board {{ box-shadow: 0 2px 4px rgba(27,37,51,.05), 0 12px 32px rgba(27,37,51,.07); display:grid; grid-template-columns: 1fr 1fr; border:1px solid var(--line); border-radius:10px;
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

/* 3D background: course-module blocks drifting over a faint timetable grid */
.cc-bg {{ position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; perspective: 900px; }}
.cc-floor {{ position: absolute; left: -20%; right: -20%; bottom: -35%; height: 80%;
            background-image: linear-gradient(rgba(31,78,121,.09) 1px, transparent 1px),
                              linear-gradient(90deg, rgba(31,78,121,.09) 1px, transparent 1px);
            background-size: 64px 64px; transform: rotateX(68deg); transform-origin: center top;
            animation: cc-scroll 18s linear infinite;
            -webkit-mask-image: linear-gradient(to bottom, transparent, #000 45%); mask-image: linear-gradient(to bottom, transparent, #000 45%); }}
@keyframes cc-scroll {{ to {{ background-position: 0 64px; }} }}
.cc-cube {{ position: absolute; width: var(--s); height: var(--s); transform-style: preserve-3d;
           animation: cc-spin var(--d) linear infinite, cc-float calc(var(--d) * .55) ease-in-out infinite alternate; }}
.cc-cube i {{ position: absolute; inset: 0; border: 1.5px solid rgba(31,78,121,.55); border-radius: 3px; opacity: var(--o, .6); }}
.cc-cube i:nth-child(1) {{ transform: translateZ(calc(var(--s) / 2)); background: rgba(230,238,246,.75); }}
.cc-cube i:nth-child(2) {{ transform: rotateY(180deg) translateZ(calc(var(--s) / 2)); background: rgba(214,226,238,.7); }}
.cc-cube i:nth-child(3) {{ transform: rotateY(90deg) translateZ(calc(var(--s) / 2)); background: rgba(196,214,232,.7); }}
.cc-cube i:nth-child(4) {{ transform: rotateY(-90deg) translateZ(calc(var(--s) / 2)); background: rgba(205,220,235,.7); }}
.cc-cube i:nth-child(5) {{ transform: rotateX(90deg) translateZ(calc(var(--s) / 2)); background: rgba(62,142,208,.35); }}
.cc-cube i:nth-child(6) {{ transform: rotateX(-90deg) translateZ(calc(var(--s) / 2)); background: rgba(31,78,121,.25); }}
@keyframes cc-spin {{ from {{ transform: rotateX(var(--rx)) rotateY(0deg); }} to {{ transform: rotateX(var(--rx)) rotateY(360deg); }} }}
@keyframes cc-float {{ from {{ margin-top: 0; }} to {{ margin-top: -26px; }} }}
@media (prefers-reduced-motion: reduce) {{ .cc-cube, .cc-floor {{ animation: none; }} }}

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


_CUBES = [  # left %, top %, size px, duration s, tilt, opacity: kept to the right edge and the bottom, away from text
    (96, 14, 44, 34, "-24deg", .7), (97, 48, 62, 46, "-18deg", .65), (93, 80, 36, 30, "-30deg", .7),
    (70, 92, 50, 52, "-22deg", .6), (45, 95, 32, 30, "-28deg", .6), (24, 90, 42, 40, "-20deg", .6),
]
BACKGROUND = '<div class="cc-bg" aria-hidden="true"><div class="cc-floor"></div>' + "".join(
    f'<div class="cc-cube" style="left:{x}%;top:{y}%;--s:{s}px;--d:{d}s;--rx:{rx};--o:{o}"><i></i><i></i><i></i><i></i><i></i><i></i></div>'
    for x, y, s, d, rx, o in _CUBES) + "</div>"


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
