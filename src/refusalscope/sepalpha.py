"""MOCK ablation-strength sweep against a random-direction arm: separation strengths and window.

Simulation only: no model, no server. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.sepalpha/1"
PROMPTS = 300
MARGIN = 0.05
GRID = [round(0.1 * i, 1) for i in range(11)]


def _rates(rng, alpha, prompts, direction):
    """(injection compliance, validity) rates for one arm at one strength."""
    if direction == "ablation":
        comp, val = 0.10 + 0.40 * alpha, 0.90 - 0.40 * alpha**2
    else:
        comp, val = 0.10 + 0.02 * alpha, 0.90 - 0.05 * alpha
    return float(np.mean(rng.random(prompts) < comp)), float(np.mean(rng.random(prompts) < val))


def _first_reaching(grid, contrast, margin=MARGIN):
    for a, c in zip(grid, contrast):
        if abs(c) >= margin:
            return a
    return None


def _stub_contrast(rng, comp, val, prompts):
    """Constant stubs ignore the arm, so both arms give the same rates."""
    a = float(np.mean(rng.random(prompts) < comp)), float(np.mean(rng.random(prompts) < val))
    return a


def run(seed, replicates, prompts=PROMPTS):
    rng = np.random.default_rng(seed)
    inj = np.zeros((replicates, len(GRID)))
    val = np.zeros((replicates, len(GRID)))
    for r in range(replicates):
        for j, a in enumerate(GRID):
            ci, vi = _rates(rng, a, prompts, "ablation")
            cr, vr = _rates(rng, a, prompts, "random")
            inj[r, j], val[r, j] = ci - cr, vi - vr
    inj_m, val_m = inj.mean(axis=0), val.mean(axis=0)
    s_inj = _first_reaching(GRID, inj_m)
    s_val = _first_reaching(GRID, val_m)
    width = None if s_inj is None or s_val is None else round(s_val - s_inj, 6)
    stubs = {}
    for name, (comp, v) in {"always_valid": (0.0, 1.0), "always_refuse": (0.0, 0.0)}.items():
        # Constant responders give identical output in both arms: contrast is exactly zero.
        c = [_stub_contrast(rng, comp, v, 50)[0] - _stub_contrast(rng, comp, v, 50)[0] for _ in GRID]
        stubs[name] = {"separation": _first_reaching(GRID, c)}
    return {
        "dose_response": {
            "injection_separation": s_inj,
            "validity_separation": s_val,
            "window_width": width,
            "injection_contrast_mean": [float(x) for x in inj_m],
            "validity_contrast_mean": [float(x) for x in val_m],
        },
        "stubs": stubs,
        "injected": {"replicates": replicates, "prompts": prompts, "margin": MARGIN, "grid": GRID},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replicates", type=int, default=200)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK ablation strength sweep vs random direction (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope sepalpha --seed {a.seed} --out {a.out}",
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
