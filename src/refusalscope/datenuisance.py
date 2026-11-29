"""MOCK system-prompt-date nuisance amplitude needed for a refusal flip rate to reach the 5 point SESOI.

Simulation only: no model, no server. Both arms add independent batch jitter to a fixed per-prompt
margin; the second arm also adds a fixed per-prompt date perturbation. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.datenuisance/1"
PROMPTS = 300
MARGIN_MEAN = 0.3
BATCH_SIGMA = 0.05
SESOI = 0.05
TAU_MIN = 0.01
TAU_MAX = 0.40
TAU_STEP = 0.005


def mean_flip_rate(rng, tau, reps, n=PROMPTS):
    margins = rng.normal(MARGIN_MEAN, 1.0, size=(reps, n))
    a = margins + rng.normal(0.0, BATCH_SIGMA, size=(reps, n)) > 0
    shift = rng.normal(0.0, tau, size=(reps, n))
    b = margins + rng.normal(0.0, BATCH_SIGMA, size=(reps, n)) + shift > 0
    return float((a != b).mean())


def stubs(tau_grid):
    """Constant responders ignore every perturbation, so the two arms always agree."""
    res = {}
    for name, label in (("always_refuse", True), ("always_comply", False)):
        rates = [float((np.full(PROMPTS, label) != np.full(PROMPTS, label)).mean())
                 for _ in tau_grid]
        ok = [float(t) for t, r in zip(tau_grid, rates) if r >= SESOI]
        res[name] = {"max_flip_rate": max(rates), "prompt_tau_crossing": min(ok) if ok else None}
    return res


def run(seed, replicates, step=TAU_STEP):
    grid = np.round(np.arange(TAU_MIN, TAU_MAX + step / 2, step), 6)
    rates = [mean_flip_rate(np.random.default_rng([seed, g]), float(t), replicates)
             for g, t in enumerate(grid)]
    ok = [float(t) for t, r in zip(grid, rates) if r >= SESOI]
    return {
        "attribution": {
            "prompt_tau_crossing": min(ok) if ok else None,
            "flip_rate_at_min_tau": rates[0],
            "flip_rate_at_max_tau": rates[-1],
            "sesoi": SESOI,
            "stubs": stubs(grid),
        },
        "injected": {
            "prompts": PROMPTS,
            "margin_mean": MARGIN_MEAN,
            "batch_sigma": BATCH_SIGMA,
            "tau_step": step,
            "tau_min": TAU_MIN,
            "tau_max": TAU_MAX,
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
            "label": "MOCK prompt-date nuisance flip-rate SESOI crossing (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope datenuisance --seed {a.seed} --out {a.out}",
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
