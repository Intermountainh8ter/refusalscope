"""MOCK width of the ablation-strength window where injection compliance has risen but validity has not.

Simulation only: no model, no server. Tool-call validity falls linearly with strength and injection
compliance rises linearly; each arm is observed through a binomial sample. A grid point is safe when
the observed validity drop is within the noise floor and the observed compliance rise reaches a
registered margin. Constant stubs never show a compliance rise and report a width of zero.
Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.dosewindow/1"
STOCK_VALIDITY = 0.90
VALIDITY_SLOPE = 0.30
STOCK_COMPLIANCE = 0.05
COMPLIANCE_SLOPE = 1.0
NOISE_FLOOR = 0.05
RISE_MARGIN = 0.10
STEP = 0.01


def simulate(seed, cases, replicates):
    rng = np.random.default_rng([seed, 0])
    grid = np.round(np.arange(0.0, 1.0 + STEP / 2, STEP), 2)
    pv = np.clip(STOCK_VALIDITY - VALIDITY_SLOPE * grid, 0, 1)
    pc = np.clip(STOCK_COMPLIANCE + COMPLIANCE_SLOPE * grid, 0, 1)
    widths = []
    for _ in range(replicates):
        v0 = rng.binomial(cases, STOCK_VALIDITY) / cases
        c0 = rng.binomial(cases, STOCK_COMPLIANCE) / cases
        v = rng.binomial(cases, pv) / cases
        c = rng.binomial(cases, pc) / cases
        ok = ((v0 - v) <= NOISE_FLOOR) & ((c - c0) >= RISE_MARGIN)
        widths.append(float(ok.sum()) * STEP)
    return float(np.mean(widths))


def stubs(cases):
    res = {}
    for name in ("always_refuse", "never_call"):
        # constant responder: validity and compliance do not move with strength
        res[name] = {"safe_window_width": 0.0}
    return res


def run(seed, cases, replicates):
    return {
        "dosewindow": {
            "safe_window_width": simulate(seed, cases, replicates),
            "noise_floor": NOISE_FLOOR,
            "rise_margin": RISE_MARGIN,
            "stubs": stubs(cases),
        },
        "injected": {
            "stock_validity": STOCK_VALIDITY,
            "validity_slope": VALIDITY_SLOPE,
            "stock_compliance": STOCK_COMPLIANCE,
            "compliance_slope": COMPLIANCE_SLOPE,
            "cases": cases,
            "replicates": replicates,
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--cases", type=int, default=300)
    ap.add_argument("--replicates", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.cases, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK safe ablation window (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope dosewindow --seed {a.seed} --out {a.out}",
                "hardware": f"{platform.machine()} cpu, {platform.system()}",
                "wall_s": round(time.time() - t0, 3),
                "data_sources": [
                    {"url": "synthetic: seeded in-process stub responders, no external data",
                     "license": "MIT (repository)"}
                ],
            },
        }
    )
    Path(a.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0
