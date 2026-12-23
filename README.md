# Growth experience and attitudes to technology

Code for the blog post [Does living through fast growth make people more optimistic about technology?](https://mattsclancy.github.io/2026/12/13/growth-experience-technology-optimism.html)

The analysis applies the lifetime-growth-experience method of Besley, Dann and Dray (2026), "Growth Experiences and Trust in Government," *Quarterly Journal of Economics* ([doi:10.1093/qje/qjaf056](https://doi.org/10.1093/qje/qjaf056)), to attitudes towards technology, science and AI. It compares respondents within the same country and survey year. The regressor is the average GDP per capita growth each respondent's country experienced between their birth and the survey.

**Finding:** lifetime growth experience does not predict agreeing that "more emphasis on the development of technology" would be good. The standardized coefficient is +0.003 (SE 0.010), from 458,439 respondents in 111 countries. Ratings of science and technology and expectations about AI are slightly lower among people who experienced faster growth. Non-technology attitudes such as life satisfaction show a similar small negative relationship. A falsification test using growth before birth fails for the technology and science outcomes. The estimates rule out large effects, but not small ones. The authors' preferred trust-in-government estimate (0.012) lies inside the technology confidence interval. Trust in government itself is not statistically significant on this data (0.013, SE 0.010).

## Files

| Script | Purpose |
|---|---|
| `00_download.py` | Downloads supporting data: the Besley–Dann–Dray replication files, Maddison Project Database 2023 and World Risk Poll 2019/2021 |
| `01_build_ivs.py` | Harmonizes the WVS time series and EVS trend file, following the authors' `cleaning_ivs.do` |
| `01b_build_wrp.py` | Builds the World Risk Poll AI, GM food and nuclear power items |
| `02_growth.py` | Annual GDP per capita growth from Maddison, with interior gaps log-linearly interpolated and Czechoslovakia spliced onto Czechia and Slovakia |
| `03_experience.py` | Lifetime growth experience by country, survey year and birth year |
| `04_regress.py` | Re-estimates the paper's trust-in-government results (Table I, II, VI, VIII) on WVS/EVS |
| `05_tech_regress.py` | Technology-attitude regressions → `output/tech_results.csv` |
| `06_tech_figures.py` | Charts for the post |
| `02b_tech_proxies.py` | Follow-up: country-year technology-change proxies:<br>• TFP and factor-accumulation growth (Penn World Table 11.0)<br>• the core3 adoption index of electricity, telephones and internet (CHAT + World Bank)<br>• life-expectancy gains (UN WPP 2024) |
| `03b_tech_experience.py` | Follow-up: lifetime experience of each proxy |
| `07_proxy_correlations.py` | Follow-up: how each proxy correlates with GDP growth → `output/proxy_correlations_*.csv` |
| `08_tech_change_regress.py` | Follow-up: regressions → `output/tech_change_results.csv` |
| `09_tech_change_figures.py` | Follow-up: charts |
| `10_tech_gdp_interaction.py` | Follow-up: GDP growth experience × technology-change experience interaction (`output/tech_gdp_interaction.csv`) |
| `PLAN.md`, `PLAN_tech_attitudes.md`, `PLAN_tech_change.md` | Pre-specified designs and change logs |

## Data not included

Survey microdata are not redistributed. Download them yourself and place them in the project root:

- **World Values Survey** time series 1981–2022, v5.0, Stata (`WVS_Time_Series_1981-2022_stata_v5_0.dta`), from https://www.worldvaluessurvey.org/WVSDocumentationWVL.jsp. Free registration is required.
- **EVS Trend File** 1981–2017, ZA7503 v3.0.0 (`ZA7503_v3-0-0.dta.zip`), from GESIS: https://search.gesis.org/research_data/ZA7503

`00_download.py` fetches everything else into `data/raw/`.

## Running

```
pip install pandas numpy pyfixest pyarrow matplotlib   # Python 3.10+
python 00_download.py
python 01_build_ivs.py
python 01b_build_wrp.py
python 02_growth.py
python 03_experience.py
python 05_tech_regress.py
python 06_tech_figures.py
python 02b_tech_proxies.py        # follow-up: technological change instead of GDP growth
python 03b_tech_experience.py
python 07_proxy_correlations.py
python 08_tech_change_regress.py
python 09_tech_change_figures.py
python 10_tech_gdp_interaction.py
```

## A note on the authors' growth series

The replication package's `mpd2023_clean` contains a gap-interpolation error. Gaps in GDP per capita are filled with spurious declines followed by a jump. For example, Georgia falls 14% a year over 1974–79 and then rises 97% in 1980. This affects post-Soviet states in 1974–80, North Korea in 1944–90 and several pre-1950 gaps. `02_growth.py` rebuilds the series from the raw Maddison data. Results using either series are reported in `output/tech_results.csv` and are very similar.

## Licences

World Risk Poll data: CC BY-SA 4.0, Lloyd's Register Foundation. Maddison Project Database: CC BY 4.0.

The follow-up also uses:
- Penn World Table 11.0 (Feenstra, Inklaar and Timmer), CC BY 4.0
- World Bank World Development Indicators, CC BY 4.0
- CHAT (Comin and Hobijn 2009, NBER w15319), via the DataHub mirror, ODC-PDDL
- UN World Population Prospects 2024, CC BY 3.0 IGO
