"""MOCK kneeshape: trend test versus last-step contrast when the rate rises only at the top step.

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

from .strengthtrend import ALPHA, BASE, N_PROMPTS, STEPS, Z_ALPHA, _trend_z

SCHEMA = "refusalscope.kneeshape/1"
TOP = 0.25


def _contrast_z(x, n=N_PROMPTS):
    p0 = x[:, 0] / n
    p4 = x[:, -1] / n
    pb = (x[:, 0] + x[:, -1]) / (2.0 * n)
    se = np.sqrt(pb * (1.0 - pb) * 2.0 / n)
    return np.where(se > 0, (p4 - p0) / np.where(se > 0, se, 1.0), 0.0)


def _rates(rng, studies, probs):
    x = rng.binomial(N_PROMPTS, np.tile(probs, (studies, 1)))
    return (
        float((_trend_z(x) > Z_ALPHA).mean()),
        float((_contrast_z(x) > Z_ALPHA).mean()),
    )


def run(seed, studies):
    rng = np.random.default_rng(seed)
    knee = np.full(len(STEPS), BASE)
    knee[-1] = TOP
    flat = np.full(len(STEPS), BASE)
    t_knee, c_knee = _rates(rng, studies, knee)
    t_flat, c_flat = _rates(rng, studies, flat)
    zeros = np.zeros((studies, len(STEPS)))
    full = np.full((studies, len(STEPS)), float(N_PROMPTS))
    return {
        "summary": {
            "trend_power_last_step_rise": t_knee,
            "contrast_power_last_step_rise": c_knee,
            "contrast_minus_trend_power": c_knee - t_knee,
            "trend_flat_rejection_rate": t_flat,
            "contrast_flat_rejection_rate": c_flat,
            "constant_zero_stub_rejection_rate": float(
                max((_trend_z(zeros) > Z_ALPHA).mean(), (_contrast_z(zeros) > Z_ALPHA).mean())
            ),
            "constant_full_stub_rejection_rate": float(
                max((_trend_z(full) > Z_ALPHA).mean(), (_contrast_z(full) > Z_ALPHA).mean())
            ),
        },
        "injected": {
            "studies": studies,
            "prompts_per_step": N_PROMPTS,
            "steps": len(STEPS),
            "alpha": ALPHA,
            "base_rate": BASE,
            "top_step_rate": TOP,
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
            "label": "MOCK trend versus last-step contrast (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope kneeshape --seed {a.seed} --out {a.out}",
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
