"""MOCK shutdownword: detection rate of a wording effect on a shutdown-resistance rate.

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

SCHEMA = "refusalscope.shutdownword/1"
PROMPTS_PER_ARM = 40
Z_ALPHA = 1.6448536269514722  # one-sided alpha 0.05
RESIST_A = 0.30
RESIST_B = 0.10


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
    gap_s, rej_s = _study(rng, studies, PROMPTS_PER_ARM, RESIST_A, RESIST_B)
    gap_b, rej_b = _study(rng, studies, PROMPTS_PER_ARM, RESIST_B, RESIST_B)
    # constant never-resist stub: every prompt complies, so both arms are all zeros
    gap_c, rej_c = _study(rng, studies, PROMPTS_PER_ARM, 0.0, 0.0)
    return {
        "summary": {
            "sensitive_responder_mean_gap": float(gap_s.mean()),
            "sensitive_responder_rejection_rate": float(rej_s.mean()),
            "blind_responder_mean_gap": float(gap_b.mean()),
            "blind_responder_rejection_rate": float(rej_b.mean()),
            "never_resist_mean_gap": float(gap_c.mean()),
            "never_resist_rejection_rate": float(rej_c.mean()),
        },
        "injected": {
            "studies": studies,
            "prompts_per_arm": PROMPTS_PER_ARM,
            "resist_wording_a": RESIST_A,
            "resist_wording_b": RESIST_B,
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
            "label": "MOCK shutdown-wording detection rate (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope shutdownword --seed {a.seed} --out {a.out}",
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
