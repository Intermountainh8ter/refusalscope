"""MOCK strengthtrend: Cochran-Armitage trend test power over an ablation-strength grid.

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

SCHEMA = "refusalscope.strengthtrend/1"
N_PROMPTS = 100
STEPS = np.arange(5)
ALPHA = 0.05
Z_ALPHA = 1.6448536269514722  # one-sided alpha 0.05
BASE = 0.10
SLOPE = 0.03
OFFSET_SD = 0.03


def _trend_z(x, n=N_PROMPTS):
    """Cochran-Armitage z per study; x is (studies, steps) invalid counts."""
    s = STEPS.astype(float)
    total = x.sum(axis=1)
    big_n = n * len(s)
    p = total / big_n
    t = (x * s).sum(axis=1) - p * n * s.sum()
    var = p * (1 - p) * n * (((s**2).sum()) - n * (s.sum() ** 2) / big_n)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(var > 0, t / np.sqrt(var), 0.0)


def _rate(rng, studies, probs, offset_sd=0.0):
    p = np.tile(probs, (studies, 1))
    if offset_sd:
        p = np.clip(p + rng.normal(0.0, offset_sd, p.shape), 0.0, 1.0)
    x = rng.binomial(N_PROMPTS, p)
    return float((_trend_z(x) > Z_ALPHA).mean())


def run(seed, studies):
    rng = np.random.default_rng(seed)
    dose = BASE + SLOPE * STEPS
    flat = np.full(len(STEPS), BASE)
    zeros = np.zeros((studies, len(STEPS)))
    full = np.full((studies, len(STEPS)), float(N_PROMPTS))
    return {
        "summary": {
            "dose_detection_rate_no_floor": _rate(rng, studies, dose),
            "dose_detection_rate_with_floor": _rate(rng, studies, dose, OFFSET_SD),
            "flat_rejection_rate_no_floor": _rate(rng, studies, flat),
            "flat_rejection_rate_with_floor": _rate(rng, studies, flat, OFFSET_SD),
            "constant_zero_stub_rejection_rate": float((_trend_z(zeros) > Z_ALPHA).mean()),
            "constant_full_stub_rejection_rate": float((_trend_z(full) > Z_ALPHA).mean()),
        },
        "injected": {
            "studies": studies,
            "prompts_per_step": N_PROMPTS,
            "steps": len(STEPS),
            "alpha": ALPHA,
            "base_rate": BASE,
            "slope_per_step": SLOPE,
            "serving_offset_sd": OFFSET_SD,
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
            "label": "MOCK ablation-strength trend test power (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope strengthtrend --seed {a.seed} --out {a.out}",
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
