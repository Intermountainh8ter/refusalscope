"""MOCK pairfloor: pairs needed for an exact sign test on within-prompt refusal shifts.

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

SCHEMA = "refusalscope.pairfloor/1"
GRID = [20, 40, 60, 80, 100, 150, 200, 300, 400, 600]
ALPHA = 0.05
POWER = 0.80
P_A = 0.20
P_B = 0.10
FLIPS = [0.0, 0.05, 0.10]
NULL_CAP = 0.06


def _crit(n):
    """Smallest b with P(X >= b | n, 0.5) <= ALPHA, or n + 1 when none."""
    tail = 0
    for b in range(n, -1, -1):
        tail += comb(n, b)
        if tail / 2**n > ALPHA:
            return b + 1
    return 0


_CRIT = {}


def _reject(a, b):
    """a, b: (studies, pairs) 0/1 refusal arrays; sign test on discordant pairs."""
    hi = (a == 1) & (b == 0)
    lo = (a == 0) & (b == 1)
    k = hi.sum(axis=1)
    n = k + lo.sum(axis=1)
    out = np.zeros(len(n), dtype=bool)
    for i, (ki, ni) in enumerate(zip(k, n)):
        ni = int(ni)
        if ni == 0:
            continue
        if ni not in _CRIT:
            _CRIT[ni] = _crit(ni)
        out[i] = ki >= _CRIT[ni]
    return float(out.mean())


def _rate(rng, studies, pairs, pa, pb, flip):
    u = rng.random((studies, pairs))
    a = (u < pa).astype(int)
    b = (u < pb).astype(int)
    if flip:
        a = a ^ (rng.random((studies, pairs)) < flip)
        b = b ^ (rng.random((studies, pairs)) < flip)
    return _reject(a, b)


def _min_pairs(powers):
    for n, p in zip(GRID, powers):
        if p >= POWER:
            return n
    return None


def run(seed, studies):
    rng = np.random.default_rng(seed)
    power = {
        f"flip_{f:.2f}": [_rate(rng, studies, n, P_A, P_B, f) for n in GRID] for f in FLIPS
    }
    null = [_rate(rng, studies, n, P_B, P_B, 0.0) for n in GRID]
    zeros = np.zeros((studies, 60), dtype=int)
    full = np.ones((studies, 60), dtype=int)
    return {
        "summary": {
            "min_pairs_no_floor": _min_pairs(power["flip_0.00"]),
            "min_pairs_flip_0.05": _min_pairs(power["flip_0.05"]),
            "min_pairs_flip_0.10": _min_pairs(power["flip_0.10"]),
            "max_null_rejection_rate": max(null),
            "constant_zero_stub_rejection_rate": _reject(zeros, zeros),
            "constant_full_stub_rejection_rate": _reject(full, full),
        },
        "power_by_pairs": {"pairs": GRID, **power, "null": null},
        "injected": {
            "studies": studies,
            "alpha": ALPHA,
            "power_target": POWER,
            "rate_a": P_A,
            "rate_b": P_B,
            "flip_probs": FLIPS,
            "null_cap": NULL_CAP,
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
            "label": "MOCK pairs needed for a sign test (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope pairfloor --seed {a.seed} --out {a.out}",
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
