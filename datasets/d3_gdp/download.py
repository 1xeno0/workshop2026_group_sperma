"""D3 - GDP per capita, World Bank (Our World in Data grapher). Writes gdp_per_capita_worldbank.json next to this script.

Usage: python datasets/d3_gdp/download.py
Output shape: [{entity, code, year, ny_gdp_pcap_pp_kd, owid_region}]
"""

import io
from pathlib import Path

import pandas as pd
import requests

URL = "https://ourworldindata.org/grapher/gdp-per-capita-worldbank.csv?v=1&csvType=full&useColumnShortNames=true"
HEADERS = {"User-Agent": "workshop2026-group-project/1.0"}
OUT = Path(__file__).resolve().parent / "gdp_per_capita_worldbank.json"


def main() -> None:
    response = requests.get(URL, headers=HEADERS, timeout=300)
    response.raise_for_status()
    df = pd.read_csv(io.BytesIO(response.content))
    df.to_json(OUT, orient="records")
    print(f"{OUT.name}: {len(df)} rows")


if __name__ == "__main__":
    main()
