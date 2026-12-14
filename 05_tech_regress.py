"""Growth experience and attitudes to technology: the pre-specified design in
PLAN_tech_attitudes.md §5, with the first-pass scope in §9.

Outcomes: E016 tech_good (main), tech_ord, E234, WRP ai_help, ai_help_any.
Treatment: lifetime growth experience, lambda in {0, 1}, from our corrected Maddison series.
Spec A = paper Table I col 1 (country FE); Spec B = col 2 (country x survey-year FE, preferred).
Unweighted OLS, SEs clustered by country, singletons dropped. Coefficients are
standardised (SD of outcome per SD of growth experience, on the estimation sample);
with FE this equals beta_raw * sd(x) / sd(y), so each model is fitted once.
Output: output/tech_results.csv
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

LAMBDAS = [0, 1]
POST_COMMUNIST = {
    "ARM", "AZE", "BLR", "EST", "GEO", "KAZ", "KGZ", "LTU", "LVA", "MDA", "RUS", "TJK", "TKM",
    "UKR", "UZB",  # former USSR
    "POL", "CZE", "SVK", "HUN", "ROU", "BGR", "ALB",  # Central/Eastern Europe
    "SVN", "HRV", "BIH", "SRB", "MNE", "MKD", "XKX",  # former Yugoslavia
}
BASIC = {"IVS": ["sex", "marital", "religion", "edu"], "WRP": ["sex", "edu"]}


def prepare(d: pd.DataFrame, kind: str, growth_source: str = "ours") -> pd.DataFrame:
    d = d.copy()
    for v in BASIC[kind]:
        d[v] = d[v].fillna(-99)
    d = d.dropna(subset=["yob", "age"]).astype({"yob": int, "survey_year": int, "age": int})
    reg = pd.read_stata(RAW / "bdd_replication" / "ccode_with_regions.dta")
    reg.loc[len(reg)] = ["XKX", "Europe", "Eastern Europe"]
    d = d.merge(reg[["ccode", "subregion"]].drop_duplicates("ccode"), on="ccode", how="left")
    e = pd.read_parquet(DER / "experience.parquet")
    e = e[e.growth_source == growth_source].drop(columns=["growth_source", "age"])
    e = e.rename(columns={"gexp_0": "gexp_l0", "gexp_1": "gexp_l1"})
    d = d.merge(e, on=["ccode", "survey_year", "yob"], how="left")
    born = d["born_country"] if "born_country" in d else pd.Series(np.nan, index=d.index)
    keep = (born != 0) & d.total_obs.notna() & (d.total_obs >= 0.9 * (d.age - 1))
    d = d[keep].copy()
    d["svy_year"] = d.survey + "_" + d.survey_year.astype(str)
    d["subreg_yob"] = d.subregion + "_" + d.yob.astype(str)
    d["ccode_year"] = d.ccode + "_" + d.survey_year.astype(str)
    d["post_communist"] = d.ccode.isin(POST_COMMUNIST)
    return d


def fe_list(spec: str, kind: str, drop_edu: bool = False, extra: tuple = ()) -> list[str]:
    basic = [b for b in BASIC[kind] if not (drop_edu and b == "edu")]
    first = "ccode" if spec == "A" else "ccode_year"
    return [first, "svy_year", "subreg_yob", "age", *basic, *extra]


def run(d, y, x, fe, controls=()) -> dict:
    cols = [y, x, "yob_ln_gdppc", *controls, *fe]
    s = d.dropna(subset=cols).reset_index(drop=True)
    rhs = " + ".join(["X", "yob_ln_gdppc", *controls])
    s = s.assign(Y=s[y], X=s[x])
    m = pf.feols(f"Y ~ {rhs} | {' + '.join(fe)}", data=s, vcov={"CRV1": "ccode"},
                 fixef_rm="singleton")
    est = s.loc[m._data.index]
    scale = est["X"].std() / est["Y"].std()
    return {
        "beta_std": m.coef()["X"] * scale,
        "se_std": m.se()["X"] * scale,
        "p": m.pvalue()["X"],
        "beta_raw": m.coef()["X"],
        "sd_x": est["X"].std(),
        "sd_y": est["Y"].std(),
        "mean_y": est["Y"].mean(),
        "N": int(m._N),
        "countries": est.ccode.nunique(),
        "country_years": est.ccode_year.nunique(),
    }


def main() -> None:
    ivs = prepare(pd.read_parquet(DER / "ivs_ours.parquet"), "IVS")
    ivs_bdd = prepare(pd.read_parquet(DER / "ivs_ours.parquet"), "IVS", growth_source="bdd")
    wrp = prepare(pd.read_parquet(DER / "wrp.parquet"), "WRP")
    data = {"IVS": ivs, "WRP": wrp}
    rows = []

    def add(block, label, d, kind, y, lam, spec, x=None, drop_edu=False, extra=(), controls=(),
            sample=None):
        x = x or f"gexp_l{lam}"
        r = run(d, y, x, fe_list(spec, kind, drop_edu, extra), controls)
        rows.append({"block": block, "label": label, "dataset": kind, "outcome": y,
                     "regressor": x, "lambda": lam, "spec": spec, "sample": sample or "full", **r})
        print(f"{block:12s} {label:34s} {y:16s} l={lam} {spec} "
              f"b={r['beta_std']:+.3f} ({r['se_std']:.3f}) N={r['N']:,} c={r['countries']}",
              flush=True)

    # 5.1 Main estimates
    outcomes = {"IVS": ["tech_good", "tech_ord", "e234"], "WRP": ["ai_help", "ai_help_any"]}
    for kind, ys in outcomes.items():
        for y in ys:
            for lam in LAMBDAS:
                for spec in ("A", "B"):
                    add("main", "baseline", data[kind], kind, y, lam, spec)
    for kind, y in [("IVS", "tech_good"), ("IVS", "e234"), ("WRP", "ai_help")]:
        for lam in LAMBDAS:
            add("main", "no education control", data[kind], kind, y, lam, "B", drop_edu=True)

    # 5.2 Specificity: comparison outcomes on a common sample with the tech outcome
    for comp in ["life_sat", "fin_sat", "god_important", "competition_good", "trust_govt"]:
        s = ivs.dropna(subset=["tech_good", comp])
        for lam in LAMBDAS:
            add("specificity", f"vs {comp}", s, "IVS", "tech_good", lam, "B", sample=f"both:{comp}")
            add("specificity", f"vs {comp}", s, "IVS", comp, lam, "B", sample=f"both:{comp}")
    for comp in ["gm_help", "nuclear_help"]:
        s = wrp.dropna(subset=["ai_help", comp])
        for lam in LAMBDAS:
            add("specificity", f"vs {comp}", s, "WRP", "ai_help", lam, "B", sample=f"both:{comp}")
            add("specificity", f"vs {comp}", s, "WRP", comp, lam, "B", sample=f"both:{comp}")
    for lam in LAMBDAS:
        add("specificity", "battery control (count, FE)", ivs, "IVS", "tech_good", lam, "B",
            extra=("battery_good",))
        add("specificity", "battery control (share)", ivs, "IVS", "tech_good", lam, "B",
            controls=("battery_share",))
        add("specificity", "mood controls (A170, C006)", ivs, "IVS", "tech_good", lam, "B",
            controls=("life_sat", "fin_sat"))

    # 5.3 Falsification and robustness
    for k in (5, 10, 15):
        for spec in ("A", "B"):
            add("placebo", f"pre-birth {k}y", ivs, "IVS", "tech_good", None, spec, x=f"preyob_{k}")
        add("placebo", f"pre-birth {k}y", ivs, "IVS", "e234", None, "B", x=f"preyob_{k}")
        add("placebo", f"pre-birth {k}y", wrp, "WRP", "ai_help", None, "B", x=f"preyob_{k}")
    for lam in LAMBDAS:
        add("robustness", "drop post-communist", ivs[~ivs.post_communist], "IVS", "tech_good",
            lam, "B")
        add("robustness", "WVS only", ivs[ivs.survey == "WVS"], "IVS", "tech_good", lam, "B")
        add("robustness", "authors' growth series", ivs_bdd, "IVS", "tech_good", lam, "B")
        add("robustness", "drop post-communist", wrp[~wrp.post_communist], "WRP", "ai_help",
            lam, "B")

    pd.DataFrame(rows).to_csv(OUT / "tech_results.csv", index=False)
    print("Saved output/tech_results.csv")


if __name__ == "__main__":
    main()
