"""Estimate the paper's Table I / II / VI / VIII specifications on the IVS subsample.

Builds:
  A  "reference":   authors' ivs_clean.dta  + authors' growth series (mpd2023_clean)
  B  "independent": our IVS build           + our growth series
  AB "cross":       our IVS build           + authors' growth series (isolates the growth-series fix)

Core spec (Table I col 1, from table_1.do):
  reghdfe trust_govt wgrowth yob_ln_gdppc if sample, absorb(ccode survey#year subregion#yob age
          sex marital religion edu) cluster(ccode)
  then all three variables standardised on e(sample) and re-estimated. Unweighted.
  sample: born_country != 0 (missing kept) & total_obs >= 0.9*(age-1)
Singletons are dropped, as reghdfe does by default.
Output: output/regression_results.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
DER = ROOT / "data" / "derived"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

BASIC = ["sex", "marital", "religion", "edu"]
FE = {
    "col1": ["ccode", "svy_year", "subreg_yob", "age"] + BASIC,
    "col2": ["ccode_year", "svy_year", "subreg_yob", "age"] + BASIC,
    "col3": ["ccode_year", "ccode_age", "svy_year", "subreg_yob"] + BASIC,
}
LAMBDAS = [-2, -1, -0.5, 0, 0.5, 1, 2]


def load_theirs() -> pd.DataFrame:
    t = pd.read_stata(RAW / "bdd_replication" / "ivs_clean.dta", convert_categoricals=False)
    t = t.rename(columns={"trust_religious_organizations": "trust_religious"})
    t = t[~t.age.between(0, 14)]
    t["age"] = np.floor(t.age)
    t.loc[t.yob == 2023, ["yob", "age"]] = np.nan
    t = t[~(t.survey_year > 2023)]
    t = t[~(t.age > 99)]
    return t


def load_ours() -> pd.DataFrame:
    return pd.read_parquet(DER / "ivs_ours.parquet")


def prepare(d: pd.DataFrame, growth_source: str) -> pd.DataFrame:
    d = d.copy()
    for v in BASIC:
        d[v] = d[v].fillna(-99)
    d = d.dropna(subset=["yob", "age"]).astype({"yob": int, "survey_year": int, "age": int})

    reg = pd.read_stata(RAW / "bdd_replication" / "ccode_with_regions.dta")
    reg.loc[len(reg)] = ["XKX", "Europe", "Eastern Europe"]
    d = d.merge(reg[["ccode", "subregion"]].drop_duplicates("ccode"), on="ccode", how="left")

    e = pd.read_parquet(DER / "experience.parquet")
    e = e[e.growth_source == growth_source].drop(columns=["growth_source", "age"])
    d = d.merge(e, on=["ccode", "survey_year", "yob"], how="left")

    d["sample"] = (d.born_country != 0) & d.total_obs.notna() & (d.total_obs >= 0.9 * (d.age - 1))
    d["svy_year"] = d.survey + "_" + d.survey_year.astype(str)
    d["subreg_yob"] = d.subregion + "_" + d.yob.astype(str)
    d["ccode_year"] = d.ccode + "_" + d.survey_year.astype(str)
    d["ccode_age"] = d.ccode + "_" + d.age.astype(str)
    return d[d["sample"]]


def run(d: pd.DataFrame, y: str, x: str, fe: list[str]) -> dict:
    cols = [y, x, "yob_ln_gdppc", *fe]
    s = d.dropna(subset=cols).reset_index(drop=True)
    s = s.assign(Y=s[y], X=s[x])  # formula-safe names (x may be e.g. gexp_-0.5)
    fml = f"Y ~ X + yob_ln_gdppc | {' + '.join(fe)}"
    # First pass defines the estimation sample (after singleton removal), as in table_1.do
    m0 = pf.feols(fml, data=s, vcov={"CRV1": "ccode"}, fixef_rm="singleton")
    s = s.loc[m0._data.index].copy()
    raw_b = m0.coef()["X"]
    for v in ("Y", "X", "yob_ln_gdppc"):
        s[f"z_{v}"] = (s[v] - s[v].mean()) / s[v].std()
    m = pf.feols(f"z_Y ~ z_X + z_yob_ln_gdppc | {' + '.join(fe)}",
                 data=s, vcov={"CRV1": "ccode"}, fixef_rm="singleton")
    return {
        "beta_std": m.coef()["z_X"],
        "se_std": m.se()["z_X"],
        "p": m.pvalue()["z_X"],
        "beta_raw": raw_b,  # change in P(outcome=1) per unit of growth experience (log points)
        "sd_x": s["X"].std(),
        "mean_y": s["Y"].mean(),
        "N": int(m._N),
        "countries": s.ccode.nunique(),
        "r2": m._r2,
        "rss": float(np.sum(m.resid() ** 2)),
    }


def main() -> None:
    builds = {
        "A_reference": prepare(load_theirs(), "bdd"),
        "B_independent": prepare(load_ours(), "ours"),
        "AB_cross": prepare(load_ours(), "bdd"),
    }
    rows = []

    def add(build, table, label, y, x, fe_key):
        r = run(builds[build], y, x, FE[fe_key])
        rows.append({"build": build, "table": table, "spec": label, "outcome": y,
                     "regressor": x, "fe": fe_key, **r})
        print(f"{build:14s} {table:9s} {label:28s} beta={r['beta_std']:+.3f} "
              f"({r['se_std']:.3f}) N={r['N']:,} countries={r['countries']}")

    for b in builds:
        for col in ("col1", "col2", "col3"):
            add(b, "Table I", f"trust_govt {col}", "trust_govt", "gexp_1", col)
        add(b, "Table II", "trust_others", "trust_others", "gexp_1", "col1")
        add(b, "Table II", "trust_religious", "trust_religious", "gexp_1", "col1")
        for k in (5, 10, 15):
            add(b, "Table VIII", f"pre-birth {k}y placebo", "trust_govt", f"preyob_{k}", "col1")
    for b in ("A_reference", "B_independent"):
        for lam in LAMBDAS:
            add(b, "Table VI", f"lambda={lam:g}", "trust_govt", f"gexp_{lam:g}", "col1")

    pd.DataFrame(rows).to_csv(OUT / "regression_results.csv", index=False)
    print(f"Saved {OUT / 'regression_results.csv'}")


if __name__ == "__main__":
    main()
