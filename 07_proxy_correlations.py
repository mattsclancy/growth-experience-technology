"""How correlated are the technology-change proxies with GDP per capita growth? (PLAN_tech_change.md §3)
No attitude outcomes are used.

1. Country-year: annual rates vs Maddison GDP pc growth, pooled, within-country, and decade averages.
2. Respondent level (E016 sample): lifetime experience of each proxy vs GDP growth experience,
   raw and after residualising both on the Spec B fixed effects and ln GDP pc at birth.
Output: output/proxy_correlations_country_year.csv, output/proxy_correlations_lifetime.csv
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf

ROOT = Path(__file__).resolve().parent
DER = ROOT / "data" / "derived"
OUT = ROOT / "output"
spec = importlib.util.spec_from_file_location("tc", ROOT / "08_tech_change_regress.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)

PROXIES = ["g_tfp", "g_factor", "g_ypw", "core3", "d_elec", "d_tel", "d_net", "core3_logmax",
           "core3_sd", "chat6sat", "le_gain"]


def country_year() -> pd.DataFrame:
    g = pd.read_parquet(DER / "growth_mpd.parquet")[["ccode", "year", "growth_rate"]]
    t = pd.read_parquet(DER / "tech_proxies.parquet")
    a = g.merge(t, on=["ccode", "year"])
    a = a[(a.year >= 1951) & (a.growth_rate.abs() < 0.5)]
    rows = []
    for p in PROXIES:
        s = a.dropna(subset=[p, "growth_rate"])[["ccode", "year", "growth_rate", p]].copy()
        dm = s.groupby("ccode")[["growth_rate", p]].transform(lambda x: x - x.mean())
        s["decade"] = s.year // 10
        dec = s.groupby(["ccode", "decade"])[["growth_rate", p]].mean()
        rows.append({"proxy": p, "countries": s.ccode.nunique(), "years": f"{s.year.min()}-{s.year.max()}",
                     "n": len(s), "r_annual": s[["growth_rate", p]].corr().iloc[0, 1],
                     "r_within_country": dm.corr().iloc[0, 1], "r_decade_avg": dec.corr().iloc[0, 1]})
    return pd.DataFrame(rows)


def lifetime() -> pd.DataFrame:
    d = T.load("IVS").dropna(subset=["tech_good"])
    fe = T.R.fe_list("B", "IVS")
    resid = lambda s, v: pf.feols(f"{v} ~ yob_ln_gdppc | {' + '.join(fe)}", data=s,
                                  fixef_rm="none").resid()
    rows = []
    for p in PROXIES:
        for lam in (0, 1):
            x, g = f"{p}_l{lam}", f"gexp_l{lam}"
            s = d.dropna(subset=[x, g, "yob_ln_gdppc", *fe])
            rx, rg = resid(s, x), resid(s, g)
            rows.append({"proxy": p, "lambda": lam, "N": len(s), "countries": s.ccode.nunique(),
                         "N_2004plus": int((s.survey_year >= 2004).sum()),
                         "r_raw": s[[x, g]].corr().iloc[0, 1], "r_within_fe": np.corrcoef(rx, rg)[0, 1],
                         "within_sd_ratio": np.std(rx) / s[x].std()})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    cy = country_year()
    print(cy.round(2).to_string(index=False))
    cy.to_csv(OUT / "proxy_correlations_country_year.csv", index=False)
    lt = lifetime()
    print(lt.round(2).to_string(index=False))
    lt.to_csv(OUT / "proxy_correlations_lifetime.csv", index=False)
