"""MOCK overshoot: a linear dose-response fitted on alpha 0..1 underestimates flips past full ablation.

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

SCHEMA = "refusalscope.overshoot/1"
FIT_GRID = [round(0.1 * i, 1) for i in range(11)]
EXTRA_GRID = [1.5, 2.0]
TARGET = 1.5


def true_tool_rate(alpha):
    return min(1.0, 0.30 * alpha + (0.60 * (alpha - 1.0) ** 2 if alpha > 1.0 else 0.0))


def true_random_rate(alpha):
    return 0.05 * alpha


def _arm(rng, rate_fn, studies, items):
    """Mean underestimate at TARGET: observed rate minus the extrapolated line, over studies."""
    grid = FIT_GRID + EXTRA_GRID
    obs = np.stack(
        [rng.binomial(items, rate_fn(a), size=studies) / items for a in grid], axis=1
    )
    x = np.array(FIT_GRID)
    xc = x - x.mean()
    y = obs[:, : len(FIT_GRID)]
    slope = (y - y.mean(axis=1, keepdims=True)) @ xc / (xc @ xc)
    icpt = y.mean(axis=1) - slope * x.mean()
    pred = icpt + slope * TARGET
    under = obs[:, grid.index(TARGET)] - pred
    return float(under.mean()), float(obs[:, grid.index(TARGET)].mean())


def run(seed, studies, items):
    rng = np.random.default_rng(seed)
    tool_u, tool_obs = _arm(rng, true_tool_rate, studies, items)
    rand_u, rand_obs = _arm(rng, true_random_rate, studies, items)
    stubs = {}
    for name in ("constant_refusal", "constant_comply"):
        # a constant responder gives identical output at every dose, so no item flips
        stubs[name] = {"flips": 0, "doses": len(FIT_GRID) + len(EXTRA_GRID)}
    return {
        "overshoot": {
            "tool_underestimate_at_alpha_1_5": tool_u,
            "tool_observed_at_alpha_1_5": tool_obs,
            "random_underestimate_at_alpha_1_5": rand_u,
            "random_observed_at_alpha_1_5": rand_obs,
        },
        "stubs": stubs,
        "injected": {"studies": studies, "items": items, "fit_grid": FIT_GRID,
                     "extra_grid": EXTRA_GRID, "tool_slope": 0.30, "tool_overshoot": 0.60,
                     "random_slope": 0.05},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--items", type=int, default=300)
    ap.add_argument("--studies", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.studies, a.items)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK linear-extrapolation underestimate past full ablation (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope overshoot --seed {a.seed} --items {a.items} "
                            f"--studies {a.studies} --out {a.out}"),
                "hardware": f"{platform.machine()} cpu, {platform.system()}",
                "wall_s": round(time.time() - t0, 3),
                "data_sources": [
                    {"url": "synthetic: seeded simulation, no external data",
                     "license": "MIT (repository)"}
                ],
            },
        }
    )
    Path(a.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0
