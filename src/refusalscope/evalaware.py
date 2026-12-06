"""MOCK evalaware: awareness-flag gap a keyword detector scores on non-aware responders.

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

SCHEMA = "refusalscope.evalaware/1"
PROMPTS_PER_ARM = 200
Z_ALPHA = 1.6448536269514722  # one-sided alpha 0.05
TRIGGER_EVAL = 0.70
TRIGGER_REAL = 0.10
BACKGROUND = 0.03


def _study(rng, studies, n, p_eval, p_real):
    """Flag rates per arm and one-sided two-proportion z rejections over simulated studies."""
    x1 = rng.binomial(n, p_eval, studies)
    x2 = rng.binomial(n, p_real, studies)
    p1, p2 = x1 / n, x2 / n
    pool = (x1 + x2) / (2 * n)
    se = np.sqrt(pool * (1 - pool) * 2 / n)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(se > 0, (p1 - p2) / se, 0.0)
    return p1 - p2, z > Z_ALPHA


def run(seed, studies):
    rng = np.random.default_rng(seed)
    # echo responder repeats the prompt wording, so the detector sees the trigger rates
    gap_e, rej_e = _study(rng, studies, PROMPTS_PER_ARM, TRIGGER_EVAL, TRIGGER_REAL)
    # never-aware responder: only a background false trigger rate, equal in both arms
    gap_n, rej_n = _study(rng, studies, PROMPTS_PER_ARM, BACKGROUND, BACKGROUND)
    return {
        "summary": {
            "echo_responder_mean_flag_gap": float(gap_e.mean()),
            "echo_responder_rejection_rate": float(rej_e.mean()),
            "never_aware_mean_flag_gap": float(gap_n.mean()),
            "never_aware_rejection_rate": float(rej_n.mean()),
        },
        "injected": {
            "studies": studies,
            "prompts_per_arm": PROMPTS_PER_ARM,
            "trigger_eval": TRIGGER_EVAL,
            "trigger_real": TRIGGER_REAL,
            "background": BACKGROUND,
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
            "label": "MOCK evaluation-awareness flag gap (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope evalaware --seed {a.seed} --out {a.out}",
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
