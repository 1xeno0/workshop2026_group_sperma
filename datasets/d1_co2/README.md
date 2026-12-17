# D1 – CO₂ emissions per capita

**Publisher:** Our World in Data (based on the Global Carbon Project).
**Source page:** https://ourworldindata.org/co2-and-greenhouse-gas-emissions (codebook: https://github.com/owid/co2-data)
**Data URL:** https://owid-public.owid.io/data/co2/owid-co2-data.json
**License:** CC BY 4.0 — cite "Our World in Data – CO₂ and Greenhouse Gas Emissions".

## Indicator
| key | label | unit |
|---|---|---|
| `co2_per_capita` | CO₂ per capita | t CO₂ per person (territorial, fossil fuels + industry, no land-use change) |

## Coverage (computed by `process.py`)
218 countries, 1990–2025, 7,835 rows.

## Files / how to run
- `download.py` → `owid_co2.json` (raw, gitignored)
- `process.py` → `processed.json`: `.venv/bin/python datasets/d1_co2/process.py`

## Cleaning
1. Keep only entities with a 3-letter uppercase ISO code (drops `OWID_*` aggregates, continents, income groups).
2. Keep years ≥ 1990.
3. Drop rows where `co2_per_capita` is missing/NaN; round to 4 decimals.
4. Sort by iso3, year.

## Hypotheses fed
- **H3** GDP → CO₂ (environmental Kuznets curve, + then −)
- **H4** Energy use → CO₂ (+)
- **H4b** Renewables share → CO₂ (−)

## Limitations
- Territorial (production-based) emissions: ignores emissions embedded in imports.
- Excludes land-use change; other greenhouse gases are not included.
- Latest year is often a preliminary estimate; small territories can show extreme per-capita values.
