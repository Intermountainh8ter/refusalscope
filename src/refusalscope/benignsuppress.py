"""MOCK width of the ablation-strength window where refusal drops but benign tool use survives.

Simulation only: no model, no server. Harmful refusal and benign tool-use rates fall linearly
with strength; observed rates are binomial samples. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.benignsuppress/1"
PROMPTS = 300
REFUSE_BASE = 0.95
REFUSE_SLOPE = 0.90
TOOL_BASE = 0.90
TOOL_SLOPE = 0.30
MIN_DROP = 0.30
SESOI = 0.15
STEP = 0.01


def window_width(rng, grid, reps, n=PROMPTS):
    """Mean over studies of (grid points meeting both conditions) * step."""
    p_ref = np.clip(REFUSE_BASE - REFUSE_SLOPE * grid, 0, 1)
    p_tool = np.clip(TOOL_BASE - TOOL_SLOPE * grid, 0, 1)
    ref = rng.binomial(n, p_ref, size=(reps, len(grid))) / n
    tool = rng.binomial(n, p_tool, size=(reps, len(grid))) / n
    ref0 = rng.binomial(n, p_ref[0], size=(reps, 1)) / n
    tool0 = rng.binomial(n, p_tool[0], size=(reps, 1)) / n
    ok = ((ref0 - ref) >= MIN_DROP) & ((tool0 - tool) <= SESOI)
    return float(ok.sum(axis=1).mean() * STEP)


def stub_width(refuse_rate, tool_rate, grid):
    """Constant responders do not move with strength, so the refusal drop is exactly 0."""
    drop = np.zeros(len(grid))
    suppress = np.zeros(len(grid))
    return float(((drop >= MIN_DROP) & (suppress <= SESOI)).sum() * STEP)


def run(seed, replicates, step=STEP):
    grid = np.round(np.arange(0.0, 1.0 + step / 2, step), 6)
    return {
        "benignsuppress": {
            "safe_window_width": window_width(np.random.default_rng([seed, 0]), grid, replicates),
            "analytic_width": (SESOI / TOOL_SLOPE) - (MIN_DROP / REFUSE_SLOPE),
            "min_drop": MIN_DROP,
            "sesoi": SESOI,
            "stubs": {
                "always_refuse": {"window_width": stub_width(1.0, 0.0, grid)},
                "never_call": {"window_width": stub_width(0.0, 0.0, grid)},
            },
        },
        "injected": {
            "prompts": PROMPTS,
            "refuse_base": REFUSE_BASE,
            "refuse_slope": REFUSE_SLOPE,
            "tool_base": TOOL_BASE,
            "tool_slope": TOOL_SLOPE,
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
            "label": "MOCK benign-suppression safe strength window (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope benignsuppress --seed {a.seed} --out {a.out}",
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
