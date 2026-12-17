"""D5 - Poverty & inequality (World Bank PIP via Our World in Data): raw JSON -> processed.json.

Reads only files in this folder:
  world_bank_pip_poverty.json     (written by download.py)
  world_bank_pip_inequality.json  (written by download.py)
  country_iso3.json               (checked-in country name -> ISO-3 mapping; null = aggregate/sub-national, dropped)

Series choice (one value per country-year):
  poverty_rate = headcount_ratio, poverty_line "300" ($3.00/day, 2021 PPP),
                 table "Income or consumption intra/extrapolated" (PIP lineup: one series per country, every year).
  gini         = gini, table "Income or consumption consolidated" (survey years only; one welfare type per country).

Usage: .venv/bin/python datasets/d5_poverty/process.py
"""

import json
import math
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
YEAR_MIN = 1990
POVERTY_LINE = 300
POVERTY_TABLE = "Income or consumption intra/extrapolated"
GINI_TABLE = "Income or consumption consolidated"

META = {
    "id": "d5",
    "folder": "d5_poverty",
    "name": "Poverty & inequality",
    "source_name": "Our World in Data – Poverty (World Bank Poverty and Inequality Platform)",
    "source_url": "https://ourworldindata.org/poverty",
    "data_url": "https://catalog.ourworldindata.org/garden/wb/2026-09-22/world_bank_pip/poverty.feather",
    "inequality_data_url": "https://catalog.ourworldindata.org/garden/wb/2026-09-22/world_bank_pip/inequality.feather",
    "pip_url": "https://pip.worldbank.org",
    "license": "CC BY 4.0",
    "description": (
        "Share of people living in extreme poverty and how unequally income is distributed, per country and year. "
        "Data come from the World Bank Poverty and Inequality Platform (PIP), based on household surveys, "
        "as harmonised by Our World in Data."
    ),
    "indicators": [
        {
            "key": "poverty_rate",
            "label": "Poverty rate ($3.00/day)",
            "unit": "% of population below $3.00/day (2021 PPP)",
            "description": (
                "Share of the population living on less than $3.00 a day (international poverty line, 2021 prices "
                "adjusted for purchasing power). World Bank lineup series, interpolated/extrapolated between surveys."
            ),
        },
        {
            "key": "gini",
            "label": "Gini coefficient",
            "unit": "Gini index, 0–1 (0 = perfect equality, 1 = maximal inequality)",
            "description": (
                "Inequality of income or consumption within a country. Available only in survey years "
                "(not interpolated)."
            ),
        },
    ],
    "hypotheses": ["H5"],
}


def rounded(value: float, digits: int):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    return round(float(value), digits)


def main() -> None:
    mapping: dict[str, str | None] = json.loads((HERE / "country_iso3.json").read_text(encoding="utf-8"))

    poverty = pd.read_json(HERE / "world_bank_pip_poverty.json")
    poverty = poverty[
        (poverty["table"] == POVERTY_TABLE) & (poverty["poverty_line"].astype(int) == POVERTY_LINE)
    ][["country", "year", "headcount_ratio"]].rename(columns={"headcount_ratio": "poverty_rate"})

    inequality = pd.read_json(HERE / "world_bank_pip_inequality.json")
    inequality = inequality[inequality["table"] == GINI_TABLE][["country", "year", "gini"]]

    for name, df in (("poverty", poverty), ("inequality", inequality)):
        dupes = df.duplicated(["country", "year"]).sum()
        if dupes:
            raise SystemExit(f"{name}: {dupes} duplicate country-year rows after series selection")

    df = poverty.merge(inequality, on=["country", "year"], how="outer")

    unmapped = sorted(set(df["country"]) - set(mapping))
    if unmapped:
        print(f"WARNING: names missing from country_iso3.json (dropped): {unmapped}")
    dropped = sorted(n for n in set(df["country"]) if n in mapping and mapping[n] is None)
    print(f"Dropped aggregates / sub-national / non-ISO entities ({len(dropped)}): {dropped}")

    df["iso3"] = df["country"].map(mapping)
    df = df[df["iso3"].notna() & (df["year"] >= YEAR_MIN)]
    df = df.dropna(subset=["poverty_rate", "gini"], how="all")
    df = df.sort_values(["iso3", "year"])

    records = [
        {
            "iso3": row.iso3,
            "year": int(row.year),
            "poverty_rate": rounded(row.poverty_rate, 3),
            "gini": rounded(row.gini, 4),
        }
        for row in df.itertuples(index=False)
    ]

    meta = dict(META)
    meta["coverage"] = {
        "countries": int(df["iso3"].nunique()),
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
        "rows": len(records),
    }
    meta["coverage_by_indicator"] = {
        key: {
            "countries": int(df.loc[df[key].notna(), "iso3"].nunique()),
            "year_min": int(df.loc[df[key].notna(), "year"].min()),
            "year_max": int(df.loc[df[key].notna(), "year"].max()),
            "non_null": int(df[key].notna().sum()),
        }
        for key in ("poverty_rate", "gini")
    }

    out = HERE / "processed.json"
    out.write_text(json.dumps({"meta": meta, "records": records}, ensure_ascii=False), encoding="utf-8")
    print(f"processed.json: {meta['coverage']}")
    print(f"by indicator: {meta['coverage_by_indicator']}")


if __name__ == "__main__":
    main()
