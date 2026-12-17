"""D4 - Life expectancy at birth (Our World in Data grapher). Writes life_expectancy.json next to this script.

Usage: python datasets/d4_life_expectancy/download.py
Output shape: [{entity, code, year, life_expectancy_0}]
"""

import io
from pathlib import Path

import pandas as pd
import requests

URL = "https://ourworldindata.org/grapher/life-expectancy.csv?v=1&csvType=full&useColumnShortNames=true"
HEADERS = {"User-Agent": "workshop2026-group-project/1.0"}
OUT = Path(__file__).resolve().parent / "life_expectancy.json"


def main() -> None:
    response = requests.get(URL, headers=HEADERS, timeout=300)
    response.raise_for_status()
    df = pd.read_csv(io.BytesIO(response.content))
    df.to_json(OUT, orient="records")
    print(f"{OUT.name}: {len(df)} rows")


if __name__ == "__main__":
    main()
