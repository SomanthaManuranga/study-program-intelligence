"""Figures for the joint report, from results/joint_v2 and data/interim/joint (run from the repository root)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

OUT = Path("docs/report_joint/figures")
R = Path("results/joint_v2")
short = lambda k: k.split(" | ")[0].replace("A160 elektrotechnik", "Elektrotechnik").replace("A279 ", "").replace("A308 Kommunikation und Soziale Medien", "Kommunikation & Soz. Medien") \
    .replace("Datenwissenschaft, Data Science", "Data Science").replace("Medien-, Multimediatechnik", "Medientechnik") + " " + k.split(" | ")[1]
plt.rcParams.update({"font.size": 9, "figure.dpi": 200})

C = pd.read_csv(R / "v2_candidates.csv")
P = C[C["passes"] == True].copy()
P["label"] = P["key"].map(short)
P["new teaching"] = P["N max"] + P["X max"]
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.scatter(P["new teaching"], P["new to OTH 2032"], s=40 + 4 * P["labour value"].clip(lower=0) ** 2, c=["#1f5fa8" if x == 0 else "#d9822b" for x in P["X max"]], alpha=0.85, edgecolor="k", linewidth=0.5)
OFF = {"Technische Informatik BA": (-10, -12), "Informatik BA": (6, 4)}
for lab, x, y in zip(P["label"], P["new teaching"], P["new to OTH 2032"]):
    ax.annotate(lab, (x, y), xytext=OFF.get(lab, (5, 3)), textcoords="offset points", fontsize=7)
ax.set_xlabel("New teaching needed (credits of the programme, upper value over its handbooks)")
ax.set_ylabel("First-years new to OTH in 2032 (model)")
ax.set_title("The eight passers: students against teaching effort\n(blue: no new staff; orange: some new staff; size: future job demand)", fontsize=8.5)
ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(OUT / "passers_scatter.png"); plt.close(fig)

d = json.load(open(R / "v2_decision.json", encoding="utf-8"))
first = pd.Series(d["by variant"]["version 2 (main)"]["first in draws"])
S = pd.read_csv(R / "v2_sweep.csv", index_col=0)
keys = [k for k in P["key"]]
df = pd.DataFrame({"weight draws (rules fixed)": first.reindex(keys).fillna(0), "rule sweep (all rules varied)": S["win share"].reindex(keys).fillna(0)})
df.index = [short(k) for k in keys]
df = df.sort_values("weight draws (rules fixed)", ascending=True)
fig, ax = plt.subplots(figsize=(6.2, 3.6))
df.plot.barh(ax=ax, color=["#1f5fa8", "#9bbbe0"], width=0.75)
ax.set_xlabel("Share of draws in which the programme comes first")
ax.axvline(0.8, ls="--", c="grey", lw=0.8); ax.text(0.79, len(df) - 0.6, "80 % bar", fontsize=7, color="grey", ha="right")
ax.legend(fontsize=7, loc="lower right"); ax.grid(axis="x", alpha=0.3)
fig.tight_layout(); fig.savefig(OUT / "first_shares.png"); plt.close(fig)

N = json.load(open("data/interim/joint/demand.json", encoding="utf-8"))["north"]["regions"]
N = pd.DataFrame(N).set_index("region").loc[["north", "south", "west", "east"]]
fig, axes = plt.subplots(1, 2, figsize=(6.2, 2.8))
N[["German first-years per offer", "first-years per offer"]].plot.bar(ax=axes[0], color=["#9bbbe0", "#1f5fa8"], rot=0, width=0.75)
axes[0].set_title("First-years per full-time bachelor\nprogramme, EMI subjects, 2024", fontsize=8); axes[0].legend(["German only", "all"], fontsize=7); axes[0].set_xlabel("")
N[["change of German first-years 2019-2024 %", "change of foreign first-years 2019-2024 %"]].plot.bar(ax=axes[1], color=["#9bbbe0", "#d9822b"], rot=0, width=0.75)
axes[1].set_title("Change of first-years\n2019-2024 (%)", fontsize=8); axes[1].legend(["German", "international"], fontsize=7); axes[1].axhline(0, c="k", lw=0.6); axes[1].set_xlabel("")
fig.tight_layout(); fig.savefig(OUT / "north_south.png"); plt.close(fig)
print("ok")
