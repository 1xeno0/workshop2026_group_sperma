"""D5 - Poverty & inequality, World Bank PIP (Our World in Data catalog).

Writes world_bank_pip_poverty.json and world_bank_pip_inequality.json next to this script.

Usage: python datasets/d5_poverty/download.py
Output shape: [{country, year, welfare_type, table, survey_comparability, ...indicators}]
Rows are keyed by country name (no ISO-3 code) and repeat per welfare_type / table / survey_comparability.
"""

import io
from pathlib import Path

import pandas as pd
import requests

BASE = "https://catalog.ourworldindata.org/garden/wb/2026-09-22/world_bank_pip"
OUT = Path(__file__).resolve().parent

# The full poverty table is ~950k rows (~490 MB as JSON): 2 PPP versions x 36 poverty lines.
# Keep the current PPP round and the three World Bank international lines ($3.00, $4.20, $8.30 a day).
PPP_VERSION = 2021
POVERTY_LINES = ["300", "420", "830"]


def fetch_table(name: str) -> pd.DataFrame:
    response = requests.get(f"{BASE}/{name}.feather", timeout=300)
    response.raise_for_status()
    return pd.read_feather(io.BytesIO(response.content))


def save(df: pd.DataFrame, name: str) -> None:
    df.to_json(OUT / name, orient="records")
    print(f"{name}: {len(df)} rows")


def main() -> None:
    poverty = fetch_table("poverty")
    poverty = poverty[(poverty["ppp_version"] == PPP_VERSION) & poverty["poverty_line"].isin(POVERTY_LINES)]
    save(poverty.dropna(axis="columns", how="all"), "world_bank_pip_poverty.json")
    save(fetch_table("inequality"), "world_bank_pip_inequality.json")


if __name__ == "__main__":
    main()
