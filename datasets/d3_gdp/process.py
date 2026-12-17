"""D3 - GDP per capita (PPP). Reads gdp_per_capita_worldbank.json, writes processed.json.

Usage: .venv/bin/python datasets/d3_gdp/process.py
"""

import json
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "gdp_per_capita_worldbank.json"
OUT = HERE / "processed.json"
YEAR_MIN = 1990
ISO3 = re.compile(r"^[A-Z]{3}$")


def main() -> None:
    df = pd.DataFrame(json.loads(RAW.read_text()))
    df = df[df["code"].notna() & df["code"].astype(str).str.match(ISO3)]
    df = df[df["year"] >= YEAR_MIN]
    df = df.rename(columns={"code": "iso3", "ny_gdp_pcap_pp_kd": "gdp_per_capita"})
    df = df[df["gdp_per_capita"].notna()].sort_values(["iso3", "year"])

    countries = df.groupby("iso3")["entity"].last().to_dict()
    regions = {
        iso: (s.dropna().iloc[-1] if s.notna().any() else None)
        for iso, s in df.groupby("iso3")["owid_region"]
    }
    records = [
        {"iso3": r.iso3, "year": int(r.year), "gdp_per_capita": round(float(r.gdp_per_capita), 2)}
        for r in df.itertuples()
    ]

    meta = {
        "id": "d3",
        "folder": "d3_gdp",
        "name": "GDP per capita (PPP)",
        "source_name": "Our World in Data – GDP per capita (World Bank WDI)",
        "source_url": "https://ourworldindata.org/grapher/gdp-per-capita-worldbank",
        "data_url": "https://ourworldindata.org/grapher/gdp-per-capita-worldbank.csv?v=1&csvType=full&useColumnShortNames=true",
        "license": "CC BY 4.0",
        "description": (
            "Gross domestic product per person, adjusted for inflation and for differences in "
            "price levels between countries (purchasing power parity). Published by the World Bank "
            "(World Development Indicators, NY.GDP.PCAP.PP.KD) and redistributed by Our World in Data."
        ),
        "indicators": [
            {
                "key": "gdp_per_capita",
                "label": "GDP per capita",
                "unit": "international-$ (2021 PPP) per person",
                "description": "GDP per capita, PPP, constant 2021 international dollars (World Bank NY.GDP.PCAP.PP.KD).",
            }
        ],
        "hypotheses": ["H1", "H2", "H3"],
        "coverage": {
            "countries": int(df["iso3"].nunique()),
            "year_min": int(df["year"].min()),
            "year_max": int(df["year"].max()),
            "rows": len(records),
        },
        "countries": countries,
        "regions": regions,
    }
    OUT.write_text(json.dumps({"meta": meta, "records": records}, ensure_ascii=False))
    print(f"{OUT.name}: {meta['coverage']}")


if __name__ == "__main__":
    main()
