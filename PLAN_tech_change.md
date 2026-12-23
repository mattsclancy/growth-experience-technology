# Plan: Does experiencing *technological change*, not just growth, predict tech optimism?

Status: draft, 2026-12-15. This is a follow-up to the published post. A reader asked whether the null result holds if the regressor is growth driven by technological change, not GDP growth in general. The design below is written before any proxy has been related to an attitude outcome. The correlations in §3 use no outcome data. Log any change made after outcome results arrive in §9.

## 1. Question

Is the published null for E016 masking an effect of technology-driven growth? There are two versions of the question:

- **(a) Substitution.** Does lifetime exposure to technological change predict tech optimism, when it replaces GDP growth as the regressor?
- **(b) Composition.** Holding total growth fixed, are people more optimistic when more of their lifetime growth came from technology rather than from capital accumulation and schooling?

(a) asks about the total association. (b) is what you get when GDP growth is added as a control. The two answer different questions, and both are reported (§5).

## 2. Candidate proxies

| # | Proxy | Source | Coverage | What it captures | Main weakness |
|---|---|---|---|---|---|
| 1 | **TFP growth** (Δln `rtfpna`) | Penn World Table 11.0 (DataverseNL doi:10.34894/FABVLR; CC BY 4.0) | 120 countries, 1954–2023 | Growth not explained by capital or human capital. The textbook measure of "growth from technology" | A residual. It also picks up capacity utilisation, misallocation, oil and terms-of-trade swings, and mismeasured inputs. It starts in 1954, so older cohorts fall below the 90% coverage rule |
| 1b | **Factor-accumulation growth** (Δln GDP per worker − TFP growth) | PWT 11.0 | same | The non-technology part of growth | Same accounting assumptions |
| 2 | **Internet users, % of population** | ITU via World Bank WDI `IT.NET.USER.ZS` (CC BY 4.0) | 1990–2025, ~200 countries | The technology most respondents have personally watched arrive | Zero almost everywhere before ~1993, so it only varies in surveys from ~2000 on |
| 3 | **Mobile subscriptions per 100** | ITU via WDI `IT.CEL.SETS.P2` | 1960–2025 (≈0 before late 1980s) | Same, with much more leapfrogging: in Africa and South Asia, mobile adoption ran well ahead of income | Same timing limit as internet. Subscriptions exceed 100 with multiple SIMs |
| 4 | **Long-run adoption index**: growth in per-capita use of electricity, telephones, cars, TVs, radios and tractors | CHAT (Comin & Hobijn 2009, NBER w15319), via the DataHub mirror `datahub.io/technology/historical-adoption-of-technology` (ODC-PDDL). Electricity spliced onto WDI `EG.USE.ELEC.KH.PC` after 2001 | 155 countries; most series 1950–2001 | Technology diffusion across the whole lifetime of older cohorts, which internet and mobile can't cover | Most components end ~2000–03. After that the index is electricity alone (§4) |
| 5 | **Life-expectancy gains** (years gained per year) | UN World Population Prospects 2024 | all countries, 1950–2023 | The most widely felt dividend of science: medical and public-health technology | Also driven by income and policy. Probably most relevant to E234 ("science and technology make the world better off") |

Deliberately not used: patents, R&D spending and high-tech exports. They measure where innovation is *produced*, which most respondents never see. They are also concentrated in a few rich countries.

## 3. Lead-off: how correlated are these with GDP per capita growth?

Computed 2026-12-15 (exploratory script: `/private/tmp/claude-501/s/721867622931/scratchpad/corr.py`). No outcome data are used.

### 3.1 Country-year level, 118 countries, 1955–2022

| Correlation with Maddison GDP pc growth | Annual | 10-yr avg | 20-yr avg |
|---|---|---|---|
| PWT GDP pc growth | 0.83 | | |
| PWT TFP growth | 0.70 | 0.58 | 0.58 |
| PWT factor-accumulation growth | 0.19 | 0.37 | 0.41 |

TFP growth and factor growth are nearly uncorrelated with each other (−0.07 to −0.09). Year to year, GDP swings are mostly TFP swings, partly because measured TFP absorbs the business cycle. Over long horizons, both components matter about equally. Across countries' 1955–2022 averages, GDP per worker growth correlates 0.82 with TFP and 0.51 with factor accumulation.

Maddison and PWT GDP per capita growth correlate only 0.83 annually. To make the decomposition add up exactly, §5 uses PWT's own GDP per worker, and Maddison stays the benchmark that links back to the published post.

### 3.2 Lifetime experience, E016 respondents

"Within-FE" means after residualising on the Spec B fixed effects (country × survey-year, survey × year, subregion × birth year, age, demographics) and on ln GDP pc in the birth year. That is the variation the regression actually uses.

| Proxy experience | N | Countries | Raw r with GDP exp | Within-FE r | Within-FE SD / raw SD |
|---|---|---|---|---|---|
| TFP, λ=0 | 267k | 86 | 0.52 | 0.36 | 0.24 |
| TFP, λ=1 | 267k | 86 | 0.52 | 0.64 | 0.19 |
| Factor accumulation, λ=0 | 267k | 86 | 0.57 | 0.22 | 0.24 |
| Factor accumulation, λ=1 | 267k | 86 | 0.53 | 0.20 | 0.15 |
| Internet, mean annual Δ penetration, λ=0 | 377k | 110 | 0.18 | 0.15 | 0.15 |
| Internet, same, λ=1 | 377k | 110 | 0.20 | 0.01 | 0.16 |
| Mobile, mean annual Δ penetration, λ=0 | 377k | 110 | 0.23 | 0.30 | 0.16 |
| Mobile, same, λ=1 | 377k | 110 | 0.33 | 0.25 | 0.18 |
| Internet penetration at ages 15–25 | 393k | 110 | 0.02 | −0.25 | 0.27 |
| Mobile penetration at ages 15–25 | 393k | 110 | 0.10 | −0.14 | 0.23 |

What this tells us for the design:

- **TFP experience has a lot of independent within-country variation.** The within-FE correlation with GDP experience is 0.36 at λ=0, so adding GDP growth as a control is feasible; the variance inflation is small. At λ=1 it is 0.64, which still leaves 59% of the variance.
- **The diffusion proxies are nearly orthogonal to GDP growth experience.** So they really are a different treatment, not a relabelling of the original one. Controlling for GDP growth will barely move them.
- **The TFP sample is smaller.** Because PWT TFP starts in 1954, it drops to 86 countries and 267k respondents, losing older cohorts and early waves. The GDP benchmark has to be re-run on this same sample (§5).
- The two "penetration at ages 15–25" rows are *levels*. They are superseded by the rate-of-change measures in §3.3.

### 3.3 Rate-of-change measures (round 2, 2026-12-15)

Script: `/private/tmp/claude-501/s/721867622931/scratchpad/corr2.py`. Again, no outcome data used. Each row keeps only country-years where the proxy varies across cohorts. Window measures are compared with GDP experience at λ=1.

**Country-year level** (annual change vs Maddison GDP pc growth):

| Proxy | Countries | Annual r | Within-country r | Decade-avg r |
|---|---|---|---|---|
| Internet, Δ pp/yr | 165 | +0.03 | +0.01 | −0.00 |
| Mobile, Δ pp/yr | 165 | +0.13 | +0.13 | +0.21 |
| CHAT index, Δ ln per capita | 155 | +0.18 | +0.18 | +0.29 |
| CHAT electricity only | 152 | +0.21 | +0.21 | +0.30 |
| Life expectancy, years gained/yr | 166 | +0.13 | +0.13 | +0.18 |

**Respondent level, E016 sample:**

| Proxy experience | N | Countries | Raw r | Within-FE r | Within SD / raw SD |
|---|---|---|---|---|---|
| Internet Δpp, lifetime λ=0 / λ=1 | 375k | 110 | 0.22 / 0.22 | 0.15 / 0.03 | 0.16 / 0.18 |
| Mobile Δpp, lifetime λ=0 / λ=1 | 415k | 110 | 0.24 / 0.32 | 0.30 / 0.25 | 0.17 / 0.19 |
| CHAT index, lifetime λ=0 / λ=1 | 402k | 98 | 0.49 / 0.47 | 0.23 / 0.28 | 0.17 / 0.13 |
| CHAT electricity, lifetime λ=0 / λ=1 | 394k | 97 | 0.49 / 0.47 | 0.26 / 0.24 | 0.24 / 0.17 |
| Life-exp gain, lifetime λ=0 / λ=1 | 381k | 111 | 0.31 / 0.31 | −0.03 / 0.09 | 0.33 / 0.24 |
| ~~Internet Δpp at ages 15–25~~ (dropped) | 346k | 110 | 0.12 | −0.08 | 0.36 |
| ~~Mobile Δpp at ages 15–25~~ (dropped) | 383k | 110 | 0.19 | 0.09 | 0.37 |
| CHAT index at ages 15–25 | 392k | 108 | 0.38 | 0.18 | 0.38 |
| Life-exp gain at ages 15–25 | 395k | 111 | 0.22 | 0.02 | 0.66 |

The 40–50 dose-check windows have about 130–160k respondents (only those aged 41+). Their correlations are similar: 0.03–0.18 within FE.

What this adds:

- **Every rate-of-change proxy is distinct from GDP growth experience.** Within the fixed effects, the correlations are at most about 0.3, so controlling for GDP growth will barely move them.
- **Year to year, internet growth is unrelated to GDP growth** (r ≈ 0). It is the cleanest "technology, not growth" variation in the set.
- **CHAT is the most growth-like proxy** (raw r ≈ 0.5), which is unsurprising for electricity and car ownership. Even so, its within-FE correlation is only about 0.25.
- **The 15–25 windows keep much more within-country variation** (≈0.37 of the raw SD) than the lifetime averages (≈0.17), so they should give tighter estimates.

### 3.4 A technology-adoption index that carries forward past CHAT (round 3, 2026-12-15)

Script: `/private/tmp/claude-501/s/721867622931/scratchpad/corr3.py`. No outcome data used.

**Why it's needed:** after ~2001 the round-2 CHAT index is electricity alone. Surveys from 2004 on are 52% of the E016 sample (241k of 464k), so most of the "lifetime" index for those respondents would be a single technology.

**Why the "fully diffused by 2003" idea fails:** at the last CHAT observation (median year 1997–2001), few countries were within 80% of the rich-country level:

| Technology | Countries ≥80% of the rich-country level | Median share of that level |
|---|---|---|
| Radios | 6% | 0.22 |
| TVs | 9% | 0.19 |
| Telephones | 14% | 0.12 |
| Cars | 11% | 0.07 |

So setting post-2003 growth to zero only works for the rich countries, and they are exactly the ones whose index would be measured accurately anyway. For everyone else it would understate recent technology arrival, and that error is correlated with income.

**Fixed-composition index ("core3"):** three technologies with unbroken data from the 1950s (often earlier) to 2023:
- **Electricity:** Δ ln per capita. CHAT production, with growth spliced from WDI consumption after CHAT ends.
- **Telephony:** Δ pp of (fixed + mobile subscriptions) per 100, capped at 100. CHAT telephones are rescaled to WDI fixed lines on 1960–65, then WDI fixed lines and mobile are used.
- **Internet:** Δ pp, zero before 1990. That zero is real: the internet didn't exist yet.

Each component is scaled by its pooled SD over 1950–2023, and the index is their mean, with all three required. The composition never changes. Instead, the *technology* changes: electricity carries the index before 1990 and telephony plus internet after.

Mean contribution to the index by decade:

| Decade | 1950s | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s | 2020s |
|---|---|---|---|---|---|---|---|---|
| Electricity | 0.38 | 0.30 | 0.22 | 0.11 | 0.05 | 0.09 | 0.08 | 0.03 |
| Telephony | 0.01 | 0.01 | 0.04 | 0.04 | 0.14 | 0.40 | 0.12 | 0.02 |
| Internet | 0 | 0 | 0 | 0 | 0.08 | 0.34 | 0.41 | 0.33 |

Lifetime experience, E016 sample:

| Index | N | of which 2004+ | Countries | Raw r with GDP exp | Within-FE r (λ=0 / λ=1) | Within SD / raw SD |
|---|---|---|---|---|---|---|
| **core3** | 368k | 199k | 94 | 0.47 / 0.43 | 0.36 / 0.24 | 0.18 |
| CHAT-6 with saturation imputation | 458k | 238k | 111 | 0.54 / 0.51 | 0.16 / 0.23 | 0.26 / 0.21 |
| Telephony only | 396k | 214k | 106 | 0.30 / 0.37 | 0.35 / 0.32 | 0.19 / 0.21 |
| Electricity only | 394k | 212k | 97 | 0.49 / 0.47 | 0.26 / 0.24 | 0.24 / 0.17 |

Only 1–4% of all countries count as saturated in cars, TVs or radios at CHAT's end, measured on the full country list. The CHAT-6 variant is therefore mostly a mean of whatever is observed: its composition shifts over time, so it is a robustness check only.

### 3.5 core3 rescaled to 0–1 (round 4, 2026-12-15, supersedes the SD scaling in §3.4)

Script: `/private/tmp/claude-501/s/721867622931/scratchpad/corr4.py`. No outcome data used.

Each component is a **level between 0 and 1**, and the index rate is the mean of their annual changes:
- **Telephony:** (fixed + mobile subscriptions per 100, capped at 100) ÷ 100.
- **Internet:** users as a % of population ÷ 100.
- **Electricity:** (ln kWh per capita − ln 30) / (ln 2,000 − ln 30), clipped to [0, 1].
  - The anchors come from the 1990+ relationship between electricity use and electricity *access* (WDI `EG.ELC.ACCS.ZS`).
  - Floor of 30 kWh: the median where access is under 10%.
  - Cap of 2,000 kWh: the median where access is 97–99.5%.
  - So 0 means "essentially no one has electricity" and 1 means "essentially everyone does", which matches the access meaning of the other two components.
  - Levels are spliced: CHAT production per capita, rescaled to WDI consumption per capita on 1990–95.

Electricity index level:

| Country | 1950 | 1970 | 1990 | 2010 | 2022 |
|---|---|---|---|---|---|
| USA | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| Korea | 0.00 | 0.52 | 1.00 | 1.00 | 1.00 |
| China | 0.00 | 0.34 | 0.67 | 1.00 | 1.00 |
| India | 0.00 | 0.26 | 0.52 | 0.72 | 0.85 |
| Nigeria | 0.00 | 0.00 | 0.31 | 0.37 | 0.37 |

Mean contribution to the index rate, in index points × 100 per year:

| Decade | 1950s | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s | 2020s |
|---|---|---|---|---|---|---|---|---|
| Electricity | 0.44 | 0.47 | 0.40 | 0.16 | 0.14 | 0.15 | 0.14 | 0.04 |
| Telephony | 0.05 | 0.04 | 0.15 | 0.16 | 0.54 | 1.59 | 0.49 | 0.10 |
| Internet | 0 | 0 | 0 | 0 | 0.19 | 0.82 | 0.97 | 0.90 |

Alternative anchors, compared on the E016 sample (368k respondents, 94 countries):

| Electricity scaling | Raw r with GDP exp (λ=0 / λ=1) | Within-FE r (λ=0 / λ=1) | Corr with headline version |
|---|---|---|---|
| **Floor 30, cap 2,000 kWh (headline)** | 0.40 / 0.40 | 0.34 / 0.24 | 1 |
| Floor 30, cap 5,000 kWh (median where access ≥99%) | 0.41 / 0.41 | 0.37 / 0.25 | 0.99 |
| ln kWh ÷ ln(dataset max) | 0.35 / 0.37 | 0.36 / 0.23 | 0.97 |

The choice of anchors barely matters: the lifetime measures correlate 0.97–0.99. The ln ÷ ln(max) version has two quirks, so it is a robustness check rather than the headline:
- Its implicit floor is 1 kWh, which depends on the units chosen.
- Its maximum is Iceland in 2015 (55,085 kWh, mostly aluminium smelting). That puts Nigeria in 2022 at 0.45 and the US in 1950 at 0.72.

## 4. Constructing the treatments

- **TFP, factor accumulation, PWT GDP per worker:** lifetime experience built exactly as in `03_experience.py` (λ ∈ {0, 1}, 90% coverage rule). Because the weights are linear, experience(GDP pw) = experience(TFP) + experience(factor) holds exactly on the common sample.
All non-TFP proxies are measured as **rates of change**, not levels (decided 2026-12-15).

- **Rate units:**
  - **Internet and mobile:** change in percentage points of the population per year.
  - **CHAT:** change in log per-capita use per year.
  - **Life expectancy:** years of life expectancy gained per year.
- **Why percentage points, not log growth, for internet and mobile:** both start at zero, so log growth is undefined at launch and explodes just after it. The logit is undefined at 0 too.
- **What a percentage-point rate measures:** on an S-shaped adoption curve, the pp rate peaks mid-diffusion. So it measures how fast the technology was visibly spreading through the population.
- **Ages 15–25 window rates for internet and mobile: dropped** (2026-12-15). Mobile enters through core3's telephony component instead.
- **All proxies: lifetime average annual change**, using the same λ weights and 90% coverage rule as GDP. This is the direct analogue of the published measure.
  - Caveat for internet: penetration is ≈0 before 1990, so for anyone born before ~1985 this is ≈ current penetration ÷ (age − 1).
  - Within a country-year it then varies only through 1/age interacted with the country's current level. That is close to a "digital native" design.
  - **Lifetime measures are primary for every proxy** (decided 2026-12-15). The question is the analogue of "growth is the norm": did a person live through a lot of technological change? 
  - For internet, the 1/age problem is avoided by not using internet alone as the headline. It enters through core3, where older technologies supply the pre-1990 variation.
- **Headline adoption index: core3, 0–1 version** (§3.5): the mean of the annual changes in three 0–1 levels. Robustness checks:
  - each component alone
  - alternative electricity anchors: cap at 5,000 kWh; ln ÷ ln(max)
  - SD-scaled rates (§3.4)
  - dropping the cap at 100 on telephony
  - the CHAT-6 saturation-imputed index
- **CHAT-6 index construction (robustness only):**
  - Per-capita intensity is each technology's usage ÷ CHAT population. Take Δ ln of it, clip at ±0.5 to tame launch-phase jumps (e.g. TV from near zero), and divide each technology's series by its pooled SD.
  - The index is the mean across whichever technologies are observed that year. After ~2001 that is electricity alone, spliced onto WDI electricity use per capita.
  - Robustness: (i) electricity only; (ii) a core index of electricity, telephones and cars; (iii) splice fixed telephone lines onto WDI `IT.MLT.MAIN.P2` after 2003.
  - Countries are matched by name to ISO3 codes; there are 16 manual fixes, e.g. Burma → MMR. Defunct states (North/South Vietnam, South Yemen, Indochina) are dropped.
- **Survey window:** no cutoff. With country × survey-year FE, early surveys with no cohort variation in a proxy add nothing to its estimate. Robustness: surveys from 2005 on.
- Missing pre-1990 internet values are set to 0. Mobile zeros come from the source. Interior gaps are linearly interpolated, with no extrapolation.

## 5. Specifications

All estimates use Spec B (country × survey-year FE) with the baseline controls from `05_tech_regress.py`: unweighted, SEs clustered by country, singletons dropped, standardised coefficients. λ ∈ {0, 1} for lifetime measures.

**Outcomes:** E016 (main), E234, WRP AI help/harm, and life satisfaction A170 as the specificity check.

For each proxy P, every outcome gets a fixed set of columns on **one common sample**:

| Col | Regressors | Answers |
|---|---|---|
| 1 | GDP growth exp (Maddison) | Published result, re-run on the proxy's sample |
| 2 | P | (a) substitution: total association with tech-change exposure |
| 3 | P + GDP growth exp | P's association net of overall growth |
| 4 *(TFP only)* | TFP exp + factor exp (PWT) | (b) composition, cleanly |

**On including GDP growth as a control.** It's worth including, but read it as answering question (b), not as a "better" version of (a):

- **For TFP,** controlling for GDP growth means the TFP coefficient measures the effect of shifting growth from factor accumulation to technology, holding the total fixed. With PWT GDP per worker as the control, it is exactly β_TFP − β_factor from col 4. TFP is also a large *part* of GDP growth, so col 3 alone would understate TFP's total association, which is col 2. Report both.
- **For diffusion,** the control is more natural. Internet and mobile spread partly *because* incomes rose, so col 3 isolates diffusion that ran ahead of income, such as mobile leapfrogging. Given the near-zero correlations in §3.2, cols 2 and 3 should be close.

### Falsification and checks

- **TFP pre-birth placebo:** average TFP growth over the 10 years before birth, mirroring the published post. Note that the GDP version *failed*, coming out positive for E016.
- **CHAT and life-expectancy pre-birth placebo:** the average rate over the 10 years before birth. These series reach back far enough for it.
- **TFP coverage:** relax the 90% rule to "full coverage from 1954" to recover older cohorts, and drop oil exporters, where measured TFP is dominated by oil prices.
- **Specificity:** run the same columns on life satisfaction. A technology-specific effect should show up for E016 and E234 and not for A170.

### Headline estimates (fixed in advance)

1. TFP experience, E016, col 2 and col 4, at λ = 0 and 1.
2. core3 technology-adoption lifetime experience, E016 and E234, at λ = 0 and 1.
3. Life-expectancy gains, lifetime experience, E234, at λ = 0 and 1.


Everything else is secondary. There are 5 proxies × several measures × 4 outcomes × 2 λ, so about 1 in 20 secondary estimates will be "significant" at 5% by chance. The write-up says so.

### What would count as support

- β > 0 for the proxy in col 2 for E016 (or E234),
- a null pre-birth placebo (TFP),
- a larger coefficient than for life satisfaction.

Because the published GDP effect is ≈0, a positive TFP effect in col 2 implies a *negative* factor effect in col 4. Seeing those opposite signs is the composition story. Seeing both near zero is a stronger null than the published one.

**Precision:** the within-FE SD is about 20% of the raw SD, similar to GDP experience. TFP has about 60% of the E016 sample, so the expected SE is ≈0.013–0.015 SD, versus 0.010 in the published post.

## 6. Implementation

| Step | Script | Work |
|---|---|---|
| 1 | `00_download.py` | Add:<br>• PWT 11.0 `pwt110.dta` (DataverseNL file 554030)<br>• WDI `IT.NET.USER.ZS`, `IT.CEL.SETS.P2`, `EG.USE.ELEC.KH.PC` and `IT.MLT.MAIN.P2` (World Bank API, JSON)<br>• CHAT `chat.csv` (DataHub mirror)<br>• UN WPP 2024 demographic indicators (`WPP2024_Demographic_Indicators_Medium.csv.gz`) |
| 2 | `02b_tech_proxies.py` | Country-year series:<br>• TFP, factor and GDP-per-worker growth<br>• Δpp internet and mobile<br>• CHAT index and electricity<br>• life-expectancy gains |
| 3 | `03_experience.py` | Generalise `compute()` to take any series. Add the core3 and life-expectancy series |
| 4 | `07_proxy_correlations.py` | §3 tables (formalising the scratch script) plus a lead-off chart |
| 5 | `08_tech_change_regress.py` | §5 → `output/tech_change_results.csv` |
| 6 | `09_tech_change_figures.py` | Charts |

## 7. Charts for the post (house style)

1. **Lead-off:** country-level scatter of 1955–2022 average TFP growth against GDP-per-worker growth, with the decomposition shown by colouring the points by factor share. Alternatively, a small correlation table rendered as a chart.
2. **Timing illustration:** the core3 index over 1950–2023, stacked by component, for 4 countries with contrasting technology histories, chosen before looking at the attitude data, e.g. South Korea, US, India, Nigeria.
3. **Coefficient plot:** for E016 and E234, columns 1–4 for each proxy, with life satisfaction alongside.

## 8. Decisions

1. CHAT is included in this round. A DataHub mirror was found and downloaded.
2. Life-expectancy gains are included, as the "science" proxy.
3. All proxies other than TFP are rates of change, not levels. Survey cut-off: none, with surveys from 2005 on as a robustness check (§4).
4. Lifetime measures only; the ages 15–25 windows are dropped. The headline adoption index is core3: electricity + telephony + internet, fixed composition through 2023.

## 9. Change log
- 2026-12-15: draft written. PWT 11.0 and WDI downloads verified. §3.1–3.2 correlations computed, with no outcome data used.
- 2026-12-15: Matt's decisions:
  - CHAT and life expectancy are in.
  - Technology measures are rates of change, not levels.
  - Formative-years penetration *level* replaced by the formative-years *rate* (Δpp/yr, ages 15–25).
  - Added CHAT (DataHub mirror) and UN WPP 2024. §3.3 correlations computed, with no outcome data used.
  - Headline list extended to include CHAT and life expectancy.
- 2026-12-15: Matt asked whether to carry the CHAT index forward with internet data, using technologies already diffused by 2003.
  - Checked: few countries were saturated, so a fixed-composition index (core3) is used instead.
  - Internet at ages 15–25 is demoted from the headline list; lifetime measures are primary. §3.4 correlations computed, with no outcome data used.
- 2026-12-15: Internet and mobile ages 15–25 measures dropped entirely, including the 40–50 dose check (Matt).
- 2026-12-15: Matt chose 0–1 rescaling with an equal-weight average for core3, replacing SD scaling. Electricity anchors are 30 and 2,000 kWh per capita, set from the access relationship; Matt's ln ÷ ln(max) version is kept as a robustness check. §3.5 computed, with no outcome data used.
- 2026-12-15: Implementation begins:
  - Scripts:
    - 00_download.py: additions
    - 02b_tech_proxies.py
    - 03b_tech_experience.py, a new script that reuses `compute()` from 03_experience.py and leaves the published pipeline untouched
    - 07_proxy_correlations.py
    - 08_tech_change_regress.py
    - 09_tech_change_figures.py
  - Implementation details fixed before any results were seen:
    - Oil-exporter list for the TFP robustness check: the OPEC members plus BHR, OMN, QAT, BRN, TTO, AZE and KAZ.
    - Life satisfaction is estimated on the E016 sample.
    - The relaxed TFP coverage rule counts years from 1955, when PWT growth starts.
    - Secondary proxies use E016 only, cols 2–3.
    - Placebos are run for E016 and E234, with GDP pre-birth growth on the same sample for comparison.
- 2026-12-15: First-pass results (`output/tech_change_results.csv`, figs 4–6). Against the §5 criteria, **no proxy shows a technology-specific positive effect**.
  - **TFP (E016):**
    - Col 2: −0.017 (0.011) at λ=0; −0.025 (0.012, p=0.048) at λ=1.
    - Col 4 at λ=1: TFP −0.021 (0.013), factor +0.038 (0.015, p=0.01). That is the *opposite* sign pattern from the composition hypothesis.
    - Without oil exporters, TFP ≈ 0 and factor is still +0.038.
    - TFP pre-birth placebo is null (+0.004, SE 0.005).
  - **core3:**
    - E016: +0.031 (0.019, p=0.11) at λ=0; +0.022 (0.016) at λ=1.
    - E234: +0.027 (0.020) / +0.026 (0.017). Controlling for GDP gives +0.034 (p=0.09) / +0.032 (p=0.07).
    - Life satisfaction is similar (+0.025 / +0.011), so it is not technology-specific.
    - Pre-birth placebo is null (+0.006, SE 0.004). The GDP placebo on the same sample again fails (+0.012, SE 0.005).
    - Components (E016, λ=0): electricity +0.026 (0.010), telephony +0.023 (0.013), internet −0.022 (0.018). The uncapped-telephony variant is ≈0.
  - **Life-expectancy gains:** a tight null everywhere. E234: −0.003 (0.006) / +0.004 (0.011).
  - **Secondary estimates:** 2 of 48 have p<0.05, about what chance predicts.
- **2026-12-16, added after the main results (exploratory, not pre-specified):** the user asked whether GDP growth matters more for technology attitudes when it comes with technology change. `10_tech_gdp_interaction.py` adds zP × zG to Spec B, with z-scores on the estimation sample. The primary version uses core3 × Maddison GDP pc; the secondary uses TFP × PWT GDP per worker.
  - The raw product is driven by collapse economies (QAT, AZE, SAU, VEN, ARM, TJK), where both z-scores are strongly negative. Two checks were therefore added: z-scores capped at ±2.5, and a median split.
  - **core3 × GDP:** null for E016 and E234 in all three forms and at both λ.
    - E016 at λ=0: +0.002 (0.004), capped +0.001 (0.005), split +0.003 (0.010).
    - The GDP slope is −0.007 at core3 −1 SD and −0.003 at +1 SD.
  - **TFP × GDP per worker:**
    - E016 at λ=0 is +0.004 (0.002, p=0.011), which falls to p=0.23 with capping.
    - AI is negative in the capped (λ=0) and split (λ=0) versions.
  - **Life satisfaction:** core3 × GDP is negative at λ=1 in all forms (p ≈ 0.01–0.04).
  - **Overall:** 8 of 52 have p<0.05 (expected by chance: about 3). Four of the eight are on life satisfaction. On the technology outcomes the rest point in both directions: one positive (TFP, E016), three negative (AI).
