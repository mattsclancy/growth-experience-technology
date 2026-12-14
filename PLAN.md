# Replication plan: Besley, Dann & Dray (2026), "Growth Experiences and Trust in Government", QJE 141(2)

Goal: reproduce the paper's core result (Table I, col. 1) using only the Integrated Values Survey (WVS + EVS). Once that works, swap the outcome for views on technology.

## 1. What we're replicating

**Core spec (eq. 3, Table I col. 1):**

```
trust_govt_i = β·growth_exp_bct + θ·ln_gdppc_at_birth_bc
             + FE[country] + FE[survey × survey_year] + FE[subregion × birth_year]
             + FE[age] + FE[sex] + FE[marital] + FE[religion] + FE[education] + ε
```

- `trust_govt` = 1 if confidence in government (E069_11) is "a great deal" or "quite a lot", 0 if "not very much" or "none at all". DK/refused → missing.
- `growth_exp` = Malmendier–Nagel weighted average of annual log-GDP-per-capita growth, λ = 1 (eq. 1).
- All three continuous variables are standardised on the estimation sample, so β is in SD-per-SD units.
- OLS, **unweighted** (no S017), SEs clustered by country.
- Paper's harmonised estimate: **β = 0.042 (0.015)**, N = 3.34m. Gallup-only: 0.072.

**The paper does not report an IVS-only estimate**, so there is no published number to hit for our subsample. Section 3 below gets around this by running the authors' own cleaned IVS data through the same pipeline as a reference.

**Secondary targets, all estimable within the IVS. These matter for the tech extension because they are the falsification tests:**
- Interpersonal trust (A165) → paper finds a null (−0.009, Table II col. 1)
- Confidence in churches (E069_01) → null (0.004, Table II col. 2)
- Pre-birth growth placebo (5/10/15-year windows) → null (Table VIII)
- λ grid search: RSS should fall as λ rises (Table VI)

## 2. Data

### Already in the folder
| File | What it is | Notes |
|---|---|---|
| `WVS_Time_Series_1981-2022_stata_v5_0.dta` | WVS trend file, 443k rows, 108 countries | E069_11 in waves 2–7 (1990–2022) |
| `ZA7503_v3-0-0.dta.zip` | EVS trend file 1981–2021, 224k rows, 49 countries | E069_11 **only in EVS 2008 and 2017** (none in 1981/1990/1999) |
| `qjaf056 (1).pdf` | Paper | |

Coverage checked (share non-missing, by wave):

| Var | WVS w1 | w2 | w3 | w4 | w5 | w6 | w7 | EVS 81 | 90 | 99 | 08 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E069_11 conf. govt | – | .41 | .88 | .86 | .91 | .96 | .97 | – | – | – | .95 | .97 |
| A165 trust others | .94 | .93 | .96 | .96 | .93 | .97 | .99 | .93 | .94 | .96 | .96 | .98 |
| E069_01 conf. churches | .99 | .93 | .93 | .92 | .91 | .97 | .98 | .98 | .99 | .96 | .96 | .97 |

### To download
1. **The authors' replication package** (Harvard Dataverse, doi:10.7910/DVN/EYWTOW, public, no login). Only these files are needed:
   - `data/clean/ivs_clean.tab` (104 MB): their cleaned IVS microdata, our reference
   - `data/raw/mpd2023_clean.tab`: their Maddison growth series, including the gap imputation
   - `data/raw/ccode_with_regions.tab`: UN M49 subregion per country, used in the subregion × cohort FE
   - `data/raw/countrycodes.tab`: ISO crosswalk
   - `data/clean/country_year_cohort_panel.tab`: check whether it carries growth-experience values; if it does, it's a direct numerical check on our eq. (1)
   - `code/data_creation/*.do` and `code/tables/main/table_1.do` (already skimmed; key details are recorded below)
2. **Maddison Project Database 2023** (rug.nl, xlsx). Used for our independent growth build, then checked against `mpd2023_clean`.

Downloads go in `data/raw/<source>/`, one folder per source, read with `python3 -I`.

## 3. Strategy: two builds that should agree

| | Survey data | Growth data | Purpose |
|---|---|---|---|
| **A: reference** | authors' `ivs_clean.tab` | authors' `mpd2023_clean.tab` | Isolates our *estimation* code. Answers: "what would their Stata code give on the IVS subsample?" |
| **B: independent** | our build from the raw WVS + EVS `.dta` | our build from the raw Maddison xlsx | Tests whether we can construct the data correctly ourselves. This is the skill the tech extension needs |

Success = A and B give β within ~0.005 of each other, with similar N, and the placebo pattern holds (govt positive; others and churches null). If A ≠ B, diff the intermediate files step by step (country-wave counts → trust means → growth series → growth_exp per cell).

## 4. Implementation details pulled from the authors' code

These are easy to get wrong from the paper text alone:

- **Weights:** the growth in year `yob + j` gets weight `j`, for j = 1 … age−1. That means the birth year and the survey year are both excluded, and the most recent year (t−1) gets the largest weight. Age is computed as `survey_year − X002`, not taken from X003.
- **Coverage filter:** keep a respondent if non-missing growth years ≥ 0.9 × (age − 1). This bites for post-Soviet and post-Yugoslav states, where Maddison's successor-state series start late, so it will mostly drop older respondents there.
- **Birthplace:** drop only if *known* foreign-born (`born_country == 0`, from G017 / X002_02). Missing birthplace is kept. EVS pre-2008 has no birthplace variable, but those waves have no trust question anyway.
- **Covariates are FEs with a "missing" category (−99)**, so missing education/religion/etc. never drops an observation. Recodes:
  - sex: X001
  - marital: X007 ∈ {1,2} → married, {3..6} → not married
  - religion: F025 into 7 groups
  - education: X025 into primary / secondary / tertiary / none
- **Country fixes:** GB-NIR and GB-GBN → GB; RS-KM → Kosovo; Northern Cyprus dropped. Kosovo is assigned to Eastern Europe by hand.
- **Sample trims:** drop age < 15, age > 99, survey_year > 2023, and birth year 2023.
- **Growth:** annualised log difference of Maddison GDP per capita. Gaps between observed years are filled by compound annual growth (fn. 11).
- **ln GDP per capita in birth year** enters as a control.
- **Weights in the regression:** none. Survey weights are used only in the descriptive country averages (Figs. II–IV). CLAUDE.md's `wtssps` rule is GSS-specific and doesn't apply here.

## 5. Scripts (in the project folder)

```
00_download.py      Dataverse files + Maddison 2023 → data/raw/
01_build_ivs.py     WVS TS + EVS trend → harmonised respondent file (B), mirroring cleaning_ivs.do
02_growth.py        Maddison → country-year growth with CAGR gap-fill; check vs mpd2023_clean
03_experience.py    growth_exp(λ), pre-birth placebos, coverage share, ln_gdppc_at_birth
                    per (country, survey_year, yob); unit test: λ=1 result ≡ eq. (2) closed form
04_regress.py       Table I col 1-3 analogues + Table II cols 1-2 + pre-birth placebo + λ grid,
                    for builds A and B
05_figures.py       charts for the post
```

**Tooling:** no Stata or R is installed, and the system Python is 3.9 without pyfixest. Set up a project venv (`uv venv -p 3.12`) with `pyfixest pandas pyreadstat matplotlib openpyxl`. `pyfixest.feols` handles the multi-way FE and country clustering. Read the 632 MB WVS file with a column list, not the whole file.

**Check order (stop and diagnose at the first mismatch):**
1. Our growth series = `mpd2023_clean.growth_rate` for overlapping country-years
2. Our IVS build vs `ivs_clean.tab`: N and trust_govt mean by country × survey_year
3. Eq. (1) at λ=1 equals the eq. (2) closed form
4. Build A regression runs, β > 0
5. Build B β ≈ build A β
6. Placebos are null in both builds

## 6. Expected results and risks

- IVS sample after filters: roughly 350–420k respondents, ~110 countries, 1990–2022.
- **The IVS-only β could legitimately differ from 0.042.** The IVS is about 10% of the harmonised sample, and it is Europe-heavy relative to Gallup. A positive but smaller or noisier estimate would still count as a successful replication *of the method*. What matters is that A ≈ B.
- **Wave-specific wording:** WVS w2 has trust in government for only 41% of rows (it was asked in a subset of countries). Fine; the survey×year FE absorbs level differences.
- WVS TS v5 may differ slightly from the 1981–2022 IVS release the authors used. Expect small N differences.

## 7. Blog post outline (short)

1. Lead: the IVS-only estimate next to the paper's harmonised 0.042, plus the placebo nulls.
2. How "growth experience" is built: eq. (2) in words, with a worked example. A Spanish respondent surveyed in 2017 at age 25 vs. one at age 65: same recent growth, very different lifetime means. Show why the young person's measure moves more.
3. Chart 1: Figure V–style cohort plot (decadal cohort mean growth_exp vs trust in govt) for a few IVS countries, e.g. Spain, Japan, Greece, China.
4. Chart 2: coefficient plot. Trust in government / trust in others / confidence in churches / pre-birth placebo, IVS estimate alongside paper's.
5. Optional chart 3: λ grid (RSS and β vs λ).
6. Reproducing this analysis.

## 8. Status and next phase

Replication complete (2026-12-13). Scripts: `00_download.py` through `04_regress.py`. Results: `output/regression_results.csv`.

The follow-up analysis of technology attitudes, including outcome choice, the follow-up datasets and the full pre-specified design, is in **`PLAN_tech_attitudes.md`**.
