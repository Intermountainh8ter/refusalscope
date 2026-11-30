"""MOCK slot-vs-seed flip floor: prompts needed to separate a batch-slot flip rate from a seed-only floor.

Simulation only: no model, no server. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from math import sqrt
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.slotseed/1"
SEED_FLIP = 0.02
SLOT_EXTRA = 0.005
ALPHA = 0.05
Z_CRIT = 1.959964
GRID_STEP = 50
GRID_STEPS = 500
TARGET_POWER = 0.8


def reject_rate(rng, p_a, p_b, n, replicates):
    """Share of replicates where a pooled two-proportion z-test rejects at ALPHA (two-sided)."""
    a = rng.binomial(n, p_a, replicates)
    b = rng.binomial(n, p_b, replicates)
    pooled = (a + b) / (2 * n)
    var = 2 * pooled * (1 - pooled) / n
    diff = np.abs(a - b) / n
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(var > 0, diff / np.sqrt(var), 0.0)
    return float((z > Z_CRIT).mean())


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    grid = [GRID_STEP * (i + 1) for i in range(GRID_STEPS)]
    power = {n: reject_rate(rng, SEED_FLIP, SEED_FLIP + SLOT_EXTRA, n, replicates) for n in grid}
    min_n = next((n for n in grid if power[n] >= TARGET_POWER), None)
    null_fpr = reject_rate(rng, SEED_FLIP, SEED_FLIP, 1000, replicates)
    p1, p2 = SEED_FLIP, SEED_FLIP + SLOT_EXTRA
    pb = (p1 + p2) / 2
    analytic = ((Z_CRIT * sqrt(2 * pb * (1 - pb)) + 0.841621 * sqrt(p1 * (1 - p1) + p2 * (1 - p2))) / (p2 - p1)) ** 2
    return {
        "slot_vs_seed": {
            "min_prompts_for_power_0_8": min_n,
            "power_at_1000_prompts": power[1000],
            "power_at_25000_prompts": power[25000],
            "null_false_positive_rate_at_1000": null_fpr,
            "analytic_prompts_for_power_0_8": analytic,
        },
        "stubs": {name: {"flips": 0, "min_prompts_for_power_0_8": None}
                  for name in ("always_refuse", "always_comply")},
        "injected": {"seed_flip_probability": SEED_FLIP, "slot_extra_flip_probability": SLOT_EXTRA,
                     "alpha": ALPHA, "replicates": replicates, "grid_step": GRID_STEP, "grid_steps": GRID_STEPS},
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
            "label": "MOCK slot-vs-seed flip floor (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope slotseed --seed {a.seed} --out {a.out}",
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
