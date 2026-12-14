"""Download supporting (non-survey) data for the replication.

- Selected files from the authors' replication package (Harvard Dataverse,
  doi:10.7910/DVN/EYWTOW), fetched in original Stata format.
- Maddison Project Database 2023 (DataverseNL, doi:10.34894/INZBF2, CC-BY-4.0).
- Lloyd's Register Foundation World Risk Poll, 2019 and 2021 waves
  (github.com/lrfoundation/world_risk_poll_data, CC BY-SA 4.0).

Survey microdata (WVS time series, EVS trend file) are already in the project folder.
"""
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"

BDD_DOI = "doi:10.7910/DVN/EYWTOW"
BDD_FILES = {
    "ivs_clean.tab",
    "mpd2023_clean.tab",
    "ccode_with_regions.tab",
    "countrycodes.tab",
    "country_year_cohort_panel.tab",
}
MADDISON_FILE_ID = 421303  # maddison2023_web.dta
WRP_BASE = "https://raw.githubusercontent.com/lrfoundation/world_risk_poll_data/main"
WRP_WAVES = [2019, 2021]
HEADERS = {"User-Agent": "Mozilla/5.0 (research data download)"}


def urlopen(url: str, timeout: int):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=timeout)


def fetch(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        print(f"  exists  {dest.relative_to(ROOT)}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urlopen(url, timeout=600) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    head = tmp.read_bytes()[:64]
    if head.lstrip().lower().startswith((b"<!doctype", b"<html")):
        tmp.unlink()
        sys.exit(f"Got HTML instead of data for {url}")
    tmp.rename(dest)
    print(f"  saved   {dest.relative_to(ROOT)} ({dest.stat().st_size / 1e6:.1f} MB)")


def main() -> None:
    print("Besley-Dann-Dray replication package:")
    meta_url = f"https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId={BDD_DOI}"
    with urlopen(meta_url, timeout=60) as r:
        files = json.load(r)["data"]["latestVersion"]["files"]
    found = set()
    for f in files:
        df = f["dataFile"]
        if df["filename"] in BDD_FILES:
            found.add(df["filename"])
            stem = df["filename"].rsplit(".", 1)[0]
            fetch(
                f"https://dataverse.harvard.edu/api/access/datafile/{df['id']}?format=original",
                RAW / "bdd_replication" / f"{stem}.dta",
            )
    missing = BDD_FILES - found
    if missing:
        sys.exit(f"Not found in Dataverse listing: {missing}")

    print("Maddison Project Database 2023:")
    fetch(
        f"https://dataverse.nl/api/access/datafile/{MADDISON_FILE_ID}",
        RAW / "maddison2023" / "maddison2023_web.dta",
    )

    print("World Risk Poll:")
    for w in WRP_WAVES:
        for f in [f"WRP_{w}.parquet", f"WRP_{w}_data_dictionary.csv", f"WRP_{w}_README.txt"]:
            fetch(f"{WRP_BASE}/WRP_{w}/{f}", RAW / "world_risk_poll" / f)


if __name__ == "__main__":
    main()
