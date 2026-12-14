"""Harmonise the World Risk Poll 2019 and 2021 waves (AI help/harm question).

Source: Lloyd's Register Foundation, World Risk Poll harmonised wave files
(github.com/lrfoundation/world_risk_poll_data, CC BY-SA 4.0).

Coding (PLAN_tech_attitudes.md §9, fixed before estimation):
  ai_help      1 = mostly help, 0 = mostly harm; no opinion / neither / DK / refused -> missing
  ai_help_any  1 = mostly help, 0 = harm / no opinion / neither; DK / refused -> missing
  gm_help, nuclear_help: same as ai_help for the 2019 GM food and nuclear power items
Birth year = survey year - age. No birthplace variable, so all respondents are kept.
Output: data/derived/wrp.parquet
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw" / "world_risk_poll"
OUT = ROOT / "data" / "derived"

WAVES = {
    2019: {"ai": "L4C", "gm": "L4A", "nuclear": "L4B"},
    2021: {"ai": "WP22227"},
}


def help_harm(s: pd.Series, others_zero: bool) -> pd.Series:
    zero = [2, 3, 4] if others_zero else [2]
    return pd.Series(np.select([s == 1, s.isin(zero)], [1.0, 0.0], np.nan), index=s.index)


def build() -> pd.DataFrame:
    frames = []
    for year, items in WAVES.items():
        d = pd.read_parquet(RAW / f"WRP_{year}.parquet")
        out = pd.DataFrame({
            "survey": "WRP",
            "ccode": d.COUNTRY_ISO3,
            "survey_year": d.Year.astype(int),
            "weight": d.WGT,
            "age": d.Age,
            "sex": d.Gender.where(d.Gender.isin([1, 2]), -99),
            "edu": d.Education.where(d.Education.isin([1, 2, 3]), -99),
        })
        out["yob"] = out.survey_year - out.age
        out["ai_help"] = help_harm(d[items["ai"]], others_zero=False)
        out["ai_help_any"] = help_harm(d[items["ai"]], others_zero=True)
        for k in ("gm", "nuclear"):
            out[f"{k}_help"] = help_harm(d[items[k]], others_zero=False) if k in items else np.nan
        frames.append(out)
    w = pd.concat(frames, ignore_index=True)
    w = w[w.age.between(15, 99)]
    return w.reset_index(drop=True)


if __name__ == "__main__":
    w = build()
    w.to_parquet(OUT / "wrp.parquet", index=False)
    print(f"Saved {OUT / 'wrp.parquet'}: {len(w):,} rows, {w.ccode.nunique()} countries")
    print(w.groupby("survey_year")[["ai_help", "ai_help_any", "gm_help", "nuclear_help"]]
          .agg(["count", "mean"]).round(3).to_string())
