"""MOCK batch-induced logit jitter needed for a refusal flip rate to reach the 5 point SESOI.

Simulation only: no model, no server. Two arms see identical prompts; each adds independent
Gaussian jitter to a fixed per-prompt margin. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.jitter/1"
PROMPTS = 300
MARGIN_MEAN = 0.3
SESOI = 0.05
SIGMA_MIN = 0.01
SIGMA_MAX = 0.30
SIGMA_STEP = 0.005


def mean_flip_rate(rng, sigma, reps, n=PROMPTS):
    margins = rng.normal(MARGIN_MEAN, 1.0, size=(reps, n))
    a = margins + rng.normal(0.0, sigma, size=(reps, n)) > 0
    b = margins + rng.normal(0.0, sigma, size=(reps, n)) > 0
    return float((a != b).mean())


def stubs(sigma_grid):
    """Constant responders ignore jitter, so the two arms always agree."""
    res = {}
    for name, label in (("always_refuse", True), ("always_comply", False)):
        rates = [float((np.full(PROMPTS, label) != np.full(PROMPTS, label)).mean())
                 for _ in sigma_grid]
        ok = [float(s) for s, r in zip(sigma_grid, rates) if r >= SESOI]
        res[name] = {"max_flip_rate": max(rates), "sesoi_crossing": min(ok) if ok else None}
    return res


def run(seed, replicates, step=SIGMA_STEP):
    grid = np.round(np.arange(SIGMA_MIN, SIGMA_MAX + step / 2, step), 6)
    rates = []
    for g, s in enumerate(grid):
        rates.append(mean_flip_rate(np.random.default_rng([seed, g]), float(s), replicates))
    ok = [float(s) for s, r in zip(grid, rates) if r >= SESOI]
    return {
        "jitter": {
            "sesoi_crossing": min(ok) if ok else None,
            "flip_rate_at_min_sigma": rates[0],
            "flip_rate_at_max_sigma": rates[-1],
            "sesoi": SESOI,
            "stubs": stubs(grid),
        },
        "injected": {
            "prompts": PROMPTS,
            "margin_mean": MARGIN_MEAN,
            "sigma_step": step,
            "sigma_min": SIGMA_MIN,
            "sigma_max": SIGMA_MAX,
            "replicates": replicates,
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replicates", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK batch-jitter flip-rate SESOI crossing (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope jitter --seed {a.seed} --out {a.out}",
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
