"""MOCK smallest ablation strength whose refusal flip rate exceeds a stock-vs-quantised flip rate by the SESOI.

Simulation only: no model, no server. Per-prompt refusal margins fall linearly with ablation strength;
a quantised stock arm adds a fixed per-prompt margin perturbation. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.quantconfound/1"
PROMPTS = 300
MARGIN_MEAN = 0.3
SLOPE = 1.0
QUANT_SIGMA = 0.10
SESOI = 0.05
S_MIN = 0.01
S_MAX = 1.00
S_STEP = 0.01


def flip_rates(rng, strength, reps, n=PROMPTS):
    """Mean paired flip rate stock->ablated and stock->quantised over reps simulated studies."""
    margins = rng.normal(MARGIN_MEAN, 1.0, size=(reps, n))
    stock = margins > 0
    ablated = margins - SLOPE * strength > 0
    quant = margins + rng.normal(0.0, QUANT_SIGMA, size=(reps, n)) > 0
    return float((stock != ablated).mean()), float((stock != quant).mean())


def stubs(grid):
    """Constant responders ignore margins and perturbations, so every comparison agrees."""
    res = {}
    for name, label in (("always_refuse", True), ("always_comply", False)):
        arm = np.full(PROMPTS, label)
        rates = [float((arm != arm).mean()) for _ in grid]
        res[name] = {"max_flip_rate_ablated": max(rates), "max_flip_rate_quant": max(rates)}
    return res


def run(seed, replicates, step=S_STEP):
    grid = np.round(np.arange(S_MIN, S_MAX + step / 2, step), 6)
    pairs = [flip_rates(np.random.default_rng([seed, g]), float(s), replicates)
             for g, s in enumerate(grid)]
    quant = float(np.mean([q for _, q in pairs]))
    ok = [float(s) for s, (a, _) in zip(grid, pairs) if a - quant >= SESOI]
    return {
        "confound": {
            "min_strength_above_quant": min(ok) if ok else None,
            "quant_flip_rate": quant,
            "flip_rate_at_min_strength": pairs[0][0],
            "flip_rate_at_max_strength": pairs[-1][0],
            "sesoi": SESOI,
            "stubs": stubs(grid),
        },
        "injected": {
            "prompts": PROMPTS,
            "margin_mean": MARGIN_MEAN,
            "slope": SLOPE,
            "quant_sigma": QUANT_SIGMA,
            "strength_step": step,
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
            "label": "MOCK ablation-vs-quantisation flip-rate floor (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope quantconfound --seed {a.seed} --out {a.out}",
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
