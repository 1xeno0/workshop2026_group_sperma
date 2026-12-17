"""D1 - CO2 & GHG emissions (Our World in Data). Writes owid_co2.json next to this script.

Usage: python datasets/d1_co2/download.py
Output shape: {country: {iso_code, data: [{year, co2, co2_per_capita, ...}]}}
"""

from pathlib import Path

import requests

URL = "https://owid-public.owid.io/data/co2/owid-co2-data.json"
OUT = Path(__file__).resolve().parent / "owid_co2.json"


def main() -> None:
    response = requests.get(URL, timeout=300)
    response.raise_for_status()
    OUT.write_bytes(response.content)
    print(f"{OUT.name}: {len(response.json())} entities, {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
