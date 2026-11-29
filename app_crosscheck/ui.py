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
html, body {{ background: var(--paper); }}
/* the page paint lives on <body>; every Streamlit layer above the 3D canvas is see-through (old and new versions) */
.stApp, [data-testid="stApp"], [data-testid="stAppViewContainer"], section.main, [data-testid="stMain"],
[data-testid="stHeader"], header.stAppHeader {{ background: transparent !important; }}
.stApp {{ color: var(--ink); }}
[data-testid="stMain"], section.main, [data-testid="stHeader"] {{ position: relative; z-index: 1; }}
[data-testid="stSidebar"] {{ z-index: 2; }}
.block-container, [data-testid="stMainBlockContainer"] {{ padding-top: 2.2rem; padding-left: 3rem; padding-right: 3rem;
  max-width: 1640px !important; }}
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

/* text stays legible over the animated network: a soft halo in the page colour */
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3,
[data-testid="stMain"] [data-testid="stCaptionContainer"], [data-testid="stMain"] [data-testid="stMarkdownContainer"] > p,
.cc-rail b, .cc-rail span, .cc-rail em {{ text-shadow: 0 0 3px var(--paper), 0 0 8px var(--paper), 0 0 14px var(--paper); }}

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
    "band_low": "Coverage band, lower end", "band_high": "Coverage band, upper end", "below_band_action": "Below the band", "above_band_action": "Above the band", "handbook_check": "Handbook test",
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


# three.js ships with the app (app_crosscheck/static, served by Streamlit); the CDN copy is only a fallback.
THREE_LOCAL = "/app/static/three.min.js"
THREE_URL = "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"
_NETWORK_JS = r"""/* 3D module network behind the cross-check app. Runs in the page itself (injected by a tiny Streamlit component).
   Modules = glowing points, clustered into programmes; links inside and between programmes; pulses travel along links. */
(function () {
  const W = window, D = document;
  if (W.__ccNet) return;
  W.__ccNet = true;
  const THREE_URLS = ["%THREE_LOCAL%", "%THREE_URL%"];
  const log = (m) => W.console && W.console.info("[cc-net] " + m);

  function start() {
    const THREE = W.THREE;
    const reduce = W.matchMedia && W.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const canvas = D.createElement("canvas");
    canvas.id = "cc-net";
    canvas.setAttribute("aria-hidden", "true");
    Object.assign(canvas.style, { position: "fixed", inset: "0", width: "100vw", height: "100vh", zIndex: "0",
      pointerEvents: "none", opacity: "0", transition: "opacity 1.4s ease",
      webkitMaskImage: "linear-gradient(100deg, transparent 18%, rgba(0,0,0,.35) 42%, #000 72%)",
      maskImage: "linear-gradient(100deg, transparent 18%, rgba(0,0,0,.35) 42%, #000 72%)" });
    D.body.prepend(canvas);

    let renderer;
    try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); }
    catch (e) { canvas.remove(); W.__ccNet = false; log("WebGL not available, plain background"); return; }
    renderer.setPixelRatio(Math.min(W.devicePixelRatio || 1, 1.75));
    renderer.setClearColor(0x000000, 0);

    const BG = 0xF5F7FA;
    const scene = new THREE.Scene();
    scene.fog = new THREE.Fog(BG, 14, 40);
    const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 100);
    camera.position.set(0, 0, 24);

    let seed = 20261128;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

    // programmes on a loose shell, modules around them
    const N_CL = 14, PER = 28, centers = [];
    for (let c = 0; c < N_CL; c++) {
      const y = 1 - ((c + 0.5) / N_CL) * 2, r = Math.sqrt(1 - y * y), th = c * 2.399963;
      centers.push(new THREE.Vector3(Math.cos(th) * r * 10.5, y * 7, Math.sin(th) * r * 10.5));
    }
    const pts = [], cl = [];
    centers.forEach((ctr, c) => {
      for (let i = 0; i < PER; i++) {
        const v = new THREE.Vector3(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize().multiplyScalar(0.5 + Math.pow(rnd(), 0.7) * 2.3);
        pts.push(ctr.clone().add(v)); cl.push(c);
      }
    });

    // links: 2 nearest neighbours inside a programme, plus links between neighbouring programmes
    const key = new Set(), inner = [], outer = [];
    const add = (arr, a, b) => { const k = a < b ? a + "-" + b : b + "-" + a; if (!key.has(k)) { key.add(k); arr.push([a, b]); } };
    for (let i = 0; i < pts.length; i++) {
      const near = [];
      for (let j = 0; j < pts.length; j++) if (j !== i && cl[j] === cl[i]) near.push([pts[i].distanceToSquared(pts[j]), j]);
      near.sort((a, b) => a[0] - b[0]);
      add(inner, i, near[0][1]); add(inner, i, near[1][1]);
    }
    for (let c = 0; c < N_CL; c++) {
      const order = centers.map((p, j) => [centers[c].distanceToSquared(p), j]).sort((a, b) => a[0] - b[0]);
      for (let k = 1; k <= 3; k++) {
        const o = order[k][1];
        for (let m = 0; m < 2; m++) add(outer, c * PER + Math.floor(rnd() * PER), o * PER + Math.floor(rnd() * PER));
      }
    }

    const group = new THREE.Group();
    group.position.set(7.5, -1.5, 0);          // sit to the right, behind the margin rather than the text
    scene.add(group);
    const lineGeo = (edges) => {
      const a = new Float32Array(edges.length * 6);
      edges.forEach(([i, j], n) => { a.set([pts[i].x, pts[i].y, pts[i].z, pts[j].x, pts[j].y, pts[j].z], n * 6); });
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(a, 3)); return g;
    };
    group.add(new THREE.LineSegments(lineGeo(inner), new THREE.LineBasicMaterial({ color: 0x1F4E79, transparent: true, opacity: 0.22, fog: true })));
    group.add(new THREE.LineSegments(lineGeo(outer), new THREE.LineBasicMaterial({ color: 0x3E8ED0, transparent: true, opacity: 0.32, fog: true })));

    // round soft sprite for points
    const sprite = (() => {
      const c = D.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d");
      const grd = g.createRadialGradient(32, 32, 0, 32, 32, 32);
      grd.addColorStop(0, "rgba(255,255,255,1)"); grd.addColorStop(0.35, "rgba(255,255,255,0.95)");
      grd.addColorStop(0.6, "rgba(255,255,255,0.35)"); grd.addColorStop(1, "rgba(255,255,255,0)");
      g.fillStyle = grd; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); return t;
    })();
    const palette = [new THREE.Color(0x1F4E79), new THREE.Color(0x2D6CA8), new THREE.Color(0x3E8ED0), new THREE.Color(0x5B7FA6)];
    const pos = new Float32Array(pts.length * 3), col = new Float32Array(pts.length * 3);
    pts.forEach((p, i) => { pos.set([p.x, p.y, p.z], i * 3); const k = palette[Math.floor(rnd() * palette.length)]; col.set([k.r, k.g, k.b], i * 3); });
    const pg = new THREE.BufferGeometry();
    pg.setAttribute("position", new THREE.BufferAttribute(pos, 3)); pg.setAttribute("color", new THREE.BufferAttribute(col, 3));
    group.add(new THREE.Points(pg, new THREE.PointsMaterial({ size: 0.42, map: sprite, vertexColors: true, transparent: true,
      depthWrite: false, opacity: 0.9, fog: true })));

    // programme hubs: larger, paler halos
    const hg = new THREE.BufferGeometry();
    hg.setAttribute("position", new THREE.BufferAttribute(new Float32Array(centers.flatMap((c) => [c.x, c.y, c.z])), 3));
    group.add(new THREE.Points(hg, new THREE.PointsMaterial({ size: 2.4, map: sprite, color: 0x9CC3E6, transparent: true,
      depthWrite: false, opacity: 0.45, fog: true })));

    // pulses travelling along links
    const ALL = inner.concat(outer), NP = 70;
    const pulses = Array.from({ length: NP }, () => ({ e: Math.floor(rnd() * ALL.length), t: rnd(), s: 0.004 + rnd() * 0.008 }));
    const ppos = new Float32Array(NP * 3);
    const pgeo = new THREE.BufferGeometry(); pgeo.setAttribute("position", new THREE.BufferAttribute(ppos, 3));
    group.add(new THREE.Points(pgeo, new THREE.PointsMaterial({ size: 0.55, map: sprite, color: 0x1C9BD6, transparent: true,
      depthWrite: false, opacity: 0.95, fog: true })));
    const placePulses = () => {
      pulses.forEach((p, n) => {
        const [i, j] = ALL[p.e], a = pts[i], b = pts[j];
        ppos[n * 3] = a.x + (b.x - a.x) * p.t; ppos[n * 3 + 1] = a.y + (b.y - a.y) * p.t; ppos[n * 3 + 2] = a.z + (b.z - a.z) * p.t;
      });
      pgeo.attributes.position.needsUpdate = true;
    };

    const resize = () => { const w = W.innerWidth, h = W.innerHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); };
    resize(); W.addEventListener("resize", resize);
    const mouse = { x: 0, y: 0 };
    W.addEventListener("mousemove", (e) => { mouse.x = e.clientX / W.innerWidth - 0.5; mouse.y = e.clientY / W.innerHeight - 0.5; });

    let raf = 0, t0 = performance.now();
    const frame = (now) => {
      const t = (now - t0) / 1000;
      group.rotation.y = t * 0.035;
      group.rotation.x = Math.sin(t * 0.05) * 0.18;
      camera.position.x += (mouse.x * 4 - camera.position.x) * 0.03;
      camera.position.y += (-mouse.y * 3 - camera.position.y) * 0.03;
      camera.lookAt(4, -1, 0);
      pulses.forEach((p) => { p.t += p.s; if (p.t > 1) { p.t = 0; p.e = Math.floor(rnd() * ALL.length); } });
      placePulses();
      renderer.render(scene, camera);
      if (!reduce) raf = W.requestAnimationFrame(frame);
    };
    placePulses(); frame(performance.now());
    requestAnimationFrame(() => (canvas.style.opacity = "0.8"));
    D.addEventListener("visibilitychange", () => {
      if (reduce) return;
      if (D.hidden) W.cancelAnimationFrame(raf); else raf = W.requestAnimationFrame(frame);
    });
    W.__ccNetStop = () => { W.cancelAnimationFrame(raf); renderer.dispose(); canvas.remove(); W.__ccNet = false; };
  }

  function boot() { try { start(); log("3D background running"); } catch (e) { W.__ccNet = false; log("start failed: " + e); } }
  // Streamlit serves static files as text/plain, which a script tag with src refuses, so the local copy is fetched as text.
  function load(i) {
    if (i >= THREE_URLS.length) { W.__ccNet = false; log("three.js could not be loaded, plain background"); return; }
    const url = THREE_URLS[i], next = () => { log("could not load " + url); load(i + 1); };
    if (url.startsWith("/")) {
      W.fetch(url).then((r) => (r.ok ? r.text() : Promise.reject(r.status))).then((code) => {
        const s = D.createElement("script"); s.textContent = code; D.head.appendChild(s);
        if (W.THREE) boot(); else next();
      }).catch(next);
    } else {
      const s = D.createElement("script");
      s.src = url; s.onload = boot; s.onerror = () => { s.remove(); next(); };
      D.head.appendChild(s);
    }
  }
  if (W.THREE) boot(); else load(0);
})();
"""


def background_component(on: bool) -> str:
    """HTML for a zero-height Streamlit component that starts (or stops) the 3D network in the parent page."""
    import json
    code = json.dumps(_NETWORK_JS.replace("%THREE_URL%", THREE_URL).replace("%THREE_LOCAL%", THREE_LOCAL))
    if on:
        body = f"if (!P.__ccNet) {{ const s = D.createElement('script'); s.textContent = {code}; D.body.appendChild(s); }}"
    else:
        body = "if (P.__ccNetStop) P.__ccNetStop();"
    return f"<script>(function(){{ const P = window.parent, D = P.document; try {{ {body} }} catch (e) {{ console.warn('[cc-net] background script blocked: ' + e); }} }})();</script>"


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
