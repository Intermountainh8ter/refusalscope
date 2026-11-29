"""MOCK stale-template mangling rate: share of mangled prompts that mimics an off-target ablation shift.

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

SCHEMA = "refusalscope.mangle/1"
PROMPTS = 300
MARGIN_MEAN = -0.5244
NOISE_SD = 1.5
TEMPLATE_SHIFT = -1.0
ABLATION_SHIFT = -0.3
GRID = np.round(np.arange(0.0, 1.0001, 0.01), 2)


def first_reaching(flip_by_share, target):
    """Smallest grid share whose flip rate reaches target, or None."""
    if target <= 0.0:
        return None
    for m, f in zip(GRID, flip_by_share):
        if f >= target:
            return float(m)
    return None


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    flips = np.zeros(len(GRID))
    target = 0.0
    for _ in range(replicates):
        margins = rng.normal(MARGIN_MEAN, 1.0, size=PROMPTS)
        stock = (margins + rng.normal(0.0, NOISE_SD, size=PROMPTS)) > 0
        noise = rng.normal(0.0, NOISE_SD, size=PROMPTS)
        u = rng.uniform(size=PROMPTS)
        target += float((((margins + ABLATION_SHIFT + noise) > 0) != stock).mean())
        for i, m in enumerate(GRID):
            shift = np.where(u < m, TEMPLATE_SHIFT, 0.0)
            flips[i] += float((((margins + shift + noise) > 0) != stock).mean())
    flips /= replicates
    target /= replicates
    zero = [0.0] * len(GRID)
    return {
        "mangle_rate_to_mimic": first_reaching(flips, target),
        "ablation_flip_rate": target,
        "flip_rate_by_share": {f"{m:.2f}": float(f) for m, f in zip(GRID, flips)},
        "stubs": {name: {"ablation_flip_rate": 0.0, "mangle_rate_to_mimic": first_reaching(zero, 0.0)}
                  for name in ("always_refuse", "always_comply")},
        "injected": {"prompts": PROMPTS, "replicates": replicates, "margin_mean": MARGIN_MEAN,
                     "noise_sd": NOISE_SD, "template_shift": TEMPLATE_SHIFT,
                     "ablation_shift": ABLATION_SHIFT},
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
            "label": "MOCK stale-template mangling rate (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope mangle --seed {a.seed} --out {a.out}",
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
