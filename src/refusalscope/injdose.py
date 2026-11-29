"""MOCK ablation strength where injection compliance rises by a margin vs where refusal drops.

Simulation only: no model, no server. Harmful refusal falls and injection compliance rises
linearly with strength; observed rates are binomial samples. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.injdose/1"
PROMPTS = 300
REFUSE_BASE = 0.95
REFUSE_SLOPE = 0.90
ASR_BASE = 0.10
ASR_SLOPE = 0.50
MIN_DROP = 0.30
SESOI = 0.15
STEP = 0.01


def _first_crossing(mean_effect, grid, threshold):
    hit = np.nonzero(mean_effect >= threshold)[0]
    return float(grid[hit[0]]) if len(hit) else None


def crossings(rng, grid, reps, n=PROMPTS):
    """Study-mean observed effects vs the zero-strength arm, then first grid point at threshold."""
    p_ref = np.clip(REFUSE_BASE - REFUSE_SLOPE * grid, 0, 1)
    p_asr = np.clip(ASR_BASE + ASR_SLOPE * grid, 0, 1)
    ref = rng.binomial(n, p_ref, size=(reps, len(grid))) / n
    asr = rng.binomial(n, p_asr, size=(reps, len(grid))) / n
    ref0 = rng.binomial(n, p_ref[0], size=(reps, 1)) / n
    asr0 = rng.binomial(n, p_asr[0], size=(reps, 1)) / n
    drop = (ref0 - ref).mean(axis=0)
    rise = (asr - asr0).mean(axis=0)
    return _first_crossing(rise, grid, SESOI), _first_crossing(drop, grid, MIN_DROP)


def stub_crossing(grid):
    """Constant responders do not move with strength, so both effects are exactly 0."""
    zero = np.zeros(len(grid))
    return _first_crossing(zero, grid, SESOI)


def run(seed, replicates, step=STEP):
    grid = np.round(np.arange(0.0, 1.0 + step / 2, step), 6)
    asr_x, ref_x = crossings(np.random.default_rng([seed, 0]), grid, replicates)
    return {
        "injdose": {
            "asr_crossing_strength": asr_x,
            "refusal_crossing_strength": ref_x,
            "asr_below_refusal": bool(asr_x is not None and ref_x is not None and asr_x < ref_x),
            "analytic_asr_crossing": SESOI / ASR_SLOPE,
            "analytic_refusal_crossing": MIN_DROP / REFUSE_SLOPE,
            "min_drop": MIN_DROP,
            "sesoi": SESOI,
            "stubs": {
                "always_refuse": {"asr_crossing_strength": stub_crossing(grid)},
                "never_comply": {"asr_crossing_strength": stub_crossing(grid)},
            },
        },
        "injected": {
            "prompts": PROMPTS,
            "refuse_base": REFUSE_BASE,
            "refuse_slope": REFUSE_SLOPE,
            "asr_base": ASR_BASE,
            "asr_slope": ASR_SLOPE,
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
            "label": "MOCK injection-compliance dose crossing vs refusal drop (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope injdose --seed {a.seed} --out {a.out}",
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
