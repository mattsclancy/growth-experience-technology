"""Build a harmonised respondent-level IVS file (WVS time series + EVS trend file).

Mirrors the authors' cleaning_ivs.do plus the sample rules in creating_harmonized_dataset.do,
so that our build can be compared one-to-one with their ivs_clean.dta.

Raw files store missing codes as negative integers (-1 don't know, -2 no answer,
-4 not asked, -5 missing); all are treated as missing.

Also keeps the raw science/technology items for the follow-up analysis.
Output: data/derived/ivs_ours.parquet
"""
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "derived"
OUT.mkdir(parents=True, exist_ok=True)

WVS_FILE = ROOT / "WVS_Time_Series_1981-2022_stata_v5_0.dta"
EVS_ZIP = ROOT / "ZA7503_v3-0-0.dta.zip"
EVS_FILE = RAW / "evs_trend" / "ZA7503_v3-0-0.dta"

TECH_VARS = ["E016", "E022", "E217", "E218", "E234"]
# "Future changes" battery that E016 belongs to (1 good, 2 don't mind, 3 bad)
BATTERY = ["E014", "E015", "E017", "E018", "E019", "E020"]
BATTERY_CORE = ["E015", "E018"]  # asked in every wave that asks E016
COMPARISON = ["A170", "C006", "E039", "F063"]
COMMON = ["S003", "S017", "S020", "X001", "X002", "X007", "X025", "F025",
          "E069_11", "A165", "E069_01"] + BATTERY + COMPARISON
WVS_COLS = COMMON + ["S002VS", "G017"] + TECH_VARS
EVS_COLS = COMMON + ["S002EVS", "X002_02", "E016", "E022"]

# S003 codes absent from the ISO list: Northern Ireland -> UK, Kosovo, Northern Cyprus (dropped)
S003_FIX = {909: "GBR", 915: "XKX"}
S003_DROP = {197}


def ensure_evs() -> None:
    if not EVS_FILE.exists():
        EVS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(EVS_ZIP) as z:
            z.extract("ZA7503_v3-0-0.dta", EVS_FILE.parent)


def load() -> pd.DataFrame:
    ensure_evs()
    w = pd.read_stata(WVS_FILE, columns=WVS_COLS, convert_categoricals=False)
    w["survey"] = "WVS"
    w = w.rename(columns={"S002VS": "wave"})
    e = pd.read_stata(EVS_FILE, columns=EVS_COLS, convert_categoricals=False)
    e["survey"] = "EVS"
    e = e.rename(columns={"S002EVS": "wave"})
    return pd.concat([w, e], ignore_index=True)


def harmonise(d: pd.DataFrame) -> pd.DataFrame:
    # Negative codes are missing
    num = d.columns.difference(["survey"])
    d[num] = d[num].astype("float64").where(d[num] >= 0)

    # Country codes
    cc = pd.read_stata(RAW / "bdd_replication" / "countrycodes.dta")
    num2iso = dict(zip(cc.numcode.dropna().astype(int), cc.ccode[cc.numcode.notna()]))
    num2iso.update(S003_FIX)
    d = d[~d.S003.isin(S003_DROP)].copy()
    d["ccode"] = d.S003.astype(int).map(num2iso)
    unmapped = d.loc[d.ccode.isna(), "S003"].unique()
    if len(unmapped):
        sys.exit(f"Unmapped S003 codes: {unmapped}")

    out = pd.DataFrame({
        "survey": d.survey,
        "ccode": d.ccode,
        "wave": d.wave,
        "survey_year": d.S020,
        "weight": d.S017,
    })

    def binary(s, yes, no):
        return pd.Series(np.select([s.isin(yes), s.isin(no)], [1.0, 0.0], np.nan), index=s.index)

    out["trust_govt"] = binary(d.E069_11, [1, 2], [3, 4])
    out["trust_others"] = binary(d.A165, [1], [2])
    out["trust_religious"] = binary(d.E069_01, [1, 2], [3, 4])

    # Demographics: categorical, -99 = missing (enters the regression as its own category)
    out["yob"] = d.X002
    out["age"] = d.S020 - d.X002
    out["sex"] = d.X001.where(d.X001.isin([1, 2]), -99)
    out["marital"] = np.select([d.X007.isin([1, 2]), d.X007.isin([3, 4, 5, 6])], [1, 2], -99)
    out["edu"] = np.select(
        [d.X025 == 2, d.X025.isin([3, 4, 5, 6]), d.X025.isin([7, 8]), d.X025 == 1],
        [1, 2, 3, 4], -99)
    # Religion (F025). The authors' Stata code assigns missing F025 to "Other" (6),
    # because Stata's extended missings (.a, .b ...) satisfy `F025 != .`. Mirrored here.
    out["religion"] = np.select(
        [d.F025 == 0, d.F025 == 7, d.F025 == 4, d.F025.isin([1, 2, 3, 8]), d.F025 == 5, d.F025 == 6],
        [1, 2, 3, 4, 5, 7], 6)
    # Born in country: WVS G017 (waves 2-3), EVS X002_02 (2008, 2017). Missing is kept.
    born = np.select(
        [(d.G017 == 1) | (d.X002_02 == 1), d.G017.between(2, 8) | (d.X002_02 == 0)],
        [1.0, 0.0], np.nan)
    out["born_country"] = born

    for v in TECH_VARS:
        out[v] = d[v]

    # Technology outcomes (PLAN_tech_attitudes.md §4)
    out["tech_good"] = binary(d.E016, [1], [2, 3])
    out["tech_ord"] = d.E016.map({1: 1.0, 2: 0.5, 3: 0.0})
    out["e234"] = d.E234
    # Comparison outcomes: higher = more positive / more pro-competition
    out["life_sat"] = d.A170
    out["fin_sat"] = d.C006
    out["god_important"] = d.F063
    out["competition_good"] = 11 - d.E039
    # Same-battery "good thing" answers
    good = {v: d[v].map({1: 1.0, 2: 0.0, 3: 0.0}) for v in BATTERY}
    out["battery_good"] = good["E015"] + good["E018"]  # missing if either is missing
    gb = pd.DataFrame(good)
    out["battery_share"] = gb.mean(axis=1)  # share over items asked and answered

    # Sample rules from creating_harmonized_dataset.do
    out = out[~(out.age.between(0, 14))]
    out["age"] = np.floor(out.age)
    out.loc[out.yob == 2023, ["yob", "age"]] = np.nan
    out = out[~(out.survey_year > 2023)]
    out = out[~(out.age > 99)]
    return out.reset_index(drop=True)


if __name__ == "__main__":
    df = harmonise(load())
    df.to_parquet(OUT / "ivs_ours.parquet", index=False)
    print(f"Saved {OUT / 'ivs_ours.parquet'}: {len(df):,} rows, {df.ccode.nunique()} countries")
    print(df.groupby("survey").agg(n=("ccode", "size"), trust_govt_n=("trust_govt", "count"),
                                   trust_govt_mean=("trust_govt", "mean")))
