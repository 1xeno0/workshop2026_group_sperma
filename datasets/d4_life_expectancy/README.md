# D4 – Life expectancy at birth

**What:** Period life expectancy at birth per country and year: the average number of years a newborn would live if current death rates stayed the same.

**Publisher:** Our World in Data, combining UN World Population Prospects (WPP), Riley (2005) and the Human Mortality Database.

- Source page: https://ourworldindata.org/grapher/life-expectancy
- Data URL (used by `download.py`): https://ourworldindata.org/grapher/life-expectancy.csv?v=1&csvType=full&useColumnShortNames=true
- License: CC BY 4.0 — cite "UN WPP (2024); HMD (2024); Zijdeman et al. (2015); Riley (2005) – processed by Our World in Data".

## Indicator
| key | unit | from |
|---|---|---|
| `life_expectancy` | years at birth | `life_expectancy_0` |

## Coverage (computed by `process.py`)
236 countries, 1990–2023, 8,024 rows.

## Cleaning
1. Keep rows whose `code` is a 3-letter uppercase ISO code (drops OWID_* aggregates, regions, continents).
2. Drop null values; keep years 1990 up to the latest observed year (2023; the file contains no projection years).
3. Round to 2 decimals, sort by iso3/year. `meta.countries` maps iso3 → country name.

Run: `.venv/bin/python datasets/d4_life_expectancy/process.py`

## Hypotheses fed
- **H1** GDP per capita → life expectancy (+, diminishing; Preston curve)
- **H5** Poverty rate → life expectancy (−)

## Limitations
- Period (not cohort) measure; crises like COVID-19 show as sharp dips.
- Recent years for countries with weak vital registration are UN model estimates.
- Some territories (e.g. small islands) have no matching data in other datasets.
