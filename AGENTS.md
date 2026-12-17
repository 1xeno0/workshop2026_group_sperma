# Workshop 2026 — Group Sperma

Project: "Global development & sustainability" (Option B) — 5 datasets from Our World in Data, connected into one graph, with explicit hypotheses, graphs, and a conclusion based on the connections.

## 5 datasets (join key: country ISO-3 × year)

| Node | Dataset | Link |
|---|---|---|
| D1 | CO₂ & GHG emissions | `catalog.ourworldindata.org/emissions/owid_co2` |
| D2 | Energy | `catalog.ourworldindata.org/energy/owid_energy` |
| D3 | GDP per capita | `ourworldindata.org/grapher/gdp-per-capita-worldbank.csv` |
| D4 | Life expectancy | `ourworldindata.org/grapher/life-expectancy.csv` |
| D5 | Poverty & inequality (World Bank PIP) | `catalog.ourworldindata.org/wb/world_bank_pip` |

## Graph view (datasets → indicator nodes → hypothesis edges)

```mermaid
graph LR
  subgraph JOIN["Join key (hub)"]
    K[("country ISO-3 × year")]
  end

  subgraph SRC["5 datasets"]
    D1["owid_co2"]
    D2["owid_energy"]
    D3["gdp-per-capita-worldbank"]
    D4["life-expectancy"]
    D5["world_bank_pip"]
  end

  subgraph IND["Indicator nodes"]
    CO2["CO₂ per capita"]
    EN["Energy per capita"]
    REN["Renewable share"]
    GDP["GDP per capita"]
    LE["Life expectancy"]
    POV["Poverty rate"]
  end

  D1 --> CO2
  D2 --> EN
  D2 --> REN
  D3 --> GDP
  D4 --> LE
  D5 --> POV

  D1 -. "geo × year" .- K
  D2 -. "geo × year" .- K
  D3 -. "geo × year" .- K
  D4 -. "geo × year" .- K
  D5 -. "geo × year" .- K

  GDP -- "H1 +" --> LE
  GDP -- "H2 +" --> EN
  GDP -- "H3 +" --> CO2
  EN -- "H4 +" --> CO2
  REN -- "H4b −" --> CO2
  POV -- "H5 −" --> LE
```

### Edge legend

| Edge | Type | Meaning | Expected sign | Graph test |
|---|---|---|---|---|
| dotted `geo × year` | join | Shared country-year key across all 5 datasets | — | Merge check, coverage table |
| H1 GDP → LE | hypothesis | Preston curve: richer → longer life, concave | + (diminishing) | Scatter + log fit, correlation |
| H2 GDP → EN | hypothesis | Income raises energy use, diminishing returns | + | Log-log scatter + fit |
| H3 GDP → CO₂ | hypothesis | EKC: emissions rise then plateau/fall | + then − | Scatter + quadratic fit |
| H4 EN → CO₂ | hypothesis | More energy use → more emissions, moderated by mix | + | Scatter + regression |
| H4b REN → CO₂ | hypothesis | Cleaner grid weakens the EN→CO₂ link | − | Interaction / stratified regression |
| H5 POV → LE | hypothesis | Higher poverty → lower life expectancy | − | Scatter + regression |

**Graph weights after analysis**: set each hypothesis edge weight to the observed correlation (or standardized β); node size = number of significant edges (degree/centrality). Most central node is likely GDP per capita or Energy per capita.

**Second graph layer (optional)**: countries as nodes, edge = similarity across the 6 indicators (standardized, above threshold), colored by region — reveals clusters/communities (e.g. high-income low-emission vs industrializing high-emission).

## Deliverable structure

- Data acquisition scripts (reproducible download of the 5 datasets)
- Cleaning & join on ISO-3 + year; derived indicators (per-capita, growth, shares)
- Hypothesis tests H1–H5 with graphs (network diagram, correlation heatmap, hypothesis panels, time trends, country clusters, choropleth)
- Connection-based conclusion: supported/rejected edges with r/R²/p values, central node, cluster insights, limitations
