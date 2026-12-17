"""D2 - Energy: owid_energy.json -> processed.json (self-contained).

Usage: .venv/bin/python datasets/d2_energy/process.py
"""

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "owid_energy.json"
OUT = HERE / "processed.json"
YEAR_MIN = 1990
KEYS = ["energy_per_capita", "renewables_share_energy", "renewables_share_elec"]


def clean(v):
    if v is None or not isinstance(v, (int, float)) or math.isnan(v):
        return None
    return round(float(v), 4)


def main() -> None:
    raw = json.loads(RAW.read_text())
    records = []
    for entity in raw.values():
        iso = entity.get("iso_code")
        if not iso or len(iso) != 3 or not iso.isalpha() or not iso.isupper():
            continue  # aggregates (OWID_*), Ember regions, continents
        for row in entity.get("data", []):
            year = row.get("year")
            if year is None or year < YEAR_MIN:
                continue
            vals = {k: clean(row.get(k)) for k in KEYS}
            if all(v is None for v in vals.values()):
                continue
            records.append({"iso3": iso, "year": int(year), **vals})
    records.sort(key=lambda r: (r["iso3"], r["year"]))
    years = [r["year"] for r in records]
    meta = {
        "id": "d2",
        "folder": "d2_energy",
        "name": "Energy use & renewables",
        "source_name": "Our World in Data – Energy",
        "source_url": "https://ourworldindata.org/energy",
        "data_url": "https://owid-public.owid.io/data/energy/owid-energy-data.json",
        "license": "CC BY 4.0",
        "description": (
            "Primary energy consumption and energy mix per country and year, compiled by "
            "Our World in Data from the Energy Institute Statistical Review and EIA. "
            "We use energy use per person and the share of primary energy from renewables."
        ),
        "indicators": [
            {"key": "energy_per_capita", "label": "Energy use per capita",
             "unit": "kWh per person",
             "description": "Primary energy consumption per person (substitution method)."},
            {"key": "renewables_share_energy", "label": "Renewables share of energy",
             "unit": "% of primary energy",
             "description": "Share of primary energy coming from renewable sources (hydro, wind, solar, bio, other)."},
            {"key": "renewables_share_elec", "label": "Renewable share of electricity",
             "unit": "% of electricity generation",
             "description": "Share of electricity generation from renewable sources (Ember / Energy Institute)."},
        ],
        "hypotheses": ["H2", "H4", "H4b"],
        "coverage": {
            "countries": len({r["iso3"] for r in records}),
            "year_min": min(years), "year_max": max(years), "rows": len(records),
        },
    }
    OUT.write_text(json.dumps({"meta": meta, "records": records}, ensure_ascii=False))
    print(meta["coverage"], records[0])


if __name__ == "__main__":
    main()
