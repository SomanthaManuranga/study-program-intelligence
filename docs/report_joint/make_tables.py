"""LaTeX tables for the joint report, generated from results/joint_v2 (run from the repository root)."""
import json
from pathlib import Path

import pandas as pd

OUT = Path("docs/report_joint/tables"); OUT.mkdir(exist_ok=True)
R = Path("results/joint_v2")
NAMES = {"A160 elektrotechnik | BA": "Elektrotechnik BA", "A279 Systems Engineering | BA": "Systems Engineering BA", "A308 Kommunikation und Soziale Medien | BA": "Kommunikation \\& Soziale Medien BA",
         "A342 Business Analytics & Data Science | BA": "Business Analytics \\& Data Science BA", "A227 Computational Engineering Science | BA": "Computational Engineering BA",
         "Datenwissenschaft, Data Science | BA": "Data Science BA", "Datenwissenschaft, Data Science | MA": "Data Science MA", "Medien-, Multimediatechnik | BA": "Medientechnik BA",
         "Medien-, Multimediatechnik | MA": "Medientechnik MA", "Druck-, Medientechnik | MA": "Druck-/Medientechnik MA", "Mikrotechnik, Mikrosystemtechnik | BA": "Mikrosystemtechnik BA",
         "E235 Embedded Systems | MA": "Embedded Systems MA", "E235 Embedded Systems | BA": "Embedded Systems BA", "E221 Robotik und Automatisierung | BA": "Robotik BA",
         "E757 Games Engineering | BA": "Games Engineering BA", "E757 Games Engineering | MA": "Games Engineering MA", "E507 Visual Computing | MA": "Visual Computing MA",
         "E195 Game Design | MA": "Game Design MA", "E199 Game Design | BA": "Game Design BA", "E527 Quantum Engineering | MA": "Quantum Engineering MA",
         "E527 Quantum Engineering | BA": "Quantum Engineering BA", "E513 Elektromobilität und autonomes Fahren | BA": "E-Mobility \\& Autonomous Driving BA"}
name = lambda k: NAMES.get(k, k.replace(" | ", " "))
GATE = {"G1 at least 40 % taught by offered courses": "G1 under 40\\,\\%", "G2 at most 80 %": "G2 over 80\\,\\%", "G4 no lab EMI lacks": "G4 lab",
        "G5 minimum class": "G5 under 20", "L1 new staff within the limit": "L1 staff", "a full-time reference": "part-time only"}
def reason(r):
    if r == "passes": return "\\textbf{passes}"
    r = r.replace("fails: ", "")
    for a, b in GATE.items(): r = r.replace(a, b)
    return r.replace(";", ",")
f = lambda x, d=0: "--" if pd.isna(x) else f"{x:.{d}f}"
pct = lambda x: "--" if pd.isna(x) else f"{100*x:.0f}"

def cand_table(C, path, caption, label):
    C = C.copy()
    C["order"] = (~C["passes"].fillna(False).astype(bool)).astype(int)
    C = C.sort_values(["order", "new to OTH 2032"], ascending=[True, False])
    lines = ["\\begin{table}[htbp]\\centering\\scriptsize", "\\setlength{\\tabcolsep}{3pt}", f"\\caption{{{caption}}}\\label{{{label}}}",
             "\\begin{tabular}{lrrrrrrl}", "\\toprule",
             "Programme & Taught & N & X & First-years & New to OTH & Jobs & Result\\\\",
             " & (\\%) & (cr.) & (cr.) & today & 2032 & 2035 (\\%) & \\\\", "\\midrule"]
    for r in C.to_dict("records"):
        taught = "--" if pd.isna(r.get("overlap min")) else (f"{100*r['overlap min']:.0f}" if abs(r["overlap min"] - r["overlap max"]) < 0.005 else f"{100*r['overlap min']:.0f}--{100*r['overlap max']:.0f}")
        lines.append(f"{name(r['key'])} & {taught} & {f(r.get('N max'))} & {f(r.get('X max'))} & {f(r.get('first-years'))} & {f(r.get('new to OTH 2032'))} & {f(r.get('labour value'),1)} & {reason(r['reason'])}\\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

C = pd.read_csv(R / "v2_candidates.csv")
cand_table(C, OUT / "candidates.tex", "All 21 candidates under the agreed rules (main set). Taught: share of the programme already taught by offered EMI courses (range over its reference handbooks); N: new teaching a current EMI lecturer could take on; X: new teaching that needs new staff (credits, upper value); jobs: projected change of labour demand in the programme's occupations, 2023--2035.", "tab:candidates")
E = pd.read_csv(R / "emerging_candidates.csv")
cand_table(E, OUT / "emerging.tex", "Emerging-technology side analysis (same tests, one reader per module, see Section~\\ref{sec:emerging}).", "tab:emerging")

d = json.load(open(R / "v2_decision.json", encoding="utf-8"))
rows = []
for v, x in d["by variant"].items():
    fd = list(x["first in draws"].items())
    top = f"{name(fd[0][0])} ({100*fd[0][1]:.0f}\\,\\%)" if fd else "--"
    sec = f"{name(fd[1][0])} ({100*fd[1][1]:.0f}\\,\\%)" if len(fd) > 1 else "--"
    rows.append(f"{v.replace('%', '\\%').replace('&', '\\&')} & {len(x['passers'])} & {top} & {sec}\\\\")
(OUT / "sensitivities.tex").write_text("\n".join(["\\begin{table}[htbp]\\centering\\scriptsize", "\\setlength{\\tabcolsep}{3pt}",
    "\\caption{One rule changed at a time: number of passers and the first and second programme with their share of the 10{,}000 weight draws.}\\label{tab:sensitivities}",
    "\\begin{tabular}{p{6.2cm}rll}", "\\toprule", "Rule changed & Passers & First & Second\\\\", "\\midrule"] + rows + ["\\bottomrule", "\\end{tabular}", "\\end{table}"]) + "\n", encoding="utf-8")

reg = pd.read_csv("data/interim/joint/report_refs.csv")
used = set(pd.read_csv(R / "v2_refs.csv")["ref"])
reg = reg[reg["ref"].isin(used | set(reg.loc[reg["key"].str.startswith("E"), "ref"]))]
lines = ["\\begin{longtable}{p{4.2cm}p{4.6cm}p{5.4cm}}", "\\caption{Reference module handbooks used for the module check.}\\label{tab:references}\\\\", "\\toprule",
         "Candidate & Institution & Programme\\\\", "\\midrule", "\\endhead"]
for r in reg.sort_values(["key", "ref"]).to_dict("records"):
    inst = str(r["institution"]).split(" (")[0].replace("&", "\\&")
    prog = str(r["programme"]).replace("&", "\\&").replace("_", " ") + (" [part-time]" if r["part-time"] else "")
    lines.append(f"{name(r['key'])} & {inst} & {prog}\\\\")
lines += ["\\bottomrule", "\\end{longtable}"]
(OUT / "references.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("tables ok", len(reg))
