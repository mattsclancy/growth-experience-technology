"""Build country-year GDP per capita growth from the raw Maddison Project Database 2023.

growth_t = ln(gdppc_t) - ln(gdppc_{t-1}). Interior gaps in gdppc are filled by
compound annual growth between the surrounding observed years, i.e. linear
interpolation of ln(gdppc) (paper fn. 11). Years 1850-2022.

Checks the result against the authors' mpd2023_clean.dta.
Output: data/derived/growth_mpd.parquet with ccode, year, ln_gdppc, growth_rate.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "derived"
OUT.mkdir(parents=True, exist_ok=True)

FIRST_YEAR, LAST_YEAR = 1850, 2022


def build() -> pd.DataFrame:
    m = pd.read_stata(RAW / "maddison2023" / "maddison2023_web.dta")
    m = m.rename(columns={"countrycode": "ccode"})[["ccode", "year", "gdppc"]]
    m = m[m.year.between(FIRST_YEAR, LAST_YEAR)]

    # Full country x year grid so interior gaps are explicit
    grid = pd.MultiIndex.from_product(
        [m.ccode.unique(), range(FIRST_YEAR, LAST_YEAR + 1)], names=["ccode", "year"]
    ).to_frame(index=False)
    g = grid.merge(m, on=["ccode", "year"], how="left").sort_values(["ccode", "year"])

    g["ln_gdppc"] = np.log(g.gdppc)
    # Linear interpolation of ln(gdppc) inside observed range only (no extrapolation)
    g["ln_gdppc"] = g.groupby("ccode").ln_gdppc.transform(
        lambda s: s.interpolate(method="linear", limit_area="inside")
    )
    g = splice_predecessor(g, "CSK", ["CZE", "SVK"])
    g["growth_rate"] = g.groupby("ccode").ln_gdppc.diff()
    return g[["ccode", "year", "ln_gdppc", "growth_rate"]]


def splice_predecessor(g: pd.DataFrame, pred: str, successors: list[str]) -> pd.DataFrame:
    """Extend successor states back in time using the predecessor's growth rates.

    The authors copy Czechoslovakia's *levels* into missing Czech/Slovak years,
    which creates an artificial jump at the splice year (CZE 1970: -16%,
    SVK 1985: -11%). Here the predecessor's ln(gdppc) path is shifted so it
    meets the successor's first observed value, so growth rates carry over
    without a break.
    """
    lp = g[g.ccode == pred].set_index("year").ln_gdppc
    for s in successors:
        mask = g.ccode == s
        ls = g.loc[mask].set_index("year").ln_gdppc
        first = ls.first_valid_index()
        shift = ls[first] - lp[first]
        fill = (lp + shift).where(lp.index < first)
        g.loc[mask, "ln_gdppc"] = ls.fillna(fill).values
    return g[g.ccode != pred]


def check(g: pd.DataFrame) -> None:
    ref = pd.read_stata(RAW / "bdd_replication" / "mpd2023_clean.dta")
    ref = ref[["ccode", "year", "ln_gdppc", "growth_rate"]]
    x = g.merge(ref, on=["ccode", "year"], how="outer", suffixes=("", "_ref"), indicator=True)

    only_ours = sorted(x.loc[x._merge == "left_only", "ccode"].unique())
    only_ref = sorted(x.loc[x._merge == "right_only", "ccode"].unique())
    print(f"Countries only in ours: {only_ours}")
    print(f"Countries only in reference: {only_ref}")

    b = x[x._merge == "both"]
    miss_ours = b.growth_rate.isna() & b.growth_rate_ref.notna()
    miss_ref = b.growth_rate.notna() & b.growth_rate_ref.isna()
    both = b.growth_rate.notna() & b.growth_rate_ref.notna()
    diff = (b.growth_rate - b.growth_rate_ref).abs()[both]
    print(f"Country-years with growth in both: {both.sum():,}")
    print(f"  max abs diff: {diff.max():.2e}; share within 1e-5: {(diff < 1e-5).mean():.4f}")
    print(f"Growth missing in ours only: {miss_ours.sum()}; in reference only: {miss_ref.sum()}")
    if miss_ref.sum() or miss_ours.sum():
        print(b.loc[miss_ours | miss_ref, ["ccode", "year", "growth_rate", "growth_rate_ref"]].to_string())


if __name__ == "__main__":
    g = build()
    check(g)
    g.to_parquet(OUT / "growth_mpd.parquet", index=False)
    print(f"Saved {OUT / 'growth_mpd.parquet'} ({len(g):,} rows)")
