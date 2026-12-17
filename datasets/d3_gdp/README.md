# D3 – GDP per capita (PPP)

**What:** GDP per person, adjusted for inflation and for price differences between countries (purchasing power parity).
**Publisher:** World Bank, World Development Indicators (series `NY.GDP.PCAP.PP.KD`), redistributed by Our World in Data.

- Source page: https://ourworldindata.org/grapher/gdp-per-capita-worldbank
- Data URL (used by `download.py`): https://ourworldindata.org/grapher/gdp-per-capita-worldbank.csv?v=1&csvType=full&useColumnShortNames=true
- License: CC BY 4.0. Cite: World Bank (WDI), via Our World in Data.

## Indicator
| key | unit | from |
|---|---|---|
| `gdp_per_capita` | international-$ (constant 2021 PPP) per person | `ny_gdp_pcap_pp_kd` |

## Coverage (computed by `process.py`)
198 countries, 1990–2025, 6,959 country-year rows.

## Cleaning
1. Drop rows without a 3-letter uppercase ISO code (removes OWID_* aggregates, regions, income groups).
2. Keep years ≥ 1990; drop rows with missing GDP.
3. Round to 2 decimals; sort by iso3, year.
4. `meta.countries` = {iso3: country name}, `meta.regions` = {iso3: OWID continent region}.

## Hypotheses fed
H1 (GDP → life expectancy), H2 (GDP → energy use), H3 (GDP → CO₂ per capita).

## Limitations
- PPP estimates are uncertain for poor/conflict countries and some small states are missing.
- Latest years may be preliminary; some countries' series stop early.

## Run
`.venv/bin/python datasets/d3_gdp/download.py` (raw) then `.venv/bin/python datasets/d3_gdp/process.py`.
