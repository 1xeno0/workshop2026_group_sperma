"""D4 - Clean OWID life expectancy into processed.json (see README.md).

Usage (from repo root): .venv/bin/python datasets/d4_life_expectancy/process.py
"""

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "life_expectancy.json"
OUT = HERE / "processed.json"
YEAR_MIN = 1990


def main() -> None:
    raw = json.loads(RAW.read_text())
    # Latest year with any real-country observation; anything later would be a projection.
    iso = re.compile(r"^[A-Z]{3}$")
    rows = [r for r in raw if isinstance(r.get("code"), str) and iso.match(r["code"])
            and r.get("life_expectancy_0") is not None]
    latest = max(r["year"] for r in rows)

    records, countries = [], {}
    for r in rows:
        if not YEAR_MIN <= r["year"] <= latest:
            continue
        records.append({"iso3": r["code"], "year": int(r["year"]),
                        "life_expectancy": round(float(r["life_expectancy_0"]), 2)})
        countries[r["code"]] = r["entity"]
    records.sort(key=lambda x: (x["iso3"], x["year"]))
    years = [x["year"] for x in records]

    meta = {
        "id": "d4",
        "folder": "d4_life_expectancy",
        "name": "Life expectancy at birth",
        "source_name": "Our World in Data – Life expectancy (UN WPP; Riley 2005; Human Mortality Database)",
        "source_url": "https://ourworldindata.org/grapher/life-expectancy",
        "data_url": "https://ourworldindata.org/grapher/life-expectancy.csv?v=1&csvType=full&useColumnShortNames=true",
        "license": "CC BY 4.0",
        "description": ("Period life expectancy at birth: the average number of years a newborn would live "
                        "if current age-specific death rates stayed constant. OWID combines UN World Population "
                        "Prospects estimates with historical series from Riley and the Human Mortality Database."),
        "indicators": [{"key": "life_expectancy", "label": "Life expectancy", "unit": "years at birth",
                        "description": "Period life expectancy at birth (OWID column life_expectancy_0)."}],
        "hypotheses": ["H1", "H5"],
        "coverage": {"countries": len(countries), "year_min": min(years), "year_max": max(years),
                     "rows": len(records)},
        "countries": dict(sorted(countries.items())),
    }
    OUT.write_text(json.dumps({"meta": meta, "records": records}, ensure_ascii=False))
    print(meta["coverage"], records[0])


if __name__ == "__main__":
    main()
