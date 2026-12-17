"""D2 - Energy (Our World in Data). Writes owid_energy.json next to this script.

Usage: python datasets/d2_energy/download.py
Output shape: {country: {iso_code, data: [{year, energy_per_capita, renewables_share_energy, ...}]}}
"""

from pathlib import Path

import requests

URL = "https://owid-public.owid.io/data/energy/owid-energy-data.json"
OUT = Path(__file__).resolve().parent / "owid_energy.json"


def main() -> None:
    response = requests.get(URL, timeout=300)
    response.raise_for_status()
    OUT.write_bytes(response.content)
    print(f"{OUT.name}: {len(response.json())} entities, {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
