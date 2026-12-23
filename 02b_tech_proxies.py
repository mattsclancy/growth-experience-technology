"""Country-year technology-change proxies (PLAN_tech_change.md §2-4).

Every column is an annual *rate* for the year it is indexed by: the change from year-1 to year.
  TFP block (Penn World Table 11.0):
    g_tfp      dln rtfpna (TFP at constant national prices)
    g_ypw      dln(rgdpna / emp), GDP per worker
    g_factor   g_ypw - g_tfp: capital deepening + human capital, per worker
  core3 (headline adoption index): mean of the annual changes in three 0-1 levels
    elec01     (ln kWh pc - ln 30) / (ln 2000 - ln 30), clipped to [0, 1]. Levels are
               CHAT electricity production per capita rescaled to WDI consumption per
               capita on 1990-95, then WDI.
    tel01      (fixed + mobile subscriptions per 100) / 100, capped at 1. CHAT telephones are
               rescaled to WDI fixed lines on 1960-65, then WDI.
    net01      internet users / 100, 0 before 1990.
    d_elec, d_tel, d_net   annual changes of each level (components)
    core3      (d_elec + d_tel + d_net) / 3, all three required
  core3 robustness:
    core3_cap5000   electricity cap at 5,000 kWh
    core3_logmax    electricity = ln kWh / ln(dataset max)
    core3_nocap     telephony not capped at 100
    core3_sd        components as rates (elec dln, tel and net dpp), each / pooled SD 1950-2023
    chat6sat        CHAT-6 index: SD-scaled dln per capita of electricity, telephones, cars, TVs,
                    radios, tractors; radio/TV/cars set to 0 growth after CHAT ends where the
                    country was within 80% of the rich-country level; mean of available
  le_gain    years of life expectancy at birth gained (UN WPP 2024)

Interior gaps in levels are linearly interpolated; nothing is extrapolated.
Output: data/derived/tech_proxies.parquet (ccode, year, ...)
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
DER = ROOT / "data" / "derived"
YEARS = list(range(1870, 2026))
ELEC_FLOOR, ELEC_CAP = 30, 2000

CHAT_NAMES = {  # CHAT names not found in Maddison
    "Bosnia-Herzegovina": "BIH", "Burma": "MMR", "Democratic Republic of the Congo": "COD",
    "Hong Kong": "HKG", "Iran": "IRN", "Ivory Coast": "CIV", "Laos": "LAO", "Macedonia": "MKD",
    "Republic of the Congo": "COG", "Russia": "RUS", "South Korea": "KOR", "Syria": "SYR",
    "Taiwan": "TWN", "Venezuala": "VEN", "Vietnam": "VNM", "Somalia": "SOM",
}  # dropped: French Guiana, Indochina, North/South Vietnam, South Yemen


def wide(d: pd.DataFrame, v: str) -> pd.DataFrame:
    return d.pivot_table(index="ccode", columns="year", values=v).reindex(columns=YEARS)


def interp(w: pd.DataFrame) -> pd.DataFrame:
    return w.interpolate(axis=1, limit_area="inside")


def wdi(ind: str, iso: set) -> pd.DataFrame:
    rows = json.loads((RAW / "wdi" / f"{ind}.json").read_text())[1]
    d = pd.DataFrame([{"ccode": r["countryiso3code"], "year": int(r["date"]), "v": r["value"]}
                      for r in rows])
    return wide(d[d.ccode.isin(iso)].dropna(), "v")


def splice_level(old: pd.DataFrame, new: pd.DataFrame, anchor: range) -> pd.DataFrame:
    """Rescale `old` to `new` by the median ratio over the anchor years; `new` wins where present."""
    idx = old.index.union(new.index)
    old, new = old.reindex(idx), new.reindex(idx)
    ratio = (new[list(anchor)] / old[list(anchor)]).median(axis=1)
    return new.combine_first(old.mul(ratio, axis=0))


def pwt_block() -> pd.DataFrame:
    p = pd.read_stata(RAW / "pwt" / "pwt110.dta").rename(columns={"countrycode": "ccode"})
    p = p.sort_values(["ccode", "year"])
    dl = lambda v: p.groupby("ccode")[v].transform(lambda s: np.log(s).diff())
    p["g_tfp"] = dl("rtfpna")
    p["g_ypw"] = dl("rgdpna") - dl("emp")
    p["g_factor"] = p.g_ypw - p.g_tfp
    p = p.astype({"year": int})
    # only consecutive-year differences (PWT has no interior gaps, but be safe)
    gap = p.groupby("ccode").year.diff() != 1
    p.loc[gap, ["g_tfp", "g_ypw", "g_factor"]] = np.nan
    return p[["ccode", "year", "g_tfp", "g_ypw", "g_factor"]]


def chat(iso: set) -> pd.DataFrame:
    c = pd.read_csv(RAW / "chat" / "chat.csv", low_memory=False)
    m = pd.read_stata(RAW / "maddison2023" / "maddison2023_web.dta")
    names = dict(zip(m.country, m.countrycode)) | CHAT_NAMES
    c["ccode"] = c.country_name.map(names)
    c = c[c.ccode.isin(iso)].copy()
    for v in ["elecprod", "telephone", "vehicle_car", "tv", "radio", "ag_tractor", "xlpopulation"]:
        c[v] = pd.to_numeric(c[v], errors="coerce")
    return c


def build() -> pd.DataFrame:
    mad = pd.read_parquet(DER / "growth_mpd.parquet")
    iso = set(mad.ccode)
    c = chat(iso)
    pc = {v: interp(wide(c.assign(x=c[v] / c.xlpopulation), "x"))
          for v in ["elecprod", "telephone", "vehicle_car", "tv", "radio", "ag_tractor"]}

    # ---- electricity level (kWh per capita) ----
    kwh_wdi = wdi("EG.USE.ELEC.KH.PC", iso)
    kwh = interp(splice_level(pc["elecprod"], kwh_wdi, range(1990, 1996)))
    lk = np.log(kwh.where(kwh > 0))
    elec01 = ((lk - np.log(ELEC_FLOOR)) / (np.log(ELEC_CAP) - np.log(ELEC_FLOOR))).clip(0, 1)
    elec01_5000 = ((lk - np.log(ELEC_FLOOR)) / (np.log(5000) - np.log(ELEC_FLOOR))).clip(0, 1)
    elec01_logmax = (np.log(kwh.clip(lower=1)) / np.log(kwh.loc[:, 1950:2023].max().max())).clip(0, 1)

    # ---- telephony: fixed + mobile per 100 ----
    fixed = interp(splice_level(pc["telephone"] * 100, wdi("IT.MLT.MAIN.P2", iso), range(1960, 1966)))
    mob = wdi("IT.CEL.SETS.P2", iso).reindex(fixed.index)
    mob.loc[:, :1989] = mob.loc[:, :1989].fillna(0)
    mob = interp(mob)
    tel_raw = fixed + mob.where(fixed.notna())
    tel01 = (tel_raw / 100).clip(upper=1)

    # ---- internet ----
    net = wdi("IT.NET.USER.ZS", iso)
    net.loc[:, :1989] = net.loc[:, :1989].fillna(0)
    net01 = interp(net) / 100

    idx = sorted(set(elec01.index) | set(tel01.index) | set(net01.index))
    R = lambda w: w.reindex(idx)
    d_elec, d_tel, d_net = (R(w).diff(axis=1) for w in (elec01, tel01, net01))
    out = {
        "elec01": R(elec01), "tel01": R(tel01), "net01": R(net01),
        "d_elec": d_elec, "d_tel": d_tel, "d_net": d_net,
        "core3": (d_elec + d_tel + d_net) / 3,
        "core3_cap5000": (R(elec01_5000).diff(axis=1) + d_tel + d_net) / 3,
        "core3_logmax": (R(elec01_logmax).diff(axis=1) + d_tel + d_net) / 3,
        "core3_nocap": (d_elec + R(tel_raw / 100).diff(axis=1) + d_net) / 3,
    }
    # SD-scaled rates version (§3.4)
    zs = lambda g: g / np.nanstd(g.loc[:, 1950:2023].values)
    g_el = R(lk).diff(axis=1).clip(-0.5, 0.5)
    out["core3_sd"] = (zs(g_el) + zs(R(tel_raw).clip(upper=100).diff(axis=1)) + zs(R(net01 * 100).diff(axis=1))) / 3

    # ---- CHAT-6 with saturation imputation ----
    g6 = {"elec": zs(g_el)}
    tel_pc = R(pc["telephone"])
    g6["tel"] = zs(np.log(tel_pc.where(tel_pc > 0)).diff(axis=1).clip(-0.5, 0.5)
                   .combine_first(np.log(R(fixed)).diff(axis=1).clip(-0.5, 0.5)))
    g6["tractor"] = zs(np.log(R(pc["ag_tractor"]).where(R(pc["ag_tractor"]) > 0)).diff(axis=1).clip(-0.5, 0.5))
    for v in ["vehicle_car", "tv", "radio"]:
        lv = R(pc[v])
        g = np.log(lv.where(lv > 0)).diff(axis=1).clip(-0.5, 0.5)
        sat_level = lv.loc[:, 1995:2003].max(axis=1).nlargest(10).median()
        last_year = lv.apply(lambda r: r.last_valid_index(), axis=1)
        last_share = lv.ffill(axis=1).iloc[:, -1] / sat_level
        for cc in last_share.index[last_share >= 0.8]:
            g.loc[cc, last_year[cc] + 1:] = 0.0
        g6[v] = zs(g)
    out["chat6sat"] = pd.concat(g6).groupby(level=1).mean()

    # ---- life expectancy ----
    wpp = pd.read_csv(RAW / "wpp" / "WPP2024_Demographic_Indicators_Medium.csv.gz",
                      usecols=["ISO3_code", "Time", "LEx"], low_memory=False)
    wpp = wpp[wpp.ISO3_code.isin(iso) & (wpp.Time <= 2023)].rename(
        columns={"ISO3_code": "ccode", "Time": "year"})
    out["le_gain"] = wide(wpp, "LEx").diff(axis=1)

    long = pd.concat({k: v.reindex(columns=YEARS).stack() for k, v in out.items()},
                     axis=1).rename_axis(["ccode", "year"]).reset_index()
    long = long.merge(pwt_block(), on=["ccode", "year"], how="outer")
    long = long.dropna(how="all", subset=long.columns[2:])
    return long.sort_values(["ccode", "year"]).reset_index(drop=True)


def checks(t: pd.DataFrame) -> None:
    sub = t.dropna(subset=["g_tfp", "g_factor", "g_ypw"])
    assert np.allclose(sub.g_tfp + sub.g_factor, sub.g_ypw)
    for v in ["elec01", "tel01", "net01"]:
        s = t[v].dropna()
        assert s.between(0, 1).all(), v
    print("  coverage (countries with a non-missing value):")
    for v in ["g_tfp", "core3", "core3_sd", "chat6sat", "le_gain"]:
        s = t.dropna(subset=[v])
        print(f"    {v:12s} {s.ccode.nunique():>4} countries  {int(s.year.min())}-{int(s.year.max())}")
    show = t[t.ccode.isin(["USA", "KOR", "IND", "NGA"]) & t.year.isin([1950, 1970, 1990, 2010, 2022])]
    print(show.pivot(index="ccode", columns="year", values="elec01").round(2))


if __name__ == "__main__":
    t = build()
    checks(t)
    t.to_parquet(DER / "tech_proxies.parquet", index=False)
    print(f"Saved {DER / 'tech_proxies.parquet'} ({len(t):,} rows)")
