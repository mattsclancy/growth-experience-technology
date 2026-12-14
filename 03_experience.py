"""Lifetime growth experience per (country, survey year, birth year), following the authors'
generating_lifetime_experiences_vars.do.

For a respondent born in year b and surveyed in year t (age A = t - b):
    growth_exp(lambda) = sum_{j=1}^{A-1} j^lambda * g_{b+j} / sum_{j=1}^{A-1} j^lambda
over years with non-missing growth. The birth year (j=0) and the survey year are excluded,
and the most recent year (t-1) gets the largest weight. (lambda=1 is the paper's baseline.)

Also:
    total_obs      number of non-missing growth years among j = 1..A-1 (coverage filter)
    yob_ln_gdppc   ln GDP per capita in the birth year
    preyob_k       unweighted mean growth over the k years before birth (placebo), k = 5, 10, 15

Computed twice: with the authors' growth series (mpd2023_clean) and with ours (02_growth.py).
Output: data/derived/experience.parquet
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
DER = ROOT / "data" / "derived"

LAMBDAS = [-2, -1, -0.5, 0, 0.5, 1, 2]
MAX_AGE = 99


def growth_sources() -> dict[str, pd.DataFrame]:
    ref = pd.read_stata(RAW / "bdd_replication" / "mpd2023_clean.dta")
    ref = ref[["ccode", "year", "ln_gdppc", "growth_rate"]].astype({"year": int})
    ours = pd.read_parquet(DER / "growth_mpd.parquet")
    return {"bdd": ref, "ours": ours}


def cells() -> pd.DataFrame:
    d = pd.read_parquet(DER / "ivs_ours.parquet", columns=["ccode", "survey_year", "yob"])
    t = pd.read_stata(RAW / "bdd_replication" / "ivs_clean.dta",
                      columns=["ccode", "survey_year", "yob"], convert_categoricals=False)
    w = pd.read_parquet(DER / "wrp.parquet", columns=["ccode", "survey_year", "yob"])
    c = pd.concat([d, t, w]).dropna().drop_duplicates().astype({"survey_year": int, "yob": int})
    c["age"] = c.survey_year - c.yob
    return c[(c.age >= 15) & (c.age <= MAX_AGE)].reset_index(drop=True)


def compute(c: pd.DataFrame, g: pd.DataFrame) -> pd.DataFrame:
    wide_g = g.pivot(index="ccode", columns="year", values="growth_rate")
    wide_y = g.pivot(index="ccode", columns="year", values="ln_gdppc")
    years = wide_g.columns.values
    y0 = years.min()

    # Matrix of growth for j = 1..MAX_AGE (columns) for each cell (rows)
    ok = c.ccode.isin(wide_g.index).values
    G = np.full((len(c), MAX_AGE + 1), np.nan)
    P = np.full((len(c), 15), np.nan)  # pre-birth: years b-1 .. b-15
    gmat = wide_g.reindex(c.ccode[ok]).values
    yob = c.yob.values[ok]
    for j in range(0, MAX_AGE + 1):
        col = yob + j - y0
        valid = (col >= 0) & (col < len(years))
        vals = np.full(ok.sum(), np.nan)
        vals[valid] = gmat[np.arange(ok.sum())[valid], col[valid]]
        G[ok, j] = vals
    for k in range(1, 16):
        col = yob - k - y0
        valid = (col >= 0) & (col < len(years))
        vals = np.full(ok.sum(), np.nan)
        vals[valid] = gmat[np.arange(ok.sum())[valid], col[valid]]
        P[ok, k - 1] = vals

    j = np.arange(MAX_AGE + 1)
    in_life = (j[None, :] >= 1) & (j[None, :] < c.age.values[:, None])  # j = 1..A-1
    G = np.where(in_life, G, np.nan)
    have = ~np.isnan(G)

    out = c.copy()
    out["total_obs"] = have.sum(axis=1)
    for lam in LAMBDAS:
        w = np.where(have, np.power(np.maximum(j, 1).astype(float), lam)[None, :], 0.0)
        num = np.nansum(w * np.nan_to_num(G), axis=1)
        den = w.sum(axis=1)
        out[f"gexp_{lam:g}"] = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
    for k in (5, 10, 15):
        block = P[:, :k]
        n = (~np.isnan(block)).sum(axis=1)
        out[f"preyob_{k}"] = np.where(n > 0, np.nansum(block, axis=1) / np.maximum(n, 1), np.nan)

    ly = wide_y.stack().rename("yob_ln_gdppc").reset_index().rename(columns={"year": "yob"})
    out = out.merge(ly, on=["ccode", "yob"], how="left")
    return out


def check_closed_form(e: pd.DataFrame, g: pd.DataFrame) -> None:
    """lambda=1 must equal eq. (2): (y_{t-1} - mean(y_b..y_{t-2})) / (A/2) when no growth is missing."""
    full = e[e.total_obs == e.age - 1].sample(2000, random_state=0)
    y = g.set_index(["ccode", "year"]).ln_gdppc
    cf = []
    for r in full.itertuples():
        path = y.loc[r.ccode].reindex(range(r.yob, r.survey_year))
        cf.append((path.iloc[-1] - path.iloc[:-1].mean()) / (r.age / 2))
    err = np.nanmax(np.abs(np.array(cf) - full["gexp_1"].values))
    print(f"  closed-form check (eq. 2), 2000 cells: max abs error {err:.2e}")
    assert err < 1e-5


if __name__ == "__main__":
    c = cells()
    res = []
    for name, g in growth_sources().items():
        e = compute(c, g)
        print(f"{name}: {len(e):,} cells; gexp_1 non-missing {e.gexp_1.notna().sum():,}")
        check_closed_form(e, g)
        e.insert(0, "growth_source", name)
        res.append(e)
    out = pd.concat(res, ignore_index=True)
    out.to_parquet(DER / "experience.parquet", index=False)
    print(f"Saved {DER / 'experience.parquet'}")
