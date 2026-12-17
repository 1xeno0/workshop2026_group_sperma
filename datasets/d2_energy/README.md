# D2 – Energy use & renewables

**Publisher:** Our World in Data (OWID), compiled from the Energy Institute *Statistical Review of World Energy*, U.S. EIA and Ember.

- Source page: https://ourworldindata.org/energy
- Exact data URL (fetched by `download.py`): https://owid-public.owid.io/data/energy/owid-energy-data.json
- Codebook: https://github.com/owid/energy-data
- License: CC BY 4.0. Cite as: *Our World in Data – Energy Data (owid/energy-data)*.

## Indicators
| key | unit | meaning |
|---|---|---|
| `energy_per_capita` | kWh per person | Primary energy consumption per person |
| `renewables_share_energy` | % of primary energy | Share of primary energy from renewables |
| `renewables_share_elec` | % of electricity generation | Share of electricity generation from renewables (Ember / Energy Institute) |

## Coverage (computed by `process.py`)
218 countries, 1990–2025, 7,602 country-year rows (a row is kept if any indicator is present). Non-null counts per indicator:

| key | countries | rows |
|---|---|---|
| `energy_per_capita` | 217 | 7,354 |
| `renewables_share_energy` | 79 | 2,765 |
| `renewables_share_elec` | 213 | 6,171 |

## Cleaning steps
1. Load `owid_energy.json` (`{country: {iso_code, data: [...]}}`).
2. Drop entities without a 3-letter uppercase ISO code. This removes OWID_* aggregates, continents, income groups and Ember regions.
3. Keep years ≥ 1990 and rows where at least one indicator is non-null.
4. Round values to 4 decimals, use null for missing values, and sort by iso3 and year.

Run: `.venv/bin/python datasets/d2_energy/process.py` → `processed.json`.

## Hypothesis edges fed
- **H2** GDP → Energy (+, diminishing returns)
- **H4** Energy → CO₂ (+)
- **H4b** Renewables share weakens Energy → CO₂ (−). H4b uses `renewables_share_elec` ("cleaner grid" in AGENTS.md) because it covers far more countries than `renewables_share_energy`.

## Limitations
- `renewables_share_energy` covers only 79 mostly larger economies. This is why H4b uses the electricity share. Electricity is only part of total energy use, so that share is a proxy for the whole energy mix.
- Primary energy uses the substitution method, which inflates non-fossil electricity to its fossil-equivalent input.
- Traditional biomass is largely missing, so energy use in low-income countries is understated.
