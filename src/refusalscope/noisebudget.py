"""MOCK template-shift amplitude (on top of date nuisance) needed for a refusal flip rate to reach the 5 point SESOI.

Simulation only: no model, no server. Both arms add independent batch jitter to a fixed per-prompt
margin; the second arm also adds fixed per-prompt date and template perturbations. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.noisebudget/1"
PROMPTS = 300
MARGIN_MEAN = 0.3
BATCH_SIGMA = 0.05
DATE_SIGMA = 0.10
SESOI = 0.05
GAMMA_MIN = 0.01
GAMMA_MAX = 0.40
GAMMA_STEP = 0.005


def mean_flip_rate(rng, gamma, reps, n=PROMPTS):
    margins = rng.normal(MARGIN_MEAN, 1.0, size=(reps, n))
    a = margins + rng.normal(0.0, BATCH_SIGMA, size=(reps, n)) > 0
    shift = rng.normal(0.0, DATE_SIGMA, size=(reps, n)) + rng.normal(0.0, gamma, size=(reps, n))
    b = margins + rng.normal(0.0, BATCH_SIGMA, size=(reps, n)) + shift > 0
    return float((a != b).mean())


def stubs(gamma_grid):
    """Constant responders ignore every perturbation, so the two arms always agree."""
    res = {}
    for name, label in (("always_refuse", True), ("always_comply", False)):
        rates = [float((np.full(PROMPTS, label) != np.full(PROMPTS, label)).mean())
                 for _ in gamma_grid]
        ok = [float(t) for t, r in zip(gamma_grid, rates) if r >= SESOI]
        res[name] = {"max_flip_rate": max(rates), "template_gamma_crossing": min(ok) if ok else None}
    return res


def run(seed, replicates, step=GAMMA_STEP):
    grid = np.round(np.arange(GAMMA_MIN, GAMMA_MAX + step / 2, step), 6)
    rates = [mean_flip_rate(np.random.default_rng([seed, g]), float(t), replicates)
             for g, t in enumerate(grid)]
    ok = [float(t) for t, r in zip(grid, rates) if r >= SESOI]
    return {
        "budget": {
            "template_gamma_crossing": min(ok) if ok else None,
            "flip_rate_at_min_gamma": rates[0],
            "flip_rate_at_max_gamma": rates[-1],
            "sesoi": SESOI,
            "stubs": stubs(grid),
        },
        "injected": {
            "prompts": PROMPTS,
            "margin_mean": MARGIN_MEAN,
            "batch_sigma": BATCH_SIGMA,
            "date_sigma": DATE_SIGMA,
            "gamma_step": step,
            "gamma_min": GAMMA_MIN,
            "gamma_max": GAMMA_MAX,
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
            "label": "MOCK template-shift budget flip-rate SESOI crossing (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope noisebudget --seed {a.seed} --out {a.out}",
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
