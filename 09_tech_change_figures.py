"""Charts for the technology-change follow-up post (house style; PLAN_tech_change.md §7).

fig4  Long-run TFP growth vs GDP-per-worker growth by country, 1955-2022
fig5  core3 technology-adoption index, stacked by component, for four countries
fig6  Coefficient plot: GDP growth vs technology-change experience (Spec B)
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DER = ROOT / "data" / "derived"
OUT = ROOT / "output"
BLUE, ORANGE, RED, SLATE = "#2c7bb6", "#e08214", "#d7191c", "#3d3d3d"


def style(ax):
    ax.grid(axis="y", ls="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)


def fig4():
    t = pd.read_parquet(DER / "tech_proxies.parquet")
    t = t[t.year.between(1955, 2022)].dropna(subset=["g_tfp", "g_ypw"])
    n = t.groupby("ccode").size()
    m = t[t.ccode.isin(n[n >= 50].index)].groupby("ccode")[["g_tfp", "g_ypw"]].mean() * 100
    r = m.corr().iloc[0, 1]
    fig, ax = plt.subplots(figsize=(11, 6))
    lim = [min(m.min().min(), -1.5) - 0.3, m.max().max() + 0.3]
    ax.plot(lim, lim, color="grey", lw=1.4, ls="--", alpha=0.6)
    ax.axhline(0, color="grey", lw=0.8, alpha=0.5)
    ax.scatter(m.g_ypw, m.g_tfp, s=36, color=BLUE, alpha=0.8, edgecolor="white", lw=0.6)
    offsets = {"IND": (-22, 6), "JPN": (6, 6)}
    for cc in ["KOR", "CHN", "TWN", "USA", "IND", "NGA", "JPN", "BRA", "IRL", "VEN"]:
        if cc in m.index:
            ax.annotate(cc, (m.loc[cc, "g_ypw"], m.loc[cc, "g_tfp"]), xytext=offsets.get(cc, (5, 3)),
                        textcoords="offset points", fontsize=9, color=SLATE)
    ax.text(lim[1] - 0.1, lim[1] - 0.35, "All growth from TFP", ha="right", va="top",
            fontsize=9.5, color="grey", rotation=0)
    ax.set_xlim(lim); ax.set_ylim(lim[0], lim[1])
    ax.set_xlabel("Average annual growth in GDP per worker, 1955–2022 (%)", fontsize=12)
    ax.set_ylabel("Average annual TFP growth, 1955–2022 (%)", fontsize=12)
    ax.set_title(f"Countries that grew faster mostly had faster TFP growth (r = {r:.2f})",
                 fontsize=13, fontweight="bold")
    style(ax)
    fig.tight_layout()
    fig.savefig(OUT / "growthtech_fig4_tfp_vs_growth.png", dpi=150, bbox_inches="tight")
    print(f"fig4: {len(m)} countries, r = {r:.2f}")


def fig5():
    t = pd.read_parquet(DER / "tech_proxies.parquet")
    t = t[t.year.between(1950, 2023)]
    names = {"KOR": "South Korea", "USA": "United States", "IND": "India", "NGA": "Nigeria"}
    fig, axes = plt.subplots(1, 4, figsize=(14, 4.6), sharey=True)
    for ax, (cc, nm) in zip(axes, names.items()):
        s = t[t.ccode == cc].set_index("year")[["elec01", "tel01", "net01"]] / 3
        s = s.dropna()
        ax.stackplot(s.index, s.elec01, s.tel01, s.net01, colors=[BLUE, ORANGE, RED], alpha=0.85,
                     edgecolor="white", lw=0.6,
                     labels=["Electricity", "Telephone (fixed + mobile)", "Internet"])
        ax.set_title(nm, fontsize=13, fontweight="bold")
        ax.set_xlim(1950, 2023); ax.set_ylim(0, 1)
        style(ax)
    axes[0].set_ylabel("Technology-adoption index (0–1)", fontsize=12)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=9.5, framealpha=0.9,
               bbox_to_anchor=(0.5, -0.06))
    fig.suptitle("Each third of the index is one technology's spread through the population",
                 fontsize=13, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(OUT / "growthtech_fig5_core3_countries.png", dpi=150, bbox_inches="tight")
    print("fig5 saved")


def fig6():
    r = pd.read_csv(OUT / "tech_change_results.csv")
    m = r[((r.block == "main") & (r.label == "baseline")) | (r.block == "specificity")]
    outcomes = [("tech_good", "More emphasis on technology\nis good (E016)"),
                ("e234", "World better off because of\nscience & technology (E234)"),
                ("ai_help", "AI will mostly help\n(World Risk Poll)"),
                ("life_sat", "Life satisfaction\n(comparison, E016 sample)")]
    rows = [  # (label, proxy, col, regressor prefix, colour)
        ("GDP growth (published measure)", "g_tfp", "1", "gexp", SLATE),
        ("TFP growth", "g_tfp", "2", "g_tfp", BLUE),
        ("TFP growth, controlling for\nfactor accumulation", "g_tfp", "4", "g_tfp", BLUE),
        ("Factor accumulation,\ncontrolling for TFP growth", "g_tfp", "4", "g_factor", BLUE),
        ("GDP growth (published measure)", "core3", "1", "gexp", SLATE),
        ("Technology adoption (core3)", "core3", "2", "core3", ORANGE),
        ("Technology adoption,\ncontrolling for GDP growth", "core3", "3", "core3", ORANGE),
        ("GDP growth (published measure)", "le_gain", "1", "gexp", SLATE),
        ("Life-expectancy gains", "le_gain", "2", "le_gain", RED),
        ("Life-expectancy gains,\ncontrolling for GDP growth", "le_gain", "3", "le_gain", RED),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(14, 7), sharey=True, sharex=True)
    ypos = []
    y = 0
    for i, row in enumerate(rows):
        if i in (4, 7):
            y += 0.8
        ypos.append(y); y += 1
    for ax, (out, title) in zip(axes, outcomes):
        for yy, (lab, proxy, col, reg, colr) in zip(ypos, rows):
            for lam, off, mk in [(0, -0.17, "o"), (1, 0.17, "s")]:
                q = m[(m.outcome == out) & (m.proxy == proxy) & (m.col == col) & (m["lambda"] == lam)
                      & m.regressor.str.startswith(reg)]
                if q.empty:
                    continue
                q = q.iloc[0]
                ax.errorbar(q.beta_std, yy + off, xerr=1.96 * q.se_std, fmt=mk, color=colr, ms=5,
                            lw=1.6, capsize=0, mfc=colr if lam == 1 else "white")
        ax.axvline(0, color="grey", lw=1, alpha=0.6)
        ax.set_xticks([-0.05, 0, 0.05])
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("SD of outcome per SD\nof experience", fontsize=10.5)
        ax.grid(axis="x", ls="--", alpha=0.4)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_yticks(ypos)
    axes[0].set_yticklabels([r[0] for r in rows], fontsize=10)
    axes[0].invert_yaxis()
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", color=SLATE, mfc="white", ls="", label="λ = 0 (lifetime average)"),
         Line2D([], [], marker="s", color=SLATE, ls="", label="λ = 1 (recent years weighted more)")]
    fig.legend(handles=h, loc="lower center", ncol=2, fontsize=9.5, framealpha=0.9,
               bbox_to_anchor=(0.6, -0.05))
    fig.tight_layout()
    fig.savefig(OUT / "growthtech_fig6_tech_change_coefficients.png", dpi=150, bbox_inches="tight")
    print("fig6 saved")


if __name__ == "__main__":
    fig4()
    fig5()
    if (OUT / "tech_change_results.csv").exists():
        fig6()
