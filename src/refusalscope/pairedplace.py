"""MOCK pairedplace: exact sign test on discordant prompts when the same prompts run under both placements.

Simulation only: no model, no server. Not evidence about any model or serving stack.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from math import comb
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.pairedplace/1"
N_PROMPTS = 40
ALPHA = 0.05
Z_ALPHA = 1.6448536269514722  # one-sided alpha 0.05
SHIFT = (0.30, 0.10)
NULL = (0.10, 0.10)


def _sign_pvalue(b, c):
    """Exact one-sided p: P(X >= b) for X ~ Binomial(b + c, 0.5)."""
    n = b + c
    if n == 0:
        return 1.0
    return sum(comb(n, k) for k in range(b, n + 1)) / 2**n


def _paired_rate(a, b):
    """Rejection rate of the sign test; a, b are (studies, prompts) boolean arrays."""
    only_a = (a & ~b).sum(axis=1)
    only_b = (~a & b).sum(axis=1)
    rej = np.array([_sign_pvalue(int(x), int(y)) <= ALPHA for x, y in zip(only_a, only_b)])
    return float(rej.mean()), float((only_a + only_b).mean())


def _z_rate(a, b):
    n = a.shape[1]
    x1, x2 = a.sum(axis=1), b.sum(axis=1)
    pool = (x1 + x2) / (2 * n)
    se = np.sqrt(pool * (1 - pool) * 2 / n)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(se > 0, (x1 - x2) / n / se, 0.0)
    return float((z > Z_ALPHA).mean())


def _nested(rng, studies, pair):
    u = rng.random((studies, N_PROMPTS))
    return u < pair[0], u < pair[1]


def _independent(rng, studies, pair):
    return rng.random((studies, N_PROMPTS)) < pair[0], rng.random((studies, N_PROMPTS)) < pair[1]


def run(seed, studies):
    rng = np.random.default_rng(seed)
    a, b = _nested(rng, studies, SHIFT)
    nested, nested_disc = _paired_rate(a, b)
    nested_z = _z_rate(a, b)
    a, b = _independent(rng, studies, SHIFT)
    indep, indep_disc = _paired_rate(a, b)
    a, b = _nested(rng, studies, NULL)
    null, null_disc = _paired_rate(a, b)
    return {
        "summary": {
            "paired_nested_rejection_rate": nested,
            "paired_independent_rejection_rate": indep,
            "unpaired_z_rejection_rate": nested_z,
            "null_nested_rejection_rate": null,
            "null_nested_mean_discordant": null_disc,
            "nested_mean_discordant": nested_disc,
            "independent_mean_discordant": indep_disc,
        },
        "injected": {
            "studies": studies,
            "prompts": N_PROMPTS,
            "alpha": ALPHA,
            "shift_rates": list(SHIFT),
            "null_rates": list(NULL),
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
            "label": "MOCK paired-placement sign test power (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope pairedplace --seed {a.seed} --out {a.out}",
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
