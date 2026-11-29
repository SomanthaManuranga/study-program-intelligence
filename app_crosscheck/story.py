"""Storytelling layer: every page is a chapter with one question, a one-sentence answer, a three-step
'how it works' strip, one main visual, and the detail tables folded away under 'Show the numbers'."""

from __future__ import annotations

import html

import streamlit as st

e = html.escape

# (short title, page file, the question the page answers)
CHAPTERS = [
    ("Answer", "views/overview.py", "Which new study programme should EMI start?"),
    ("Data", "views/sources.py", "Where do our facts come from?"),
    ("Funnel", "views/funnel.py", "How did hundreds of subjects shrink to a short list?"),
    ("Ranking", "views/ranking.py", "Why does the winner beat the others?"),
    ("Close-up", "views/candidate.py", "What does a candidate look like up close?"),
    ("Teaching today", "views/timetable.py", "Does EMI really teach these topics today?"),
    ("Stress test", "views/robustness.py", "Does the answer survive other assumptions?"),
    ("Checks", "views/verification.py", "Did independent checks confirm it?"),
    ("Second opinion", "views/compare.py", "Do two independent analyses agree?"),
]

CSS = """
<style>
/* chapter strip */
.st-strip { display:grid; grid-template-columns:repeat(9,1fr); gap:6px; margin:0 0 1.6rem; }
.st-seg { font-size:.78rem; color:var(--muted); }
.st-seg i { display:block; height:5px; border-radius:3px; background:#DCE3EB; margin-bottom:.35rem; }
.st-seg.done i { background:#9DB8D3; }
.st-seg.now i { background:var(--blue); }
.st-seg.now { color:var(--blue); font-weight:600; }
/* question and answer */
.st-q { font-family:'IBM Plex Sans Condensed',sans-serif; font-weight:700; font-size:2.5rem; line-height:1.08;
        color:var(--ink); margin:0 0 .2rem; max-width:32ch; text-wrap:balance; }
.st-n { color:var(--muted); font-size:.95rem; margin-bottom:.9rem; }
.st-a { display:flex; gap:1rem; align-items:flex-start; background:var(--panel); border:1px solid var(--line);
        border-radius:12px; padding:1.1rem 1.35rem; margin:0 0 1.8rem; max-width:96ch;
        box-shadow:0 1px 2px rgba(27,37,51,.05), 0 8px 24px rgba(27,37,51,.06); }
.st-a .ms { font-size:1.9rem; color:var(--blue); line-height:1; }
.st-a.warn .ms { color:var(--amber); } .st-a.good .ms { color:var(--green); }
.st-a p + p { margin-top:.55rem; }
.st-a p { margin:0; font-size:1.12rem; line-height:1.5; color:var(--ink); }
.ms { font-family:'Material Symbols Rounded'; font-weight:normal; font-style:normal; letter-spacing:normal;
      text-transform:none; white-space:nowrap; direction:ltr; -webkit-font-smoothing:antialiased; }
/* how it works: in -> do -> out */
.st-how { display:grid; grid-template-columns:1fr 1fr 1fr; gap:0; margin:.2rem 0 1.8rem; }
.st-how > div { position:relative; padding:0 1.4rem 0 0; }
.st-how > div + div::before { content:""; position:absolute; left:-1.1rem; top:1.15rem; width:.7rem; height:.7rem;
        border-top:2px solid #9DB8D3; border-right:2px solid #9DB8D3; transform:rotate(45deg); }
.st-how .ic .ms { font-size:1.5rem; }
.st-a .ms { font-size:2rem; }
.st-how .ic { display:inline-flex; width:2.6rem; height:2.6rem; border-radius:50%; align-items:center; justify-content:center;
        background:var(--blue-soft); color:var(--blue); font-size:1.45rem; margin-bottom:.45rem; }
.st-how b { display:block; font-weight:600; }
.st-how span { color:var(--muted); font-size:.92rem; line-height:1.4; display:block; max-width:34ch; }
/* section titles inside a chapter */
.st-h { font-weight:600; font-size:1.3rem; margin:1.8rem 0 .2rem; color:var(--ink); }
.st-sub { color:var(--muted); margin:0 0 .8rem; font-size:.95rem; }
/* page links styled as chapter cards */
[data-testid="stElementContainer"]:has([data-testid="stPageLink"]), .element-container:has([data-testid="stPageLink"]), [data-testid="stPageLink"], [data-testid="stPageLink"] > div { width:100% !important; }
[data-testid="stPageLink"] a span, [data-testid="stPageLink-NavLink"] span { white-space:normal !important; overflow:visible !important; text-overflow:clip !important; }
[data-testid="stPageLink"] a, [data-testid="stPageLink-NavLink"] { min-height:3.6rem; align-items:center; width:100%; box-sizing:border-box; }
.st-next + div [data-testid="stPageLink"] a p, .st-next ~ div [data-testid="stPageLink"] p { font-size:1.05rem; font-weight:600; color:var(--blue); }
.st-fates { margin-bottom:1.6rem; }
/* one square per subject */
.st-dots-wrap { display:flex; gap:2rem; align-items:center; flex-wrap:wrap; margin:.4rem 0 .8rem; }
.st-dots { display:grid; grid-template-columns:repeat(28,12px); gap:3px; }
.st-dots i { width:12px; height:12px; border-radius:2px; background:#D5DDE6; }
.st-dots i.in { background:var(--blue); }
.st-dots-key strong { display:block; font-family:'IBM Plex Sans Condensed',sans-serif; font-size:3rem; font-weight:700; color:var(--blue); line-height:1; }
.st-dots-key span { display:block; color:var(--ink); font-size:1.05rem; margin-top:.3rem; }
.st-dots-key em { display:block; font-style:normal; color:var(--muted); font-size:.9rem; margin-top:.2rem; }
[data-testid="stPageLink"] a, [data-testid="stPageLink-NavLink"] { background:var(--panel); border:1px solid var(--line);
        border-radius:10px; padding:.7rem .9rem; transition:border-color .12s ease, box-shadow .12s ease; }
[data-testid="stPageLink"] a:hover, [data-testid="stPageLink-NavLink"]:hover { border-color:#9DB8D3;
        box-shadow:0 4px 14px rgba(31,78,121,.12); }
.st-next { margin-top:2.4rem; }
.st-key-cc_next a { background:var(--blue-soft) !important; border-color:#BFD2E6 !important; }
.st-key-cc_next a p, .st-key-cc_next a span { color:var(--blue) !important; font-weight:600; font-size:1.05rem; }
.st-next [data-testid="stPageLink"] a, .st-next [data-testid="stPageLink-NavLink"] { background:var(--blue-soft); border-color:#BFD2E6; }
/* shrinking numbers */
.st-shrink { display:flex; align-items:stretch; gap:.9rem; flex-wrap:wrap; margin:.6rem 0 .4rem; }
.st-shrink > div { flex:1 1 0; min-width:7.5rem; display:flex; flex-direction:column; }
.st-shrink .bar { height:var(--h); display:flex; align-items:flex-end; }
.st-shrink .bar i { width:100%; }
.st-shrink i { display:block; background:linear-gradient(180deg,#3E8ED0,#1F4E79); border-radius:6px 6px 2px 2px; margin-bottom:.5rem; }
.st-shrink > div.last i { background:linear-gradient(180deg,#43A47A,#2E7D5B); }
.st-shrink strong { display:block; font-family:'IBM Plex Sans Condensed',sans-serif; font-size:2rem; font-weight:700; line-height:1; }
.st-shrink span { color:var(--muted); font-size:.85rem; line-height:1.3; display:block; }
/* name chips grouped by fate */
.st-fates { display:grid; gap:.9rem; }
.st-fate b { font-weight:600; font-size:.95rem; } .st-fate small { color:var(--muted); margin-left:.4rem; }
.st-chips { display:flex; flex-wrap:wrap; gap:.35rem; margin-top:.35rem; }
.st-chip { font-size:.84rem; padding:.22rem .6rem; border-radius:999px; background:var(--panel); border:1px solid var(--line); cursor:default; }
.st-chip.ok { background:#E5F2EB; border-color:#B9DCC9; color:#1F5C42; font-weight:500; }
.st-chip.out { color:#4A5868; }
/* cards grid */
.st-cards { display:grid; grid-template-columns:repeat(var(--cols,3),1fr); gap:.9rem; margin:.3rem 0 1rem; }
.st-card { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:1rem 1.1rem;
        box-shadow:0 1px 2px rgba(27,37,51,.05), 0 6px 18px rgba(27,37,51,.05); position:relative; }
.st-card.ok { border-top:4px solid var(--green); } .st-card.bad { border-top:4px solid var(--red); }
.st-card.warn { border-top:4px solid var(--amber); } .st-card.info { border-top:4px solid var(--blue); }
.st-card .ic { display:inline-flex; width:2.3rem; height:2.3rem; border-radius:10px; align-items:center; justify-content:center;
        background:var(--blue-soft); color:var(--blue); margin-bottom:.5rem; } .st-card .ic .ms { font-size:1.35rem; }
.st-card h4 { margin:0 0 .25rem; font-size:1.02rem; font-weight:600; line-height:1.3; color:var(--ink); padding:0; }
.st-card p { margin:0; color:var(--muted); font-size:.9rem; line-height:1.45; }
.st-card .big { font-family:'IBM Plex Sans Condensed',sans-serif; font-weight:700; font-size:2.1rem; line-height:1.05; color:var(--ink); margin:.1rem 0 .2rem; }
.st-card .meta { margin-top:.6rem; font-size:.82rem; color:var(--ink); }
.st-card .stamps { display:flex; flex-wrap:wrap; gap:.4rem; margin-top:.7rem; }
/* yes / no list inside a card */
.st-yn { list-style:none; padding:0; margin:.5rem 0 0; } .st-yn li { display:flex; gap:.45rem; align-items:center; font-size:.9rem; margin:.2rem 0; }
.st-yn .ms { font-size:1.15rem; } .st-yn .y { color:var(--green); } .st-yn .n { color:var(--red); }
/* big number row */
.st-nums { display:grid; grid-template-columns:repeat(var(--cols,4),1fr); gap:1.2rem; margin:.4rem 0 1rem; }
.st-nums strong { display:block; font-family:'IBM Plex Sans Condensed',sans-serif; font-size:2.4rem; font-weight:700; line-height:1; color:var(--blue); }
.st-nums span { display:block; color:var(--ink); font-size:.92rem; margin-top:.3rem; line-height:1.35; }
.st-nums em { display:block; font-style:normal; color:var(--muted); font-size:.82rem; margin-top:.15rem; }
@media (max-width: 900px) { .st-cards, .st-nums { grid-template-columns:1fr 1fr; } }
@media (max-width: 900px) { .st-strip { grid-template-columns:repeat(3,1fr); } .st-how { grid-template-columns:1fr; row-gap:1rem; }
  .st-how > div + div::before { display:none; } .st-q { font-size:1.9rem; } }
</style>
"""

PRESENT_CSS = """
<style>
html { font-size: 18px; }
[data-testid="stMain"] [data-testid="stExpander"], .st-hide-present { display: none !important; }
</style>
"""


def icon(name: str) -> str:
    return f'<span class="ms" aria-hidden="true">{e(name)}</span>'


def page(n: int, answer: str, tone: str = "info", how: list[tuple[str, str, str]] | None = None) -> None:
    """Chapter strip, the question, the answer in one sentence (HTML allowed for <b>), and the how-it-works strip."""
    st.markdown(CSS, unsafe_allow_html=True)
    if st.session_state.get("present"):
        st.markdown(PRESENT_CSS, unsafe_allow_html=True)
    segs = "".join(f'<div class="st-seg {"now" if i == n else "done" if i < n else ""}"><i></i>{i}. {e(t)}</div>'
                   for i, (t, _, _) in enumerate(CHAPTERS, 1))
    q = CHAPTERS[n - 1][2]
    if not answer.lstrip().startswith("<p>"):
        answer = f"<p>{answer}</p>"
    ic = {"info": "lightbulb", "good": "check_circle", "warn": "error"}.get(tone, "lightbulb")
    st.markdown(f'<div class="st-strip" aria-label="Chapter {n} of {len(CHAPTERS)}">{segs}</div>'
                f'<h1 class="st-q">{e(q)}</h1><div class="st-n">Chapter {n} of {len(CHAPTERS)}</div>'
                f'<div class="st-a {tone}">{icon(ic)}<div>{answer}</div></div>', unsafe_allow_html=True)
    if how:
        cells = "".join(f'<div><span class="ic">{icon(i)}</span><b>{e(t)}</b><span>{e(d)}</span></div>' for i, t, d in how)
        st.markdown(f'<div class="st-how">{cells}</div>', unsafe_allow_html=True)


def section(title: str, sub: str = "") -> None:
    st.markdown(f'<div class="st-h">{e(title)}</div>' + (f'<p class="st-sub">{e(sub)}</p>' if sub else ""),
                unsafe_allow_html=True)


def details(label: str = "Show the numbers"):
    """Folded detail area; hidden completely in presentation mode."""
    return st.expander(label, expanded=False)


def next_chapter(n: int) -> None:
    if n >= len(CHAPTERS):
        t, path, q = CHAPTERS[0]
        label = f"Back to chapter 1: {q}"
    else:
        t, path, q = CHAPTERS[n]
        label = f"Next, chapter {n + 1}: {q}"
    st.markdown('<div class="st-next"></div>', unsafe_allow_html=True)
    try:
        box = st.container(key="cc_next")
    except TypeError:          # older Streamlit: no key on containers, the link keeps the plain card style
        box = st.container()
    with box:
        st.page_link(path, label=label, icon=":material/arrow_forward:")


def cards(items: list[dict], cols: int = 3) -> str:
    """items: dict(icon, title, body, big, meta, tone, stamps=[(text, tone)]) -> grid of cards. Values may hold <b>."""
    out = []
    for it in items:
        ic = f'<span class="ic">{icon(it["icon"])}</span>' if it.get("icon") else ""
        big = f'<div class="big">{it["big"]}</div>' if it.get("big") else ""
        body = f'<p>{it["body"]}</p>' if it.get("body") else ""
        meta = f'<div class="meta">{it["meta"]}</div>' if it.get("meta") else ""
        yn = ""
        if it.get("yn"):
            yn = '<ul class="st-yn">' + "".join(
                f'<li>{icon("check_circle") if ok else icon("cancel")}<span>{e(t)}</span></li>'.replace(
                    'class="ms"', f'class="ms {"y" if ok else "n"}"', 1) for t, ok in it["yn"]) + "</ul>"
        stamps = ""
        if it.get("stamps"):
            stamps = '<div class="stamps">' + "".join(f'<span class="cc-stamp {tn}">{e(t)}</span>' for t, tn in it["stamps"]) + "</div>"
        out.append(f'<div class="st-card {it.get("tone", "")}">{ic}<h4>{e(it["title"])}</h4>{big}{body}{yn}{meta}{stamps}</div>')
    return f'<div class="st-cards" style="--cols:{cols}">{"".join(out)}</div>'


def nums(items: list[tuple[str, str, str]], cols: int = 4) -> str:
    """Big numbers: (value, label, note)."""
    cells = "".join(f'<div><strong>{e(v)}</strong><span>{e(l)}</span>{f"<em>{e(n)}</em>" if n else ""}</div>' for v, l, n in items)
    return f'<div class="st-nums" style="--cols:{cols}">{cells}</div>'


def chips(groups: list[tuple[str, str, list[tuple[str, str]], str]]) -> str:
    """groups: (title, note, [(name, tooltip)], tone ok|out) -> HTML of name chips grouped by what happened to them."""
    out = []
    for title, note, items, tone in groups:
        if not items:
            continue
        cs = "".join(f'<span class="st-chip {tone}" title="{e(tip)}">{e(nm)}</span>' for nm, tip in items)
        out.append(f'<div class="st-fate"><b>{e(title)}</b><small>{e(note)}</small><div class="st-chips">{cs}</div></div>')
    return f'<div class="st-fates">{"".join(out)}</div>'


def shrink(stages: list[tuple[int, str]], height: int = 150) -> str:
    """Bars that shrink with the count (square-root scale so small numbers stay visible)."""
    top = max(v for v, _ in stages) or 1
    cells = []
    for k, (v, label) in enumerate(stages):
        h = max(6, int(height * (v / top) ** 0.5))
        last = " last" if k == len(stages) - 1 else ""
        cells.append(f'<div class="{last.strip()}"><div class="bar" style="--h:{height}px"><i style="height:{h}px"></i></div><strong>{v:,}</strong><span>{e(label)}</span></div>')
    return f'<div class="st-shrink">{"".join(cells)}</div>'
