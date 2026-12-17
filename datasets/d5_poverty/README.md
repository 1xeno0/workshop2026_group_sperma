# D5 – Poverty & inequality (World Bank PIP)

**What it is:** the share of people in extreme poverty and a measure of income inequality, per country and year, from household surveys.
**Publisher:** World Bank, [Poverty and Inequality Platform (PIP)](https://pip.worldbank.org), harmonised by [Our World in Data](https://ourworldindata.org/poverty).

- Source page: https://ourworldindata.org/poverty
- Data URLs (fetched by `download.py`):
  - https://catalog.ourworldindata.org/garden/wb/2026-09-22/world_bank_pip/poverty.feather
  - https://catalog.ourworldindata.org/garden/wb/2026-09-22/world_bank_pip/inequality.feather
- License: CC BY 4.0. Cite as: *World Bank (2026), Poverty and Inequality Platform – processed by Our World in Data.*

## Indicators

| key | unit | meaning |
|---|---|---|
| `poverty_rate` | % of population below $3.00/day (2021 PPP) | Share of people living on less than the international poverty line |
| `gini` | Gini index on a **0–1** scale | Income/consumption inequality (0 = everyone equal, 1 = one person has everything) |

## Coverage (computed by `process.py`)

- 216 countries, 1990–2026, 7,992 country-year rows
- `poverty_rate`: 216 countries, 1990–2026, 7,992 values
- `gini`: 171 countries, 1990–2025, 2,131 values (survey years only)

## Files

- `download.py` – downloads the raw tables (keeps PPP 2021 and the $3.00/$4.20/$8.30 lines) to `world_bank_pip_*.json` (gitignored).
- `country_iso3.json` – checked-in mapping country name → ISO-3 (`null` = dropped). Built once from the entity/code columns of OWID's [population.csv](https://ourworldindata.org/grapher/population.csv?v=1&csvType=full&useColumnShortNames=true), since PIP rows on OWID carry only names.
- `process.py` – builds `processed.json`. Run: `.venv/bin/python datasets/d5_poverty/process.py`

## Cleaning steps

The raw tables repeat each country-year once per welfare type (income / consumption / both), table and survey-comparability spell. We keep exactly **one series per country-year**:

1. **poverty_rate** = `headcount_ratio` at `poverty_line` "300" from table **"Income or consumption intra/extrapolated"** (welfare_type "income or consumption"). This is the World Bank's *lineup* series: one consistent value per country for every year, interpolated between surveys and extrapolated beyond them. It gives a continuous panel that joins with the other datasets.
2. **gini** = `gini` from table **"Income or consumption consolidated"**. The lineup table has no Gini, so we use the consolidated survey table: one welfare type per country, values only in survey years. Gini stays on the 0–1 scale.
3. Map names to ISO-3 with `country_iso3.json`. Dropped: World Bank regions, "World" aggregates, urban/rural sub-series, Channel Islands (no ISO code) and Kosovo (OWID code `OWID_KOS`, not ISO). **Exception:** "Argentina (urban)" → `ARG`, because PIP only has urban surveys for Argentina and uses them as the national estimate.
4. Keep years ≥ 1990 and rows where at least one indicator is non-null. Rounding: poverty_rate 3 decimals, gini 4 decimals. Sorted by iso3, year.

Unmapped names: none (the script warns if a new name appears that is not in `country_iso3.json`).

## Hypothesis edges fed

- **H5 POV → LE**: higher poverty → lower life expectancy (expected sign −), joined with D4 on iso3 × year.

## Known limitations

- Lineup values between and after surveys are model estimates; years after the latest survey (up to 2026) are nowcasts.
- Countries with no survey (mostly small/high-income territories, e.g. Aruba, Andorra) get World Bank imputed values, often near 0 %.
- Income and consumption surveys are mixed across countries; consumption-based poverty and Gini are not fully comparable with income-based ones.
- Argentina reflects urban population only.
- Gini is sparse (survey years only), so year-matched joins with other indicators lose many rows.
