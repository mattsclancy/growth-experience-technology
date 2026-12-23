"""Technology-change experience and attitudes to technology (PLAN_tech_change.md §5).

For each proxy P and outcome, on one common sample (P, GDP experience, outcome all non-missing):
    col1  GDP growth experience (Maddison)         - the published regressor, re-run on P's sample
    col2  P                                         - substitution
    col3  P + GDP growth experience                 - P net of overall growth
    col4  TFP + factor accumulation (TFP only)      - composition
    col3pwt  TFP + PWT GDP per worker (TFP only)    - TFP coef = col4 beta_TFP - beta_factor
Spec B (country x survey-year FE) with the baseline controls of 05_tech_regress.py; unweighted,
SEs clustered by country, singletons dropped. Coefficients standardised: beta * sd(x) / sd(y) on the
estimation sample, for every regressor.
Output: output/tech_change_results.csv
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf

ROOT = Path(__file__).resolve().parent
DER = ROOT / "data" / "derived"
OUT = ROOT / "output"
spec = importlib.util.spec_from_file_location("reg", ROOT / "05_tech_regress.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

LAMBDAS = [0, 1]
HEADLINE = ["g_tfp", "core3", "le_gain"]
SECONDARY = ["d_elec", "d_tel", "d_net", "core3_cap5000", "core3_logmax", "core3_nocap",
             "core3_sd", "chat6sat"]
# OPEC members (2024) plus other economies where oil and gas dominate output
OIL = {"DZA", "AGO", "COG", "GNQ", "GAB", "IRN", "IRQ", "KWT", "LBY", "NGA", "SAU", "ARE", "VEN",
       "QAT", "OMN", "BHR", "BRN", "TTO", "AZE", "KAZ"}
ROWS = []


def load(kind: str) -> pd.DataFrame:
    f = {"IVS": "ivs_ours.parquet", "WRP": "wrp.parquet"}[kind]
    d = R.prepare(pd.read_parquet(DER / f), kind)
    te = pd.read_parquet(DER / "tech_experience.parquet")
    d = d.merge(te, on=["ccode", "survey_year", "yob"], how="left")
    # proxy-specific coverage rule (same 90% rule as GDP)
    for p in [c[:-4] for c in te.columns if c.endswith("_obs")]:
        bad = ~(d[f"{p}_obs"] >= 0.9 * (d.age - 1))
        d.loc[bad, [f"{p}_l0", f"{p}_l1"]] = np.nan
    # relaxed TFP rule: 90% of the years from 1955 on (rebuilt from the unfiltered experience)
    raw = d[["ccode", "survey_year", "yob"]].merge(te, on=["ccode", "survey_year", "yob"], how="left")
    ok = ((raw.g_tfp_obs >= 0.9 * raw.tfp_possible) & (raw.tfp_possible > 0)).values
    for p in ["g_tfp", "g_factor", "g_ypw"]:
        for lam in LAMBDAS:
            d[f"{p}_relax_l{lam}"] = np.where(ok, raw[f"{p}_l{lam}"].values, np.nan)
    return d


def fit(d, y, xs, kind, block, label, col, proxy, lam, sample="full"):
    fe = R.fe_list("B", kind)
    s = d.dropna(subset=[y, *xs, "yob_ln_gdppc", *fe]).reset_index(drop=True)
    s = s.assign(Y=s[y], **{f"X{i}": s[x] for i, x in enumerate(xs)})
    rhs = " + ".join([f"X{i}" for i in range(len(xs))] + ["yob_ln_gdppc"])
    m = pf.feols(f"Y ~ {rhs} | {' + '.join(fe)}", data=s, vcov={"CRV1": "ccode"},
                 fixef_rm="singleton")
    est = s.loc[m._data.index]
    sd_y = est.Y.std()
    for i, x in enumerate(xs):
        sc = est[f"X{i}"].std() / sd_y
        ROWS.append({
            "block": block, "label": label, "dataset": kind, "outcome": y, "proxy": proxy,
            "lambda": lam, "col": col, "regressor": x, "sample": sample,
            "beta_std": m.coef()[f"X{i}"] * sc, "se_std": m.se()[f"X{i}"] * sc,
            "p": m.pvalue()[f"X{i}"], "beta_raw": m.coef()[f"X{i}"], "sd_x": est[f"X{i}"].std(),
            "sd_y": sd_y, "N": int(m._N), "countries": est.ccode.nunique(),
            "country_years": est.ccode_year.nunique(),
        })
        print(f"{block:10s} {label:22s} {y:10s} {proxy:14s} l={lam} col{col:6s} {x:18s} "
              f"b={ROWS[-1]['beta_std']:+.3f} ({ROWS[-1]['se_std']:.3f}) N={int(m._N):,} "
              f"c={est.ccode.nunique()}", flush=True)


def columns(d, y, proxy, lam, kind, block, label, sample="full", cols=("1", "2", "3"), suffix=""):
    P, G = f"{proxy}{suffix}_l{lam}", f"gexp_l{lam}"
    need = [P, G] + ([f"g_factor{suffix}_l{lam}", f"g_ypw{suffix}_l{lam}"] if proxy == "g_tfp" else [])
    s = d.dropna(subset=need + [y])
    if "1" in cols: fit(s, y, [G], kind, block, label, "1", proxy, lam, sample)
    if "2" in cols: fit(s, y, [P], kind, block, label, "2", proxy, lam, sample)
    if "3" in cols: fit(s, y, [P, G], kind, block, label, "3", proxy, lam, sample)
    if proxy == "g_tfp" and "4" in cols:
        fit(s, y, [P, f"g_factor{suffix}_l{lam}"], kind, block, label, "4", proxy, lam, sample)
        fit(s, y, [P, f"g_ypw{suffix}_l{lam}"], kind, block, label, "3pwt", proxy, lam, sample)


def main() -> None:
    ivs, wrp = load("IVS"), load("WRP")
    ivs_ls = ivs.dropna(subset=["tech_good"])  # life satisfaction on the E016 sample

    # ---- Headline proxies: all outcomes, cols 1-4 ----
    for proxy in HEADLINE:
        for lam in LAMBDAS:
            cols = ("1", "2", "3", "4")
            columns(ivs, "tech_good", proxy, lam, "IVS", "main", "baseline", cols=cols)
            columns(ivs, "e234", proxy, lam, "IVS", "main", "baseline", cols=cols)
            columns(wrp, "ai_help", proxy, lam, "WRP", "main", "baseline", cols=cols)
            columns(ivs_ls, "life_sat", proxy, lam, "IVS", "specificity", "life sat (E016 sample)",
                    sample="E016 sample", cols=cols)

    # ---- Secondary proxies: E016, cols 2-3 ----
    for proxy in SECONDARY:
        for lam in LAMBDAS:
            columns(ivs, "tech_good", proxy, lam, "IVS", "secondary", "variant", cols=("2", "3"))

    # ---- Pre-birth placebos (10 years before birth) ----
    for proxy in HEADLINE:
        for y in ["tech_good", "e234"]:
            s = ivs.dropna(subset=[f"{proxy}_pre10", "preyob_10", y])
            fit(s, y, [f"{proxy}_pre10"], "IVS", "placebo", "pre-birth 10y", "2", proxy, None)
            fit(s, y, ["preyob_10"], "IVS", "placebo", "pre-birth 10y (GDP, same sample)", "1",
                proxy, None)

    # ---- Robustness ----
    for lam in LAMBDAS:
        columns(ivs, "tech_good", "g_tfp", lam, "IVS", "robustness", "TFP coverage from 1955",
                cols=("1", "2", "4"), suffix="_relax")
        columns(ivs[~ivs.ccode.isin(OIL)], "tech_good", "g_tfp", lam, "IVS", "robustness",
                "drop oil exporters", cols=("1", "2", "4"))
        for proxy in HEADLINE:
            columns(ivs[ivs.survey_year >= 2005], "tech_good", proxy, lam, "IVS", "robustness",
                    "surveys 2005+", cols=("1", "2", "3"))

    pd.DataFrame(ROWS).to_csv(OUT / "tech_change_results.csv", index=False)
    print("Saved output/tech_change_results.csv")


if __name__ == "__main__":
    main()
