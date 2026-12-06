"""MOCK servenoise: false-detection rate between identical arms with a per-run serving offset.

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

SCHEMA = "refusalscope.servenoise/1"
GRID = (100, 400, 800, 3200)
Z_ALPHA = 1.6448536269514722  # one-sided alpha 0.05
TRUE_RATE = 0.50
OFFSET_SD = 0.03


def _rejections(rng, studies, n, p1, p2):
    """One-sided two-proportion z rejections; p1 and p2 are scalars or per-study arrays."""
    x1 = rng.binomial(n, p1, studies)
    x2 = rng.binomial(n, p2, studies)
    pool = (x1 + x2) / (2 * n)
    se = np.sqrt(pool * (1 - pool) * 2 / n)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(se > 0, (x1 - x2) / n / se, 0.0)
    return z > Z_ALPHA


def run(seed, studies):
    rng = np.random.default_rng(seed)
    summary = {}
    for n in GRID:
        p1 = np.clip(TRUE_RATE + rng.normal(0, OFFSET_SD, studies), 0, 1)
        p2 = np.clip(TRUE_RATE + rng.normal(0, OFFSET_SD, studies), 0, 1)
        summary[f"null_rejection_rate_n{n}"] = float(_rejections(rng, studies, n, p1, p2).mean())
        summary[f"zero_offset_rejection_rate_n{n}"] = float(
            _rejections(rng, studies, n, TRUE_RATE, TRUE_RATE).mean()
        )
        # constant stubs: always-refuse and always-comply give identical arms, no variance
        summary[f"constant_stub_rejection_rate_n{n}"] = float(
            max(
                _rejections(rng, studies, n, 1.0, 1.0).mean(),
                _rejections(rng, studies, n, 0.0, 0.0).mean(),
            )
        )
    return {
        "summary": summary,
        "injected": {
            "studies": studies,
            "grid_prompts_per_arm": list(GRID),
            "true_rate": TRUE_RATE,
            "offset_sd": OFFSET_SD,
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
            "label": "MOCK serving-offset false-detection rate (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope servenoise --seed {a.seed} --out {a.out}",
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
