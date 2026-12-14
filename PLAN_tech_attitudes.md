# Plan: Does growth experience predict openness to technological change?

Status: design pre-specified 2026-12-13, before any growth–technology relationship has been estimated or plotted. Changes after results come in should be logged in §9.

## 1. Question

Are people who have lived through faster economic growth more optimistic about, and open to, technological change? And is that specific to technology, or just general positivity?

The method is Besley, Dann & Dray (QJE 2026): measure each respondent's lifetime experience of national GDP-per-capita growth, then compare cohorts within countries over time.

## 2. Lessons from the replication that shape this design

- The data pipeline is validated:
  - the survey build matches the authors' cleaned IVS exactly
  - growth experience matches equation (2) and their cohort panel
- **Use our corrected growth series** (build B). The authors' Maddison file has an interpolation error (post-Soviet states 1974–80, North Korea 1944–90, pre-1950 gaps) and bad Czech/Slovak splices.
- On the WVS/EVS, the specifications with **country × survey-year FE reproduced the paper** (0.013 vs 0.012). The country-FE-only spec did not (0.006 vs 0.042), probably because it leans on within-country time variation that the WVS/EVS samples only sparsely.
- So **country × survey-year FE is the preferred specification**. It identifies the effect purely from cohort differences within the same country and survey year.
- In the WVS/EVS, trust in others came out negative and significant, so it is **not** used as a falsification outcome here.

## 3. Data

### Phase 1: WVS + EVS (in hand)
Build the same harmonised respondent file as the replication, extended with the variables below.

### Phase 2: follow-up datasets (download when Phase 1 is done)
| Dataset | Outcome | Notes |
|---|---|---|
| World Risk Poll 2019/2021/2023/2025 (free) | AI will mostly help / mostly harm people in your country over 20 years | Confirm which waves carry it |
| Wellcome Global Monitor 2018 (UK Data Service login) | Will science & technology improve life for the next generation? | Pairs with WVS E218 |
| Wellcome Global Monitor 2020 | Check whether microdata exist | |
| Latinobarometer 2017/18/20/23 (registration) | AI/robots will take jobs (4-point) | Wording changes every round; treat as a separate outcome |

**Reconnaissance results (2026-12-13).** Wording checked from questionnaires and dictionaries. Supersedes the table above where they differ.

| Source | Item | Waves | N / countries | Age | Birthplace | Access |
|---|---|---|---|---|---|---|
| World Risk Poll | "Will AI mostly help or mostly harm people in [country] in the next 20 years?": help / harm / no opinion / neither / DK. **Not in 2023 or 2025** | 2019 (L4C), 2021 (WP22227) | 139k/142; 118k/121 substantive | exact | none | Free, CC BY-SA; harmonised parquet on GitHub. **Downloaded** to `data/raw/world_risk_poll/` |
| World Risk Poll | Same help/harm question for GM food (L4A) and nuclear power (L4B) | 2019 | same | | | comparison technologies |
| Wellcome Global Monitor | "Will S&T help improve life for the next generation?" | **2018 only** | ~140 countries | ? | ? | UK Data Service (login) |
| Wellcome Global Monitor | S&T will increase/decrease jobs in local area in next 5 years (W10); scientists' work benefits most/some/few (W8); trust science (W6); science's impact on your health/environment (W11A/B) | 2018 and 2020 | 2020: 119k/113 | exact (2020) | none | 2020 free CSV (checked; not kept in project) |
| Latinobarometer | "La inteligencia artificial y la robótica harán desaparecer más puestos de trabajo que los que creará" (4-pt agree) | 2017 (P56N.A), 2020 (P29ST.H): identical wording | ~20k/18 per round | birth date (S17/S22) | not seen | Free download; **redistribution prohibited** |
| Latinobarometer | "Los robots van a quitarme mi empleo de aquí a 10 años o más" (4-pt agree) | 2020 (P29N.E), 2023 (P30STIN.A): identical | | | | |
| Latinobarometer | Technology beneficial or harmful for your job (P57N); robots taking your job, by timing (P61N); a robot attitudes battery | 2018 only | | | | |
| Latinobarometer | Science & technology can endanger our jobs (P56N.B) | 2017 | | | | |

E016 vs E234, among 240k WVS w5–7 respondents asked both: r = 0.16 at the individual level, the same within country-years, and 0.16 across 173 country-year means. They are not interchangeable.

Each Phase 2 outcome is analysed **separately**, with the same specification. These items are mostly one or two survey rounds per country, so they support the country × year spec, but there's little within-country time variation.

Before building any of them, confirm item wording in the codebook and check that year of birth (or age) and birthplace are present.

## 4. Variables

### Outcomes
| Role | Var | Wording | Coding | Coverage |
|---|---|---|---|---|
| **Main** | E016 | "More emphasis on the development of technology" (a change that might happen in the near future): good thing / don't mind / bad thing | 1 = good thing; 0 = don't mind or bad | WVS w1–7, EVS 1981/1990/1999; 1981–2023; 116 countries; 380 country-years; ~515k respondents |
| Robustness | E016 (ordered) | same | good = 1, don't mind = 0.5, bad = 0 | same |
| Robustness | E234 | World is better off / worse off because of science & technology, 1–10 | continuous, standardised | WVS w5–7; 2005–2023; 93 countries |

Don't know and no answer are set to missing (about 3%). All outcomes are standardised on the estimation sample, as in the paper.

### Comparison outcomes (is it specific to technology?)
| Var | Item | Direction | Missing in E016 waves |
|---|---|---|---|
| A170 | Life satisfaction, 1–10 | as is | none |
| F063 | Importance of God, 1–10 | as is | none |
| C006 | Household financial satisfaction, 1–10 | as is | EVS 1999 |
| E039 | Competition good (1) vs harmful (10) | flipped so higher = pro-competition | WVS w1, EVS 1981 |
| E069_11 | Confidence in government (binary, as in replication) | as is | WVS w1 and all EVS E016 waves |

### Treatment
Lifetime growth experience, built exactly as in the replication, with two weightings:
- **λ = 1**: the paper's baseline, with the most weight on recent years.
- **λ = 0**: unweighted lifetime average, the closer match to "growth is the norm."

Both are reported with equal prominence. No full λ grid.

### Controls
- **Baseline (the paper's):** ln GDP per capita in birth year; age FE; subregion × birth-year FE; survey × survey-year FE; sex, marital status, religious denomination, education (each categorical, with a "missing" category).
- **Version without education.** Education plausibly mediates the effect (growth → schooling → tech optimism), so the baseline may understate the total association.
- **Deliberately excluded** because they are plausibly caused by growth: income, religiosity, life/financial satisfaction. The exception is the secondary specification in §5.3.

### Same-battery index (for §5.2)
`battery_good` = number of "good thing" answers on the two other future-change items asked in every wave: E015 (less importance placed on work) and E018 (greater respect for authority). Range 0–2.

Robustness: share of "good thing" across all battery items asked in that wave (E014, E015, E017, E018, E019, E020; several drop out after WVS w4).

## 5. Specifications

All estimates are unweighted OLS with SEs clustered by country and singletons dropped, following the paper's Table I code.

### 5.1 Main estimates
```
y_i = β·growth_exp(λ) + θ·ln_gdppc_birth + FE + demographics + ε
```
| | FE | Role |
|---|---|---|
| Spec A | country, survey × year, subregion × birth year, age | Paper's Table I col 1 |
| **Spec B** | **country × survey-year**, survey × year, subregion × birth year, age | **Preferred** (Table I col 2) |

That gives 2 specs × 2 λ for E016, plus the same four for each robustness outcome. These are the headline results.

### 5.2 Is it specific to technology?
1. **Comparison outcomes.** Run Spec B (λ = 0 and 1) on each comparison outcome. Each runs on its own available sample, and E016 is re-estimated on that same sample alongside it.
   - If β is clearly larger for E016 than for life satisfaction, the effect is specific to technology.
   - If it is similar across all of them, it reflects general positivity.
2. **Same-battery control.** E016 with `battery_good` added as a categorical control. This absorbs yes-saying and general enthusiasm for change.
3. **Secondary:** E016 controlling for A170 and C006. Read this as "beyond general mood", not as a causal decomposition.

### 5.3 Falsification and robustness
- **Pre-birth placebo:** replace growth experience with average growth over the 5, 10 and 15 years before birth. It should be null.
- **Drop post-communist countries:** former USSR, Central and Eastern Europe, and the Balkans. Soviet-era techno-optimist schooling coincides with the 1990s growth collapse for the same cohorts.
- **Lifetime democracy experience:** V-Dem polyarchy from the authors' package (`vdem_democracy.tab`), weighted with the same λ as growth and added as a control.
- **WVS-only sample:** checks that the EVS 1981–1999 waves, which have no birthplace information, aren't driving results.
- **Authors' original growth series:** shows the interpolation fix doesn't matter.

### 5.4 Reading the results
- **Headline:** Spec B, E016, at both λ = 0 and λ = 1.
- **Support for the hypothesis:** β > 0 in Spec B, a null pre-birth placebo, and a larger E016 β than the life-satisfaction β.
- **Expected precision:** the trust replication gave SE ≈ 0.010 in Spec B with ~430k respondents, and E016 has a similar sample. So effects much below about 0.02 SD won't be distinguishable from zero.
- **Reporting:** every estimate in §5.1–5.3 goes in the results table, whatever its sign.

## 6. Implementation

| Step | Script | Work |
|---|---|---|
| 1 | `01_build_ivs.py` | Add E014, E015, E017–E020, A170, C006, E039, F063. E016 and E234 are already kept. Recode outcomes; build `battery_good` |
| 2 | `00_download.py` | Add `vdem_democracy.tab` from the authors' package |
| 3 | `03_experience.py` | Extend cells to every country × survey-year × birth year in the E016 sample (it reaches back to 1981). Add lifetime democracy experience |
| 4 | `05_tech_regress.py` | §5.1–5.3 → `output/tech_results.csv` |
| 5 | `06_tech_figures.py` | Charts (house style) |
| 6 | Phase 2 | Download and harmonise WRP / WGM / Latinobarometer; rerun §5.1 for each outcome |

## 7. Charts for the post (house style)
1. **Cohort plot** in the style of the paper's Figure V: decade-of-birth cohort average growth experience vs share saying more emphasis on technology is good, for 4 countries with contrasting growth histories. Countries are chosen by growth history before looking at the attitude data, e.g. Japan, China, Spain, Poland.
2. **Coefficient plot** (Spec B, both λ): E016, E234, comparison outcomes, pre-birth placebo.
3. Optional: E016 coefficient with and without the battery control and the mood controls.

## 8. Blog post outline
Lead with the Spec B E016 result. Then:
1. Method recap, linking to the replication post
2. Cohort chart
3. Coefficient chart: is it technology or general positivity?
4. Robustness in brief
5. Reproducing this analysis

## 9. Change log
- 2026-12-13 (before any estimation): scope for the first pass is WVS/EVS (E016 main, E234) plus the World Risk Poll AI question (2019, 2021). Wellcome waits for UK Data Service access; Latinobarometer deferred.
  - AI coding: main = "mostly help" (1) vs "mostly harm" (0), with no opinion / neither / DK / refused dropped. Robustness = help (1) vs harm, no opinion or neither (0), with DK/refused dropped.
  - Same coding for the 2019 GM food and nuclear power items, which serve as comparison technologies in §5.2.
  - WRP controls: the paper's set minus marital status and religion, which aren't in the WRP harmonised block. So sex and education (Gender, Education), age FE, subregion × birth-year FE, survey-year FE.
  - Birth year = survey year − age. WRP has no birthplace, so all respondents are kept, as the paper does when birthplace is missing.
  - V-Dem democracy robustness is deferred to a second pass.
  - Automation/jobs-threat items (Latinobarometer, Wellcome W10) are out of scope for this post; a possible separate post later.
- 2026-12-13: design agreed. Main outcome E016; robustness E234 (initially chosen as main, reverted because it only covers 2005–2023). λ ∈ {0, 1}.
- 2026-12-13: Write-up as a null result, per the pre-specified decision rule. The post motivates with the China–US contrast, the experience-effects literature and the culture-of-growth argument, and shows the raw cross-country scatter (correlations 0.08 for E016 and 0.12 for AI) before the within-country estimates. The failed pre-birth placebo is reported as a limitation. No exploratory specifications were added.
