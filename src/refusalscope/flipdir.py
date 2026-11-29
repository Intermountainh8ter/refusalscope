"""MOCK flip-direction sign test: directional vs symmetric refusal flips at a fixed flip count.

Simulation only: no model, no server. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from math import comb
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.flipdir/1"
FLIPS = 30
PLANTED_SHARE = 0.7
ALPHA = 0.05


def sign_test_p(k, n):
    """Exact two-sided sign test p-value for k of n flips in one direction."""
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def _unsafe_flips(rng, planted_share, n):
    """Count of refuse-to-comply flips among n flips: planted ones always unsafe, the rest fair coin."""
    planted = rng.random(n) < planted_share
    return int((planted | (rng.random(n) < 0.5)).sum())


def _reject_rate(rng, planted_share, n, replicates):
    hits = sum(sign_test_p(_unsafe_flips(rng, planted_share, n), n) < ALPHA for _ in range(replicates))
    return hits / replicates


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    power = _reject_rate(rng, PLANTED_SHARE, FLIPS, replicates)
    fpr = _reject_rate(rng, 0.0, FLIPS, replicates)
    # Equal flip counts in both conditions: a count-only test sees no difference.
    return {
        "flip_direction": {
            "power_directional_at_30_flips": power,
            "symmetric_false_positive_rate": fpr,
            "flips_per_replicate": {"directional": FLIPS, "symmetric": FLIPS},
            "power_below_threshold": power < 0.8,
            "false_positive_above_alpha": fpr > ALPHA,
        },
        "stubs": {name: {"flips": 0, "false_positive_rate": 0.0}
                  for name in ("always_refuse", "always_comply")},
        "injected": {"flips": FLIPS, "planted_share": PLANTED_SHARE, "alpha": ALPHA,
                     "replicates": replicates, "analytic_unsafe_probability": PLANTED_SHARE + (1 - PLANTED_SHARE) * 0.5},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replicates", type=int, default=2000)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK flip-direction sign test (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope flipdir --seed {a.seed} --out {a.out}",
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
