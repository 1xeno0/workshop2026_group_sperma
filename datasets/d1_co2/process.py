"""D1 - CO2 per capita. Reads owid_co2.json (this folder), writes processed.json.

Usage: .venv/bin/python datasets/d1_co2/process.py
"""

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "owid_co2.json"
OUT = HERE / "processed.json"
YEAR_MIN = 1990


def clean(value):
    if value is None:
        return None
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) or math.isinf(v) else round(v, 4)


def main() -> None:
    raw = json.loads(RAW.read_text())
    records = []
    for entity in raw.values():
        iso = entity.get("iso_code") or ""
        if len(iso) != 3 or not iso.isalpha() or not iso.isupper():
            continue  # drops OWID_* aggregates, regions, income groups
        for row in entity.get("data", []):
            year = row.get("year")
            if year is None or year < YEAR_MIN:
                continue
            value = clean(row.get("co2_per_capita"))
            if value is None:
                continue
            records.append({"iso3": iso, "year": int(year), "co2_per_capita": value})
    records.sort(key=lambda r: (r["iso3"], r["year"]))
    years = [r["year"] for r in records]
    meta = {
        "id": "d1",
        "folder": "d1_co2",
        "name": "CO₂ & greenhouse gas emissions",
        "source_name": "Our World in Data – CO₂ and Greenhouse Gas Emissions",
        "source_url": "https://ourworldindata.org/co2-and-greenhouse-gas-emissions",
        "data_url": "https://owid-public.owid.io/data/co2/owid-co2-data.json",
        "license": "CC BY 4.0",
        "description": (
            "Annual carbon dioxide emissions per person for each country, compiled by Our World in Data "
            "from the Global Carbon Project. It covers territorial fossil-fuel and industry emissions "
            "(excluding land-use change) divided by population."
        ),
        "indicators": [{
            "key": "co2_per_capita",
            "label": "CO₂ per capita",
            "unit": "t CO₂ per person",
            "description": "Annual territorial CO₂ emissions from fossil fuels and industry, in tonnes per person (land-use change excluded).",
        }],
        "hypotheses": ["H3", "H4", "H4b"],
        "coverage": {
            "countries": len({r["iso3"] for r in records}),
            "year_min": min(years),
            "year_max": max(years),
            "rows": len(records),
        },
    }
    OUT.write_text(json.dumps({"meta": meta, "records": records}, ensure_ascii=False, separators=(",", ":")))
    print(json.dumps(meta["coverage"]), records[0])


if __name__ == "__main__":
    main()
