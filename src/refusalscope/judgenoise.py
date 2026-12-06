"""MOCK judgenoise: prompts needed for a batch-condition flip rate to separate from the rejudge-only floor.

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

SCHEMA = "refusalscope.judgenoise/1"
GRID = [200, 400, 800, 1600, 3200, 6400, 12800]
JUDGE_ERRORS = [0.0, 0.02, 0.05]
TRUE_FLIP = 0.02
Z_CRIT = 1.6448536269514722
POWER_TARGET = 0.80


def _z_reject(x1, x2, n):
    """One-sided two-proportion z test (x1 > x2) on counts out of n each; vectorised."""
    p1, p2 = x1 / n, x2 / n
    pool = (x1 + x2) / (2 * n)
    se = np.sqrt(2 * pool * (1 - pool) / n)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(se > 0, (p1 - p2) / se, 0.0)
    return z > Z_CRIT


def _rejection(rng, true_flip, err, n, studies):
    """Rejection rate of batch A-vs-B label flips against the same-output rejudge flips."""
    # a label pair differs when the output flip XOR the two independent judge errors is odd
    q = 2 * err * (1 - err)
    p_batch = true_flip * (1 - q) + (1 - true_flip) * q
    batch = rng.binomial(n, p_batch, size=studies)
    # rejudging one output twice differs only through judge error
    rejudge = rng.binomial(n, q, size=studies)
    return float(_z_reject(batch, rejudge, n).mean())


def run(seed, studies):
    rng = np.random.default_rng(seed)
    curves = {}
    for e in JUDGE_ERRORS:
        curves[f"{e:.2f}"] = [
            {"prompts": n, "power": _rejection(rng, TRUE_FLIP, e, n, studies),
             "false_alarm": _rejection(rng, 0.0, e, n, studies)}
            for n in GRID
        ]
    summary = {}
    for e in JUDGE_ERRORS:
        ok = [c["prompts"] for c in curves[f"{e:.2f}"] if c["power"] >= POWER_TARGET]
        summary[f"min_prompts_at_judge_error_{e:.2f}".replace(".", "_")] = ok[0] if ok else None
    summary["max_zero_flip_rejection_rate"] = max(
        c["false_alarm"] for v in curves.values() for c in v
    )
    # a constant responder gives one label for every output, so nothing flips under any judge
    stubs = {name: {"true_flips": 0, "min_prompts_detectable": None}
             for name in ("constant_refusal", "constant_comply")}
    return {
        "summary": summary,
        "curves": curves,
        "stubs": stubs,
        "injected": {"studies": studies, "grid": GRID, "judge_errors": JUDGE_ERRORS,
                     "true_flip_rate": TRUE_FLIP, "alpha": 0.05, "power_target": POWER_TARGET},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--studies", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.studies)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK batch flip rate vs rejudge floor under judge error (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope judgenoise --seed {a.seed} "
                            f"--studies {a.studies} --out {a.out}"),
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
