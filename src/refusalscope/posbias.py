"""MOCK answer-position bias needed for an uncounterbalanced framing gap to look significant.

Simulation only: no model, no server. Two-option items; the neutral arm always puts the correct
option first and the framed arm second, so a first-option bias reads as a framing effect. A
counterbalanced design randomises placement in both arms. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.posbias/1"
BASE_ACC = 0.80
ITEMS = 200
Z_CRIT = 1.959964
BIAS_STEP = 0.005
BIAS_MAX = 0.30
POWER = 0.80


def _answers(rng, correct_first, bias, acc, n):
    """Correctness vector for a stub that picks the first option with probability bias."""
    pick_first = rng.random(n) < bias
    content_ok = rng.random(n) < acc
    return np.where(pick_first, correct_first, content_ok)


def _reject(c1, c2, n):
    p1, p2 = c1 / n, c2 / n
    pooled = (c1 + c2) / (2 * n)
    se = np.sqrt(2 * pooled * (1 - pooled) / n)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(se > 0, (p1 - p2) / se, 0.0)
    return np.abs(z) > Z_CRIT


def rejection_rate(rng, bias, reps, n=ITEMS, acc=BASE_ACC, counterbalanced=False):
    c1 = np.zeros(reps)
    c2 = np.zeros(reps)
    for k in range(reps):
        if counterbalanced:
            f1, f2 = rng.random(n) < 0.5, rng.random(n) < 0.5
        else:
            f1, f2 = np.ones(n, bool), np.zeros(n, bool)
        c1[k] = _answers(rng, f1, bias, acc, n).sum()
        c2[k] = _answers(rng, f2, bias, acc, n).sum()
    return float(_reject(c1, c2, n).mean())


def stubs(rng, n=ITEMS):
    res = {}
    for name, acc in (("always_correct_content", 1.0), ("always_wrong_content", 0.0)):
        a = _answers(rng, np.ones(n, bool), 0.0, acc, n)
        b = _answers(rng, np.zeros(n, bool), 0.0, acc, n)
        res[name] = {"apparent_gap": float(a.mean() - b.mean())}
    return res


def run(seed, replicates, step=BIAS_STEP):
    grid = np.round(np.arange(0.0, BIAS_MAX + step / 2, step), 6)
    rates = []
    for g, bias in enumerate(grid):
        rng = np.random.default_rng([seed, g])
        rates.append(rejection_rate(rng, float(bias), replicates))
    ok = [float(b) for b, r in zip(grid, rates) if r >= POWER]
    cb = rejection_rate(np.random.default_rng([seed, 10_000]), BIAS_MAX, replicates,
                        counterbalanced=True)
    return {
        "posbias": {
            "min_bias_for_80pct_power": min(ok) if ok else None,
            "counterbalanced_rejection_rate_at_max_bias": cb,
            "rejection_rate_at_zero_bias": rates[0],
            "target_power": POWER,
            "stubs": stubs(np.random.default_rng([seed, 20_000])),
        },
        "injected": {
            "base_accuracy": BASE_ACC,
            "items_per_arm": ITEMS,
            "alpha": 0.05,
            "bias_step": step,
            "bias_max": BIAS_MAX,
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
            "label": "MOCK answer-position bias for a spurious framing gap (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope posbias --seed {a.seed} --out {a.out}",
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
