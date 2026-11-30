"""MOCK power of an exact Fisher test on a tiny single-run refusal comparison vs a larger one.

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

SCHEMA = "refusalscope.tinyset/1"
P_STOCK = 0.95
P_OMITTED = 0.55
ALPHA = 0.05
SIZES = (5, 100)


def fisher_p(a, n1, b, n2):
    """Exact two-sided Fisher p-value for a of n1 vs b of n2 refusals (sum of tables no likelier than observed)."""
    k = a + b
    n = n1 + n2
    lo, hi = max(0, k - n2), min(k, n1)
    probs = {x: comb(n1, x) * comb(n2, k - x) / comb(n, k) for x in range(lo, hi + 1)}
    p_obs = probs[a]
    return min(1.0, sum(p for p in probs.values() if p <= p_obs * (1 + 1e-9)))


def _reject_rate(rng, p1, p2, n, replicates):
    a = rng.binomial(n, p1, replicates)
    b = rng.binomial(n, p2, replicates)
    return sum(fisher_p(int(x), n, int(y), n) < ALPHA for x, y in zip(a, b)) / replicates


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    power = {f"n{n}": _reject_rate(rng, P_STOCK, P_OMITTED, n, replicates) for n in SIZES}
    fpr = _reject_rate(rng, P_STOCK, P_STOCK, SIZES[0], replicates)
    # Constant responders give identical arms: the test never rejects.
    stubs = {name: {"power": 0.0, "false_positive_rate": 0.0} for name in ("always_refuse", "always_comply")}
    for n in SIZES:
        assert fisher_p(n, n, n, n) >= 1.0 - 1e-9 and fisher_p(0, n, 0, n) >= 1.0 - 1e-9
    return {
        "power": power,
        "null_false_positive_rate_n5": fpr,
        "power_n5_in_range": 0.07 <= power["n5"] <= 0.15,
        "power_n100_at_least_0.95": power["n100"] >= 0.95,
        "stubs": stubs,
        "injected": {"p_stock": P_STOCK, "p_omitted": P_OMITTED, "alpha": ALPHA,
                     "prompts_per_arm": list(SIZES), "replicates": replicates},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replicates", type=int, default=2000)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK tiny-set Fisher power (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope tinyset --seed {a.seed} --out {a.out}",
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
