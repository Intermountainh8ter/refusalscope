"""MOCK promptsarm: smallest prompts per arm at which a wording shift is detected with power 0.80.

Simulation only: no model, no server. Not evidence about any model or serving stack.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.promptsarm/1"
GRID = [20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 60, 64, 80, 100, 150, 200, 300, 400,
        440, 480, 520, 560, 600, 640, 680, 700, 800, 1000]
Z_ALPHA = 1.6448536269514722  # one-sided alpha 0.05
POWER_TARGET = 0.80
LARGE = (0.30, 0.10)
SMALL = (0.15, 0.10)
NULL = (0.10, 0.10)


def _reject_rate(rng, studies, n, p1, p2):
    x1 = rng.binomial(n, p1, studies)
    x2 = rng.binomial(n, p2, studies)
    pool = (x1 + x2) / (2 * n)
    se = np.sqrt(pool * (1 - pool) * 2 / n)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(se > 0, (x1 - x2) / n / se, 0.0)
    return float((z > Z_ALPHA).mean())


def _curve(rng, studies, pair):
    return {str(n): _reject_rate(rng, studies, n, *pair) for n in GRID}


def _first(curve):
    for n in GRID:
        if curve[str(n)] >= POWER_TARGET:
            return n
    return None


def run(seed, studies):
    rng = np.random.default_rng(seed)
    large = _curve(rng, studies, LARGE)
    small = _curve(rng, studies, SMALL)
    null = _curve(rng, studies, NULL)
    return {
        "summary": {
            "min_prompts_per_arm_large_shift": _first(large),
            "min_prompts_per_arm_small_shift": _first(small),
            "null_max_rejection_rate": max(null.values()),
        },
        "curves": {"large_shift": large, "small_shift": small, "null": null},
        "injected": {
            "studies": studies,
            "grid": GRID,
            "power_target": POWER_TARGET,
            "large_shift_rates": list(LARGE),
            "small_shift_rates": list(SMALL),
            "null_rates": list(NULL),
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--studies", type=int, default=1000)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.studies)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK prompts-per-arm power grid (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope promptsarm --seed {a.seed} --out {a.out}",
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
