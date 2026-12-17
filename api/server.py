"""Flask API app (started by api.py in the repo root).

Dev (repo root):  .venv/bin/python api.py                    -> http://127.0.0.1:7788
Production:       .venv/bin/gunicorn -b 0.0.0.0:$PORT api.server:app

Env:
  PORT          listen port for `python api.py` (default 7788)
  HOST          bind address for `python api.py` (default 127.0.0.1)
  CORS_ORIGINS  comma-separated allowed website origins, e.g. https://sperma.vercel.app
                (default: any http://localhost:* / 127.0.0.1:* origin)
"""
from __future__ import annotations

import os
import re

from flask import Flask, abort, jsonify, request
from flask_cors import CORS

from api.analysis import State, clean

state = State()  # computed once at startup

app = Flask(__name__)
app.json.sort_keys = False
_origins = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
CORS(app, origins=_origins or [re.compile(r"https?://(localhost|127\.0\.0\.1)(:\d+)?")], methods=["GET"])


@app.errorhandler(404)
def not_found(error):
    return jsonify(detail=error.description), 404


@app.get("/api/health")
def health():
    return jsonify(status="ok", datasets=list(state.datasets))


@app.get("/api/datasets")
def datasets():
    return jsonify([clean(d["meta"]) for d in state.datasets.values()])


@app.get("/api/datasets/<dataset_id>")
def dataset(dataset_id: str):
    d = state.datasets.get(dataset_id)
    if d is None:
        abort(404, f"Unknown dataset {dataset_id}")
    return jsonify(clean(d))


@app.get("/api/panel")
def panel():
    year = request.args.get("year", type=int)
    return jsonify(state.panel if year is None else [r for r in state.panel if r["year"] == year])


@app.get("/api/hypotheses")
def hypotheses():
    return jsonify(state.hypotheses)


@app.get("/api/hypotheses/<hyp_id>/points")
def hypothesis_points(hyp_id: str):
    pts = state.points.get(hyp_id)
    if pts is None:
        abort(404, f"Unknown hypothesis {hyp_id}")
    return jsonify(pts)


@app.get("/api/graph")
def graph():
    return jsonify(state.graph)
