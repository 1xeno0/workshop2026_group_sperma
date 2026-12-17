# Workshop 2026 — Group Sperma: Global development & sustainability

We join five Our World in Data datasets on the key **country ISO-3 × year**, derive six indicators, and test five hypotheses (H1–H5, plus H4b) about how income, energy, emissions, poverty and health connect. Results are served by a small API (`api/`) and visualised on the companion website (`workshop2026_group_sperma_website`).

## Datasets

| Node | Folder | Dataset | Source page | Data file fetched | Indicators |
|---|---|---|---|---|---|
| D1 | `datasets/d1_co2/` | CO₂ & GHG emissions | [ourworldindata.org/co2-and-greenhouse-gas-emissions](https://ourworldindata.org/co2-and-greenhouse-gas-emissions) | [owid-co2-data.json](https://owid-public.owid.io/data/co2/owid-co2-data.json) | CO₂ per capita |
| D2 | `datasets/d2_energy/` | Energy | [ourworldindata.org/energy](https://ourworldindata.org/energy) | [owid-energy-data.json](https://owid-public.owid.io/data/energy/owid-energy-data.json) | Energy per capita, renewable share of electricity |
| D3 | `datasets/d3_gdp/` | GDP per capita (World Bank) | [grapher/gdp-per-capita-worldbank](https://ourworldindata.org/grapher/gdp-per-capita-worldbank) | [gdp-per-capita-worldbank.csv](https://ourworldindata.org/grapher/gdp-per-capita-worldbank.csv?v=1&csvType=full&useColumnShortNames=true) | GDP per capita (int.-$, 2021 PPP) |
| D4 | `datasets/d4_life_expectancy/` | Life expectancy | [grapher/life-expectancy](https://ourworldindata.org/grapher/life-expectancy) | [life-expectancy.csv](https://ourworldindata.org/grapher/life-expectancy.csv?v=1&csvType=full&useColumnShortNames=true) | Life expectancy at birth |
| D5 | `datasets/d5_poverty/` | Poverty & inequality (World Bank PIP) | [ourworldindata.org/poverty](https://ourworldindata.org/poverty), [pip.worldbank.org](https://pip.worldbank.org) | [poverty.feather](https://catalog.ourworldindata.org/garden/wb/2026-09-22/world_bank_pip/poverty.feather), [inequality.feather](https://catalog.ourworldindata.org/garden/wb/2026-09-22/world_bank_pip/inequality.feather) | Poverty rate (< $3.00/day), Gini |

All data: Our World in Data, CC BY 4.0. Each folder's `README.md` documents coverage, cleaning and limitations.

## Graph view (simplified)

Read left to right: every dataset plugs into the shared country-year key, gives one or two indicators, and arrows between indicators are the hypotheses. Solid = supported, dashed = not supported.

```mermaid
graph LR
  K(("country × year"))
  D1["D1 CO₂"] --- K
  D2["D2 Energy"] --- K
  D3["D3 GDP"] --- K
  D4["D4 Life exp."] --- K
  D5["D5 Poverty"] --- K

  D1 --> CO2["CO₂ per person"]
  D2 --> EN["Energy per person"]
  D2 --> REN["Renewable electricity %"]
  D3 --> GDP["★ GDP per person"]
  D4 --> LE["Life expectancy"]
  D5 --> POV["Poverty rate"]

  GDP == "H1 richer → live longer (r 0.86)" ==> LE
  GDP == "H2 richer → use more energy (r 0.94)" ==> EN
  GDP == "H3 richer → more CO₂, then flattens (r 0.88)" ==> CO2
  EN == "H4 more energy → more CO₂ (r 0.97)" ==> CO2
  REN -. "H4b cleaner grid weakens energy→CO₂? no" .-> CO2
  POV == "H5 poorer → shorter lives (r −0.71)" ==> LE
```

## Results

One point per country (its latest year ≥ 2000 with both variables); details in `api/analysis.py`.

| Edge | Result | n | r | R² | p |
|---|---|---|---|---|---|
| H1 GDP → Life expectancy | supported (concave) | 198 | 0.86 | 0.74 | < 0.001 |
| H2 GDP → Energy | supported | 191 | 0.94 | 0.87 | < 0.001 |
| H3 GDP → CO₂ | supported as rise-then-plateau; fitted turning point (~$167k) is outside the observed range, so no decline | 194 | 0.88 | 0.82 (quadratic) | < 0.001 |
| H4 Energy → CO₂ | supported | 207 | 0.97 | 0.94 | < 0.001 |
| H4b Renewables moderate Energy → CO₂ | not supported: renewables lower CO₂ at any energy level (partial r −0.44), but the interaction is not significant (p = 0.81) | 205 | — | 0.95 | 0.81 |
| H5 Poverty → Life expectancy | supported | 216 | −0.71 | 0.51 | < 0.001 |

**Central node:** GDP per capita (3 supported edges). **Limitations:** correlation ≠ causation; one cross-section, not a panel; renewable share is electricity only; poverty values in non-survey years are World Bank interpolations/nowcasts.

## Run it (API + website)

The project is two repos. Clone them side by side:

```bash
git clone <url>/workshop2026_group_sperma.git           # data + Flask API (this repo)
git clone <url>/workshop2026_group_sperma_website.git   # Next.js website
```

Requirements: Python 3.11+, Node.js 20+.

### 1. API (this repo)

```bash
cd workshop2026_group_sperma
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
# Optional: refresh data (processed.json files are committed, so the API runs without this)
for d in datasets/*/; do .venv/bin/python "$d/download.py" && .venv/bin/python "$d/process.py"; done
.venv/bin/python api.py                       # http://127.0.0.1:7788
```

Check: `curl http://127.0.0.1:7788/api/health` → `{"status":"ok", ...}`. Windows: use `.venv\Scripts\python` instead of `.venv/bin/python`.

### 2. Website (other repo)

```bash
cd ../workshop2026_group_sperma_website
cp .env.example .env.local                    # NEXT_PUBLIC_API_URL=http://localhost:7788
npm install
npm run dev                                   # http://localhost:3000
```

### Setting the IP / port

By default the API only listens on `127.0.0.1` (this computer). To open it to other devices on your network (e.g. teammates during the presentation):

1. Find your IP: macOS `ipconfig getifaddr en0`, Linux `hostname -I`, Windows `ipconfig` (IPv4 Address). Example below: `192.168.1.50`.
2. Start the API on all interfaces and allow the website origin:

   ```bash
   HOST=0.0.0.0 PORT=7788 CORS_ORIGINS=http://192.168.1.50:3000,http://localhost:3000 .venv/bin/python api.py
   ```

   Windows PowerShell: `$env:HOST="0.0.0.0"; $env:CORS_ORIGINS="http://192.168.1.50:3000,http://localhost:3000"; .venv\Scripts\python api.py`
3. Point the website at that IP in `workshop2026_group_sperma_website/.env.local`:

   ```bash
   NEXT_PUBLIC_API_URL=http://192.168.1.50:7788
   ```

4. Build and serve the website on all interfaces (`next` binds to `0.0.0.0` by default; `-p` changes the port):

   ```bash
   npm run build && npm start -- -p 3000
   ```

   Open `http://192.168.1.50:3000` from any device on the same network. `NEXT_PUBLIC_API_URL` is baked in at build time, so rebuild after changing it. Use `npm start` rather than `npm run dev` for other devices: the dev server blocks non-localhost origins unless they are listed in `allowedDevOrigins` in `next.config.ts`.

If other devices can't connect, allow ports 7788 and 3000 through the OS firewall.

## Environment variables (API)

| Variable | Default | Meaning |
|---|---|---|
| `PORT` | `7788` | Port for `python api.py` (most hosts inject their own) |
| `HOST` | `127.0.0.1` | Bind address for `python api.py`; use `0.0.0.0` in containers |
| `CORS_ORIGINS` | any `localhost` / `127.0.0.1` origin | Comma-separated website origins allowed to call the API, e.g. `https://sperma.vercel.app` |

## Hosting

1. **API** (Render / Railway / Fly.io / any VPS): deploy this repo as a Python web service.
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn -b 0.0.0.0:$PORT api.server:app`
   - Env: `CORS_ORIGINS=https://<your-website-domain>`
   - Check: `https://<api-domain>/api/health`
2. **Website** (Vercel): import `workshop2026_group_sperma_website`, set `NEXT_PUBLIC_API_URL=https://<api-domain>`, deploy. Changing the variable needs a redeploy (it is baked into the bundle).
3. Order: API first (to know its URL), then the website, then put the website URL into the API's `CORS_ORIGINS` and restart the API.

## API

| Endpoint | Returns |
|---|---|
| `GET /api/datasets`, `/api/datasets/{id}` | Dataset metadata (+ records) |
| `GET /api/panel?year=` | Joined country-year panel |
| `GET /api/hypotheses`, `/api/hypotheses/{id}/points` | Test results, scatter points |
| `GET /api/graph` | Nodes and weighted edges for the graph view |
