"""Merge the five processed datasets and test hypotheses H1–H5.

Cross-section rule: for every hypothesis and every country we use the most
recent year >= 2000 in which all variables of that hypothesis are present.
One point per country keeps observations independent-ish and comparable.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATASETS_DIR = ROOT / "datasets"
MIN_YEAR = 2000

PANEL_KEYS = [
    "co2_per_capita", "energy_per_capita", "renewables_share_energy", "renewables_share_elec",
    "gdp_per_capita", "life_expectancy", "poverty_rate", "gini",
]

# indicator node id -> (dataset id, record key, label)
INDICATOR_NODES = {
    "co2": ("d1", "co2_per_capita", "CO₂ per capita"),
    "energy": ("d2", "energy_per_capita", "Energy use per capita"),
    "renewables": ("d2", "renewables_share_elec", "Renewables share of electricity"),
    "gdp": ("d3", "gdp_per_capita", "GDP per capita"),
    "life_expectancy": ("d4", "life_expectancy", "Life expectancy"),
    "poverty": ("d5", "poverty_rate", "Poverty rate"),
}


def clean(v):
    """Recursively replace NaN/inf with None and numpy scalars with Python types."""
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [clean(x) for x in v]
    if isinstance(v, (np.bool_,)):
        return bool(v)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        f = float(v)
        return f if math.isfinite(f) else None
    return v


def load_datasets() -> dict[str, dict]:
    out = {}
    for f in sorted(DATASETS_DIR.glob("*/processed.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        out[data["meta"]["id"]] = data
    return dict(sorted(out.items()))


def build_panel(datasets: dict[str, dict]) -> list[dict]:
    names: dict[str, str] = {}
    for did in ("d4", "d3"):  # d3 wins
        names.update((datasets.get(did, {}).get("meta", {}) or {}).get("countries", {}) or {})
    regions = (datasets.get("d3", {}).get("meta", {}) or {}).get("regions", {}) or {}
    rows: dict[tuple[str, int], dict] = {}
    for d in datasets.values():
        keys = [i["key"] for i in d["meta"]["indicators"]]
        for rec in d["records"]:
            k = (rec["iso3"], int(rec["year"]))
            row = rows.get(k)
            if row is None:
                row = {"iso3": k[0], "name": names.get(k[0], k[0]), "region": regions.get(k[0]),
                       "year": k[1], **{p: None for p in PANEL_KEYS}}
                rows[k] = row
            for key in keys:
                if key in row and rec.get(key) is not None:
                    row[key] = clean(rec[key])
    return [rows[k] for k in sorted(rows)]


def cross_section(panel: list[dict], keys: list[str]) -> list[dict]:
    latest: dict[str, dict] = {}
    for row in panel:
        if row["year"] < MIN_YEAR:
            continue
        vals = [row[k] for k in keys]
        if any(v is None for v in vals):
            continue
        if any(k in LOG_KEYS and v <= 0 for k, v in zip(keys, vals)):
            continue
        prev = latest.get(row["iso3"])
        if prev is None or row["year"] > prev["year"]:
            latest[row["iso3"]] = row
    return [latest[k] for k in sorted(latest)]


LOG_KEYS = {"gdp_per_capita", "energy_per_capita", "co2_per_capita"}


def _ols(X: np.ndarray, y: np.ndarray):
    """OLS with intercept already in X. Returns coef, se, p, r2."""
    n, k = X.shape
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    dof = n - k
    sigma2 = resid @ resid / dof
    cov = sigma2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    t = coef / se
    p = 2 * stats.t.sf(np.abs(t), dof)
    r2 = 1 - (resid @ resid) / ((y - y.mean()) @ (y - y.mean()))
    return coef, se, p, r2


SPECS = [
    dict(id="H1", source="gdp", target="life_expectancy", expected_sign="+",
         title="Richer countries live longer (Preston curve)",
         claim="Higher GDP per capita goes with higher life expectancy, with diminishing gains.",
         x="gdp_per_capita", y="life_expectancy", x_log=True, y_log=False,
         x_label="GDP per capita (int.-$, 2021 PPP, log scale)", y_label="Life expectancy at birth (years)",
         method="Pearson correlation and OLS of life expectancy on ln(GDP per capita); one point per country (latest year ≥ 2000 with both values)."),
    dict(id="H2", source="gdp", target="energy", expected_sign="+",
         title="Income raises energy use",
         claim="Richer countries use more energy per person.",
         x="gdp_per_capita", y="energy_per_capita", x_log=True, y_log=True,
         x_label="GDP per capita (int.-$, 2021 PPP, log scale)", y_label="Primary energy per capita (kWh, log scale)",
         method="Log-log OLS: ln(energy per capita) on ln(GDP per capita); slope = income elasticity of energy use."),
    dict(id="H3", source="gdp", target="co2", expected_sign="+ then −",
         title="Environmental Kuznets curve for CO₂",
         claim="CO₂ emissions per person rise with income and then level off or fall at high incomes.",
         x="gdp_per_capita", y="co2_per_capita", x_log=True, y_log=True,
         x_label="GDP per capita (int.-$, 2021 PPP, log scale)", y_label="CO₂ per capita (t, log scale)",
         method="OLS ln(CO₂) = a + b·ln(GDP) + c·ln(GDP)²; r from the linear fit, R² from the quadratic fit, p and beta for the quadratic term c; supported if c < 0 and p < 0.05."),
    dict(id="H4", source="energy", target="co2", expected_sign="+",
         title="More energy use, more emissions",
         claim="Countries that use more energy per person emit more CO₂ per person.",
         x="energy_per_capita", y="co2_per_capita", x_log=True, y_log=True,
         x_label="Primary energy per capita (kWh, log scale)", y_label="CO₂ per capita (t, log scale)",
         method="Log-log OLS: ln(CO₂ per capita) on ln(energy per capita); Pearson r."),
    dict(id="H4b", source="renewables", target="co2", expected_sign="−",
         title="A cleaner grid weakens the energy→CO₂ link",
         claim="A higher renewables share of electricity weakens how strongly energy use drives CO₂ per person (moderation).",
         x="renewables_share_elec", y="co2_per_capita", x_log=False, y_log=True,
         x_label="Renewables share of electricity (%)", y_label="CO₂ per capita (t, log scale)",
         method="OLS ln(CO₂) = a + b·ln(EN) + c·REN + d·ln(EN)·REN (REN = renewables share of electricity; z = REN). Supported (moderation) if the interaction d < 0 with p < 0.05. Reported r and p are the partial correlation of REN with ln(CO₂) controlling for ln(EN) (the main effect, also the graph edge weight); beta = c; R² of the full model; interaction estimate and p are given in the verdict."),
    dict(id="H5", source="poverty", target="life_expectancy", expected_sign="−",
         title="Poverty shortens lives",
         claim="Countries with a higher share of people in extreme poverty have lower life expectancy.",
         x="poverty_rate", y="life_expectancy", x_log=False, y_log=False,
         x_label="Population below $3.00/day (%)", y_label="Life expectancy at birth (years)",
         method="Pearson correlation and OLS of life expectancy on poverty rate (latest year ≥ 2000 with both values)."),
]


def _test(spec: dict, panel: list[dict]):
    hid = spec["id"]
    keys = [spec["x"], spec["y"]] + (["energy_per_capita"] if hid == "H4b" else [])
    rows = cross_section(panel, keys)
    pts = [{"iso3": r["iso3"], "name": r["name"], "region": r["region"], "year": r["year"],
            "x": r[spec["x"]], "y": r[spec["y"]],
            **({"z": r["renewables_share_elec"]} if hid == "H4b" else {})} for r in rows]
    n = len(rows)
    res = dict(n=n, r=None, r2=None, p=None, beta=None, supported=False)
    extra = ""
    if n >= 5:
        x = np.array([p["x"] for p in pts], float)
        y = np.array([p["y"] for p in pts], float)
        lx = np.log(x) if spec["x_log"] else x
        ly = np.log(y) if spec["y_log"] else y
        one = np.ones(n)
        if hid == "H3":
            r, _ = stats.pearsonr(lx, ly)
            coef, _, pv, r2 = _ols(np.column_stack([one, lx, lx ** 2]), ly)
            c = coef[2]
            res.update(r=r, r2=r2, p=pv[2], beta=c, supported=bool(c < 0 and pv[2] < 0.05))
            if c < 0:
                tp = math.exp(-coef[1] / (2 * c))
                res["_tp_outside"] = bool(tp > x.max())
                extra = (f" Fitted turning point at about ${tp:,.0f} GDP per capita"
                         + (f", above the highest observed (${x.max():,.0f}): emissions flatten but no actual decline is observed."
                            if res["_tp_outside"] else "."))
        elif hid == "H4b":
            le = np.log(np.array([r["energy_per_capita"] for r in rows], float))
            coef, _, pv, r2 = _ols(np.column_stack([one, le, x, le * x]), ly)
            # partial correlation of REN with ln(CO2) controlling for ln(EN)
            Z = np.column_stack([one, le])
            ex = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]
            ey = ly - Z @ np.linalg.lstsq(Z, ly, rcond=None)[0]
            pr = float(np.corrcoef(ex, ey)[0, 1])
            dof = n - 3
            t = pr * math.sqrt(dof / max(1e-12, 1 - pr ** 2))
            pp = 2 * stats.t.sf(abs(t), dof)
            inter_ok = bool(coef[3] < 0 and pv[3] < 0.05)
            main_ok = bool(pr < 0 and pp < 0.05)
            res.update(r=pr, r2=r2, p=pp, beta=coef[2], supported=inter_ok)
            pstr = "p < 0.001" if pp < 0.001 else f"p {pp:.2g}"
            if inter_ok:
                res["_verdict"] = (f"Supported (moderation): interaction ln(EN)×REN = {coef[3]:.4f}, p {pv[3]:.2g}; "
                                   f"partial r {pr:.2f}, {pstr}, n = {n}.")
            else:
                res["_verdict"] = ((("Not supported (moderation) — partial: renewables lower CO₂ at any energy level"
                                     if main_ok else "Not supported (moderation): no clear renewables effect on CO₂ either")
                                    + f" (partial r {pr:.2f}, p {pp:.2g}), but don't weaken the energy→CO₂ slope"
                                    f" (interaction p {pv[3]:.2f}). n = {n}, R² = {r2:.2f}."))
            res["_plain"] = (
                "A cleaner electricity grid weakens how strongly energy use drives emissions." if inter_ok else
                "Countries with more renewable electricity emit less CO₂ at every level of energy use, but renewables do not measurably weaken how strongly energy use drives emissions."
                if main_ok else "The data show no clear effect of renewable electricity on CO₂ once energy use is accounted for.")
        else:
            r, _ = stats.pearsonr(lx, ly)
            coef, _, pv, r2 = _ols(np.column_stack([one, lx]), ly)
            sign_ok = (coef[1] > 0) if spec["expected_sign"] == "+" else (coef[1] < 0)
            res.update(r=r, r2=r2, p=pv[1], beta=coef[1], supported=bool(sign_ok and pv[1] < 0.05))
    return res, pts, extra


def _summaries(spec, res, extra):
    if res["r"] is None:
        return "Not enough data to test.", "There were too few countries with data to test this."
    pstr = "p < 0.001" if res["p"] < 0.001 else f"p = {res['p']:.3f}"
    verdict = res.get("_verdict") or (f"{'Supported' if res['supported'] else 'Not supported'}: n = {res['n']}, "
                                      f"r = {res['r']:.2f}, R² = {res['r2']:.2f}, {pstr}.{extra}")
    strength = abs(res["r"])
    word = "strong" if strength >= 0.7 else "moderate" if strength >= 0.4 else "weak"
    plain = {
        "H1": f"Across {res['n']} countries, richer ones clearly tend to have longer lives ({word} link), though extra income adds fewer years at high incomes.",
        "H2": f"Across {res['n']} countries, richer ones use much more energy per person ({word} link).",
        "H3": (("Emissions per person rise with income and then flatten out among rich countries, but no country is rich enough to show an actual decline."
                if res.get("_tp_outside") else
                "Emissions per person rise with income and then flatten out or fall among the richest countries.")
               if res["supported"] else "Emissions per person keep rising with income; we see no clear turn-down among rich countries."),
        "H4": f"Countries that use more energy per person emit more CO₂ per person ({word} link).",
        "H4b": res.get("_plain", ""),
        "H5": f"Countries where more people live in extreme poverty tend to have shorter life expectancy ({word} link).",
    }[spec["id"]]
    if not res["supported"] and spec["id"] in ("H1", "H2", "H4", "H5"):
        plain = "The data do not show a clear link in the expected direction across countries."
    return verdict, plain


def run_hypotheses(panel):
    hyps, points = [], {}
    for spec in SPECS:
        res, pts, extra = _test(spec, panel)
        verdict, plain = _summaries(spec, res, extra)
        h = {k: spec[k] for k in ("id", "source", "target", "title", "claim", "expected_sign", "method",
                                  "x_label", "y_label", "x_log", "y_log")}
        h.update({k: v for k, v in res.items() if not k.startswith("_")})
        for k in ("r", "r2", "p"):
            if h[k] is None or not math.isfinite(float(h[k])):
                h[k] = 0.0 if k != "p" else 1.0
        h.update(verdict=verdict, plain_summary=plain)
        hyps.append(clean(h))
        points[spec["id"]] = clean(pts)
    return hyps, points


def build_graph(datasets, hyps):
    nodes = [{"id": "key", "kind": "key", "label": "Country × Year (ISO-3)",
              "description": "All datasets are joined on the ISO-3 country code and year."}]
    edges = []
    for did, d in datasets.items():
        m = d["meta"]
        nodes.append({"id": did, "kind": "dataset", "label": m["name"], "dataset_id": did,
                      "source_url": m.get("source_url"), "description": m.get("description")})
        edges.append({"id": f"join-{did}", "source": did, "target": "key", "kind": "join", "label": "iso3 × year"})
    supported_deg = {k: 0 for k in INDICATOR_NODES}
    abs_r = {k: 0.0 for k in INDICATOR_NODES}
    for h in hyps:
        if h["supported"]:
            for nid in (h["source"], h["target"]):
                supported_deg[nid] += 1
        for nid in (h["source"], h["target"]):
            abs_r[nid] += abs(h["r"])
        edges.append({"id": f"hyp-{h['id']}", "source": h["source"], "target": h["target"], "kind": "hypothesis",
                      "hypothesis": h["id"], "expected_sign": h["expected_sign"],
                      "label": f"{h['id']} {h['expected_sign']}", "weight": h["r"],
                      "supported": h["supported"], "plain_summary": h["plain_summary"]})
    for nid, (did, key, label) in INDICATOR_NODES.items():
        meta = datasets.get(did, {}).get("meta", {})
        ind = next((i for i in meta.get("indicators", []) if i["key"] == key), None)
        nodes.append({"id": nid, "kind": "indicator", "label": label, "dataset_id": did,
                      "source_url": meta.get("source_url"),
                      "description": (ind or {}).get("description"), "degree": supported_deg[nid]})
        edges.append({"id": f"provides-{did}-{nid}", "source": did, "target": nid, "kind": "provides",
                      "label": (ind or {}).get("unit") or key})
    central = max(INDICATOR_NODES, key=lambda k: (supported_deg[k], abs_r[k]))
    nodes = [{k: v for k, v in n.items() if v is not None} for n in nodes]
    return clean({"nodes": nodes, "edges": edges, "central_node": central})


class State:
    def __init__(self):
        self.datasets = load_datasets()
        self.panel = build_panel(self.datasets)
        self.hypotheses, self.points = run_hypotheses(self.panel)
        self.graph = build_graph(self.datasets, self.hypotheses)
