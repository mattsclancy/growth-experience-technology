"""Does GDP growth experience matter more when it comes with technology adoption?

Spec B (as in 08_tech_change_regress.py) with
    y ~ zP + zG + zP*zG + ln GDP pc at birth | FE
where zP and zG are the proxy's and GDP growth experience's z-scores on the estimation sample.
Coefficients are in SDs of the outcome: the interaction is the change in the effect of a 1-SD
higher GDP-growth experience when proxy experience is 1 SD higher. Also reports the GDP slope at
proxy = -1, 0, +1 SD (with clustered SEs from the coefficient covariance).
Two forms guard against the product being driven by economies where both experiences are strongly
negative (post-Soviet and oil economies): z-scores capped at +/-2.5 ("z2.5"), and a median split
("split": zP = 1[proxy above median], so the interaction is the GDP-slope gap, high minus low).
Primary: core3 x Maddison GDP pc. Secondary: TFP x PWT GDP per worker.
Output: output/tech_gdp_interaction.csv
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
spec = importlib.util.spec_from_file_location("tc", ROOT / "08_tech_change_regress.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
R = T.R
ROWS = []


def fit(d, y, P, G, kind, label, proxy, lam, form="z"):
    fe = R.fe_list("B", kind)
    s = d.dropna(subset=[y, P, G, "yob_ln_gdppc", *fe]).reset_index(drop=True)
    # first pass drops singletons so the z-scores use the true estimation sample
    m0 = pf.feols(f"{y} ~ {P} + {G} + yob_ln_gdppc | {' + '.join(fe)}", data=s,
                  vcov={"CRV1": "ccode"}, fixef_rm="singleton")
    s = s.loc[m0._data.index].reset_index(drop=True)
    sd_y = s[y].std()
    s = s.assign(Y=s[y] / sd_y, zP=(s[P] - s[P].mean()) / s[P].std(),
                 zG=(s[G] - s[G].mean()) / s[G].std())
    if form == "z2.5":  # cap z-scores so collapse economies (both strongly negative) can't dominate
        s["zP"], s["zG"] = s.zP.clip(-2.5, 2.5), s.zG.clip(-2.5, 2.5)
    if form == "split":  # zP becomes 1[proxy above sample median]; zPzG = GDP slope gap high - low
        s["zP"] = (s[P] > s[P].median()).astype(float)
    s["zPzG"] = s.zP * s.zG
    m = pf.feols(f"Y ~ zP + zG + zPzG + yob_ln_gdppc | {' + '.join(fe)}", data=s,
                 vcov={"CRV1": "ccode"}, fixef_rm="singleton")
    b, V = m.coef(), m._vcov
    names = list(b.index)
    iG, iI = names.index("zG"), names.index("zPzG")
    row = {"label": label, "form": form, "dataset": kind, "outcome": y, "proxy": proxy, "gdp": G[:-3],
           "lambda": lam, "N": int(m._N), "countries": s.ccode.nunique(),
           "corr_P_G": s[["zP", "zG"]].corr().iloc[0, 1]}
    for k in ["zP", "zG", "zPzG"]:
        row[f"b_{k}"], row[f"se_{k}"], row[f"p_{k}"] = b[k], m.se()[k], m.pvalue()[k]
    for at in ((0, 1) if form == "split" else (-1, 0, 1)):
        g = np.zeros(len(names)); g[iG] = 1; g[iI] = at
        row[f"gdp_slope_at_{at:+d}"] = float(g @ b.values)
        row[f"gdp_slope_se_at_{at:+d}"] = float(np.sqrt(g @ V @ g))
    ROWS.append(row)
    print(f"{form:5s} {label:16s} {y:9s} {proxy:6s} l={lam}  P {b['zP']:+.3f}({m.se()['zP']:.3f})  "
          f"G {b['zG']:+.3f}({m.se()['zG']:.3f})  PxG {b['zPzG']:+.3f}({m.se()['zPzG']:.3f}) "
          f"p={m.pvalue()['zPzG']:.3f}  N={int(m._N):,} c={s.ccode.nunique()}", flush=True)


def main() -> None:
    ivs, wrp = T.load("IVS"), T.load("WRP")
    ivs_ls = ivs.dropna(subset=["tech_good"])
    for lam in T.LAMBDAS:
        G = f"gexp_l{lam}"
        for proxy, gdp in [("core3", G), ("g_tfp", f"g_ypw_l{lam}")]:
            P = f"{proxy}_l{lam}"
            fit(ivs, "tech_good", P, gdp, "IVS", "baseline", proxy, lam)
            fit(ivs, "e234", P, gdp, "IVS", "baseline", proxy, lam)
            fit(wrp, "ai_help", P, gdp, "WRP", "baseline", proxy, lam)
            fit(ivs_ls, "life_sat", P, gdp, "IVS", "life sat (E016)", proxy, lam)
            for form in ("z2.5", "split"):
                fit(ivs, "tech_good", P, gdp, "IVS", "baseline", proxy, lam, form)
                fit(ivs, "e234", P, gdp, "IVS", "baseline", proxy, lam, form)
                fit(wrp, "ai_help", P, gdp, "WRP", "baseline", proxy, lam, form)
                fit(ivs_ls, "life_sat", P, gdp, "IVS", "life sat (E016)", proxy, lam, form)
        fit(ivs[~ivs.ccode.isin(T.OIL)], "tech_good", f"core3_l{lam}", G, "IVS", "drop oil",
            "core3", lam)
        fit(ivs[ivs.survey_year >= 2005], "tech_good", f"core3_l{lam}", G, "IVS", "surveys 2005+",
            "core3", lam)
    pd.DataFrame(ROWS).to_csv(OUT / "tech_gdp_interaction.csv", index=False)
    print("Saved output/tech_gdp_interaction.csv")


if __name__ == "__main__":
    main()
