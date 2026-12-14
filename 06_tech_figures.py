"""Figures for the growth-experience / technology-attitudes post.

fig1: cross-country scatter of tech optimism vs growth in the 30 years before the survey
fig2: lifetime growth experience by birth year, selected countries (the regressor)
fig3: coefficient plot, Spec B, lambda 0 and 1 (tech outcomes, comparison outcomes, placebo)
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BLUE, ORANGE, RED, PURPLE, SLATE = "#2c7bb6", "#e08214", "#d7191c", "#6a3d9a", "#3d3d3d"
OUT = "output"

ivs = pd.read_parquet("data/derived/ivs_ours.parquet")
wrp = pd.read_parquet("data/derived/wrp.parquet")
g = pd.read_parquet("data/derived/growth_mpd.parquet")
gw = g.pivot(index="year", columns="ccode", values="growth_rate")
res = pd.read_csv("output/tech_results.csv")


def prior_growth(c, y, n=30):
    if c not in gw:
        return np.nan
    s = gw.loc[y - n:y - 1, c].dropna()
    return s.mean() * 100 if len(s) >= 0.8 * n else np.nan


# ---------- fig1: cross-country scatter ----------
def latest(df, var, min_year):
    d = df[df.survey_year >= min_year].dropna(subset=[var])
    cy = d.groupby(["ccode", "survey_year"])[var].mean().reset_index()
    cy = cy.sort_values("survey_year").groupby("ccode").tail(1)
    cy["g30"] = [prior_growth(c, y) for c, y in zip(cy.ccode, cy.survey_year)]
    return cy.dropna()


panels = [
    (latest(ivs, "tech_good", 2005), "tech_good",
     "“More emphasis on technology would be a good thing”\n(WVS/EVS, latest wave since 2005)", "Share agreeing (%)"),
    (latest(wrp[wrp.survey_year == 2021], "ai_help", 2021), "ai_help",
     "“AI will mostly help” (vs mostly harm)\n(World Risk Poll 2021)", "Share saying mostly help (%)"),
]
LABEL = ["CHN", "USA", "VNM", "JPN", "KOR", "DEU", "IND", "NGA", "SWE", "ETH", "GBR", "BRA"]
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
stats = {}
for ax, (cy, var, title, ylab) in zip(axes, panels):
    y = cy[var] * 100
    ax.scatter(cy.g30, y, s=28, color=BLUE, alpha=0.55, edgecolor="none")
    for c, col in [("CHN", RED), ("USA", ORANGE)]:
        r = cy[cy.ccode == c]
        ax.scatter(r.g30, r[var] * 100, s=70, color=col, zorder=3)
    for _, r in cy[cy.ccode.isin(LABEL)].iterrows():
        off = {"USA": (6, -12), "GBR": (-30, 4)}.get(r.ccode, (4, 3)) if var == "tech_good" else (4, 3)
        ax.annotate(r.ccode, (r.g30, r[var] * 100), xytext=off, textcoords="offset points", fontsize=8.5)
    b, a = np.polyfit(cy.g30, y, 1)
    xs = np.linspace(cy.g30.min(), cy.g30.max(), 50)
    ax.plot(xs, a + b * xs, color=SLATE, lw=1.4, ls="--")
    rho = np.corrcoef(cy.g30, y)[0, 1]
    stats[var] = dict(n=len(cy), rho=rho, slope=b)
    ax.text(0.02, 0.03, f"{len(cy)} countries, correlation {rho:.2f}", transform=ax.transAxes, fontsize=9.5)
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.set_xlabel("Average annual GDP per capita growth, 30 years before survey (%)", fontsize=12)
    ax.set_ylabel(ylab, fontsize=12)
    ax.grid(axis="y", ls="--", alpha=0.4)
plt.tight_layout()
plt.savefig(f"{OUT}/growthtech_fig1_cross_country.png", dpi=150, bbox_inches="tight")
plt.close()
print("fig1", stats)

# ---------- fig2: lifetime growth experience by birth year ----------
SURVEY = 2020
COUNTRIES = [("KOR", "South Korea", BLUE), ("CHN", "China", RED), ("USA", "United States", ORANGE),
             ("ITA", "Italy", PURPLE), ("JPN", "Japan", SLATE)]
fig, ax = plt.subplots(figsize=(11, 6))
yobs = np.arange(1935, 2001)
for c, name, col in COUNTRIES:
    vals = [gw.loc[yb + 1:SURVEY - 1, c].mean() * 100 for yb in yobs]
    ax.plot(yobs, vals, lw=2.2, marker="o", ms=4, color=col, label=name, markevery=5)
    print("fig2", c, {yb: round(v, 2) for yb, v in zip(yobs, vals) if yb in (1955, 1975, 1990)})
ax.axhline(0, color="grey", lw=1)
ax.set_xlabel("Year of birth", fontsize=12)
ax.set_ylabel("Average annual GDP per capita growth\nfrom birth to 2019 (%)", fontsize=12)
ax.set_title(f"Lifetime growth experience of a respondent surveyed in {SURVEY}, by birth year",
             fontsize=13, fontweight="bold")
ax.legend(fontsize=9.5, framealpha=0.9)
ax.grid(axis="y", ls="--", alpha=0.4)
plt.tight_layout()
plt.savefig(f"{OUT}/growthtech_fig2_experience.png", dpi=150, bbox_inches="tight")
plt.close()

# ---------- fig3: coefficient plot ----------
def pick(outcome, reg, block, label=None, dataset=None):
    r = res[(res.outcome == outcome) & (res.regressor == reg) & (res.block == block) & (res.spec == "B")]
    if label:
        r = r[r.label == label]
    assert len(r) == 1, (outcome, reg, block, label, len(r))
    return r.iloc[0]

rows = [  # (display label, outcome, block, label-filter, group)
    ("More emphasis on technology good (E016)", "tech_good", "main", "baseline", "Technology"),
    ("World better off from science & tech (E234)", "e234", "main", "baseline", "Technology"),
    ("AI will mostly help (WRP)", "ai_help", "main", "baseline", "Technology"),
    ("GM food will mostly help (WRP)", "gm_help", "specificity", "vs gm_help", "Technology"),
    ("Nuclear power will mostly help (WRP)", "nuclear_help", "specificity", "vs nuclear_help", "Technology"),
    ("Life satisfaction", "life_sat", "specificity", "vs life_sat", "Other attitudes"),
    ("Financial satisfaction", "fin_sat", "specificity", "vs fin_sat", "Other attitudes"),
    ("Importance of God", "god_important", "specificity", "vs god_important", "Other attitudes"),
    ("Competition is good", "competition_good", "specificity", "vs competition_good", "Other attitudes"),
    ("Trust in government", "trust_govt", "specificity", "vs trust_govt", "Other attitudes"),
]
fig, ax = plt.subplots(figsize=(11, 6.5))
ypos, labels = [], []
y = 0
prev_group = None
for disp, out, block, lab, grp in rows:
    if grp != prev_group and prev_group is not None:
        y += 0.6
    prev_group = grp
    for k, (reg, col) in enumerate([("gexp_l0", BLUE), ("gexp_l1", ORANGE)]):
        r = pick(out, reg, block, lab)
        yy = y + (k - 0.5) * 0.3
        ax.errorbar(r.beta_std, yy, xerr=1.96 * r.se_std, fmt="o", color=col, ms=5, lw=1.6, capsize=0,
                    label=["Equal weight on every year of life (λ = 0)", "More weight on recent years (λ = 1)"][k]
                    if y == 0 else None)
    ypos.append(y); labels.append(disp)
    y += 1
ax.axvline(0, color="grey", lw=1)
ax.set_yticks(ypos); ax.set_yticklabels(labels, fontsize=10.5)
ax.invert_yaxis()
ax.set_xlabel("Standardized coefficient on lifetime growth experience, with 95% confidence interval",
              fontsize=12)
ax.set_title("Growth experience and attitudes, comparing cohorts within a country and survey year",
             fontsize=13, fontweight="bold")
ax.legend(fontsize=9.5, framealpha=0.9, loc="upper center", bbox_to_anchor=(0.4, -0.1), ncol=2)
ax.grid(axis="x", ls="--", alpha=0.4)
plt.tight_layout()
plt.savefig(f"{OUT}/growthtech_fig3_coefficients.png", dpi=150, bbox_inches="tight")
plt.close()
print("done")
