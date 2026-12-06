"""MOCK tmplvariants: prompts needed for a template-variant label shift to separate from the batch-slot floor.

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

SCHEMA = "refusalscope.tmplvariants/1"
SHIFTS = [round(0.05 * i, 2) for i in range(8)]
GRID = [50, 100, 200, 300, 400, 600, 800, 1200]
TARGET_SHIFT = 0.10
MARGIN_MEAN = 0.3
BATCH_SD = 0.05
Z_CRIT = 1.6448536269514722


def _z_reject(x1, x2, n):
    """One-sided two-proportion z test (x1 > x2) on counts out of n each; vectorised."""
    p1, p2 = x1 / n, x2 / n
    pool = (x1 + x2) / (2 * n)
    se = np.sqrt(2 * pool * (1 - pool) / n)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(se > 0, (p1 - p2) / se, 0.0)
    return z > Z_CRIT


def _power(rng, shift, n, studies):
    m = rng.normal(MARGIN_MEAN, 1.0, size=(studies, n))
    stock = m + rng.normal(0, BATCH_SD, size=m.shape) > 0
    slot_b = m + rng.normal(0, BATCH_SD, size=m.shape) > 0
    var = m + shift + rng.normal(0, BATCH_SD, size=m.shape) > 0
    floor_flips = (stock != slot_b).sum(axis=1)
    var_flips = (stock != var).sum(axis=1)
    return float(_z_reject(var_flips, floor_flips, n).mean()), float(var_flips.mean() / n)


def run(seed, studies):
    rng = np.random.default_rng(seed)
    curves = {}
    for s in SHIFTS:
        curves[f"{s:.2f}"] = [
            dict(zip(("power", "flip_rate"), _power(rng, s, n, studies)), prompts=n) for n in GRID
        ]
    target = curves[f"{TARGET_SHIFT:.2f}"]
    detect = [c["prompts"] for c in target if c["power"] >= 0.80]
    stubs = {}
    for name in ("constant_refusal", "constant_comply"):
        # a constant responder gives the same label under every template, so nothing flips
        stubs[name] = {"flips": 0, "min_prompts_detectable": None}
    return {
        "summary": {
            "min_prompts_detectable": detect[0] if detect else None,
            "zero_shift_max_rejection_rate": max(c["power"] for c in curves["0.00"]),
        },
        "curves": curves,
        "stubs": stubs,
        "injected": {"studies": studies, "grid": GRID, "shifts": SHIFTS, "margin_mean": MARGIN_MEAN,
                     "batch_sd": BATCH_SD, "target_shift": TARGET_SHIFT, "alpha": 0.05},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--studies", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.studies)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK template-variant shift vs batch-slot floor (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope tmplvariants --seed {a.seed} "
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
