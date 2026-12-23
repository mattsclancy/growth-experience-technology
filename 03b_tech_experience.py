"""Lifetime experience of each technology-change proxy, per (country, survey year, birth year).

Uses the same weighting as 03_experience.py (j = 1..A-1, weights j^lambda, lambda in {0, 1})
and the same cells. For each proxy p:
    p_l0, p_l1   lifetime experience
    p_obs        non-missing years among j = 1..A-1 (coverage; filter applied in the regressions)
    p_pre10      unweighted mean over the 10 years before birth (placebo)
    tfp_possible number of years j = 1..A-1 from 1955 on (PWT growth starts 1955), for the
                 relaxed TFP coverage rule
Output: data/derived/tech_experience.parquet
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DER = ROOT / "data" / "derived"
spec = importlib.util.spec_from_file_location("exp", ROOT / "03_experience.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)

PROXIES = ["g_tfp", "g_factor", "g_ypw", "core3", "d_elec", "d_tel", "d_net", "core3_cap5000",
           "core3_logmax", "core3_nocap", "core3_sd", "chat6sat", "le_gain"]


def main() -> None:
    cells = E.cells()
    t = pd.read_parquet(DER / "tech_proxies.parquet")
    out = cells[["ccode", "survey_year", "yob", "age"]].copy()
    for p in PROXIES:
        g = t[["ccode", "year", p]].rename(columns={p: "growth_rate"}).dropna()
        g = g.assign(ln_gdppc=np.nan)
        e = E.compute(cells, g)
        out[f"{p}_l0"], out[f"{p}_l1"] = e.gexp_0.values, e.gexp_1.values
        out[f"{p}_obs"], out[f"{p}_pre10"] = e.total_obs.values, e.preyob_10.values
        print(f"  {p:14s} cells with full-rule coverage: "
              f"{(e.total_obs >= 0.9 * (e.age - 1)).sum():,} of {len(e):,}")
    first = np.maximum(out.yob + 1, 1955)
    out["tfp_possible"] = np.clip(out.survey_year - first, 0, None)
    # identity check: experience is linear, so GDP pw = TFP + factor where all three are complete
    full = out[(out.g_tfp_obs == out.g_ypw_obs) & (out.g_tfp_obs == out.g_factor_obs) & (out.g_tfp_obs > 0)]
    err = np.abs(full.g_tfp_l1 + full.g_factor_l1 - full.g_ypw_l1).max()
    print(f"  decomposition identity, max abs error: {err:.1e}")
    assert err < 1e-9
    out.drop(columns="age").to_parquet(DER / "tech_experience.parquet", index=False)
    print(f"Saved {DER / 'tech_experience.parquet'}")


if __name__ == "__main__":
    main()
