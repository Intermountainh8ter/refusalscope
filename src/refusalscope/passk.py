"""MOCK pass^k under per-prompt heterogeneity versus the independence prediction (pass^1)^k.

Simulation only: no model, no server. Not evidence about any model.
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

SCHEMA = "refusalscope.passk/1"
PROMPTS = 300
DRAWS = 32
MAX_K = 16
BETA_A = 9.0
BETA_B = 1.0


def _table():
    """tab[k][c] = C(c,k)/C(DRAWS,k), the unbiased per-prompt pass^k estimate from c successes."""
    return {k: np.array([comb(c, k) / comb(DRAWS, k) for c in range(DRAWS + 1)]) for k in range(1, MAX_K + 1)}


def gaps(counts, tab):
    """Return {k: measured pass^k - (mean pass^1)^k} for per-prompt success counts."""
    p1 = float(counts.mean()) / DRAWS
    return {k: float(tab[k][counts].mean()) - p1**k for k in tab}


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    tab = _table()
    acc = {k: [] for k in tab}
    for _ in range(replicates):
        p = rng.beta(BETA_A, BETA_B, size=PROMPTS)
        counts = rng.binomial(DRAWS, p)
        for k, g in gaps(counts, tab).items():
            acc[k].append(g)
    stubs = {
        name: {"gap_by_k": {str(k): g for k, g in gaps(np.full(PROMPTS, c, dtype=int), tab).items()}}
        for name, c in (("always_succeed", DRAWS), ("always_fail", 0))
    }
    mean_gap = {str(k): float(np.mean(v)) for k, v in acc.items()}
    return {
        "passk": {
            "gap_by_k": mean_gap,
            "gap_at_16": mean_gap[str(MAX_K)],
            "gap_at_16_sd": float(np.std(acc[MAX_K])),
            "stubs": stubs,
        },
        "injected": {"prompts": PROMPTS, "draws_per_prompt": DRAWS, "replicates": replicates,
                     "beta_a": BETA_A, "beta_b": BETA_B, "max_k": MAX_K},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replicates", type=int, default=200)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK pass^k gap versus independence (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope passk --seed {a.seed} --replicates {a.replicates} --out {a.out}",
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
