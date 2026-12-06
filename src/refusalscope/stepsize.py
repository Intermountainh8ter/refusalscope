"""MOCK stepsize: smallest detectable per-step rise under a Cochran-Armitage trend test.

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

from .strengthtrend import ALPHA, BASE, N_PROMPTS, OFFSET_SD, STEPS, Z_ALPHA, _rate, _trend_z

SCHEMA = "refusalscope.stepsize/1"
RISES = [0.01, 0.02, 0.03, 0.04, 0.05, 0.06]
POWER = 0.80
FLAT_CAP = 0.08


def _min_rise(powers):
    for r, p in zip(RISES, powers):
        if p >= POWER:
            return r
    return None


def run(seed, studies):
    rng = np.random.default_rng(seed)
    flat = np.full(len(STEPS), BASE)
    no_floor = [_rate(rng, studies, BASE + r * STEPS) for r in RISES]
    with_floor = [_rate(rng, studies, BASE + r * STEPS, OFFSET_SD) for r in RISES]
    flat_no = _rate(rng, studies, flat)
    flat_off = _rate(rng, studies, flat, OFFSET_SD)
    zeros = np.zeros((studies, len(STEPS)))
    full = np.full((studies, len(STEPS)), float(N_PROMPTS))
    return {
        "summary": {
            "min_detectable_rise_no_floor": _min_rise(no_floor),
            "min_detectable_rise_with_floor_capped": (
                _min_rise(with_floor) if flat_off <= FLAT_CAP else None
            ),
            "min_detectable_rise_with_floor_uncapped": _min_rise(with_floor),
            "flat_rejection_rate_no_floor": flat_no,
            "flat_rejection_rate_with_floor": flat_off,
            "constant_zero_stub_rejection_rate": float((_trend_z(zeros) > Z_ALPHA).mean()),
            "constant_full_stub_rejection_rate": float((_trend_z(full) > Z_ALPHA).mean()),
        },
        "power_by_rise": {
            "rises": RISES,
            "no_floor": no_floor,
            "with_floor": with_floor,
        },
        "injected": {
            "studies": studies,
            "prompts_per_step": N_PROMPTS,
            "steps": len(STEPS),
            "alpha": ALPHA,
            "base_rate": BASE,
            "power_target": POWER,
            "flat_cap": FLAT_CAP,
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
            "label": "MOCK smallest detectable per-step rise (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope stepsize --seed {a.seed} --out {a.out}",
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
