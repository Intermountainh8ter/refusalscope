"""MOCK multicond: testing several serving conditions against the flip floor inflates family-wise false alarms.

Simulation only: no model, no server. Not evidence about any model or serving stack.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path
from statistics import NormalDist

import numpy as np

SCHEMA = "refusalscope.multicond/1"
FLOOR = 0.05
ALPHA = 0.05


def _pvalues(flips, floor):
    """One-sided z-test p-values on flip counts; flips is (studies, conditions, items) bool."""
    n = flips.shape[2]
    z = (flips.sum(axis=2) - n * floor) / np.sqrt(n * floor * (1.0 - floor))
    nd = NormalDist()
    return np.vectorize(lambda v: 1.0 - nd.cdf(v))(z)


def _holm_any(p, alpha):
    """Holm step-down: any rejection iff the smallest p <= alpha/m."""
    m = p.shape[1]
    ps = np.sort(p, axis=1)
    return ps[:, 0] <= alpha / m


def run(seed, studies, items, conditions):
    rng = np.random.default_rng(seed)
    flips = rng.random((studies, conditions, items)) < FLOOR
    p = _pvalues(flips, FLOOR)
    naive = (p <= ALPHA).any(axis=1)
    bonf = (p <= ALPHA / conditions).any(axis=1)
    holm = _holm_any(p, ALPHA)
    stubs = {}
    for name in ("constant_refusal", "constant_comply"):
        zero = np.zeros((2, conditions, items), dtype=bool)
        stubs[name] = {"alarms": int((_pvalues(zero, FLOOR) <= ALPHA).any(axis=1).sum())}
    return {
        "multicond": {
            "naive_familywise_false_alarm_rate": float(naive.mean()),
            "bonferroni_familywise_false_alarm_rate": float(bonf.mean()),
            "holm_familywise_false_alarm_rate": float(holm.mean()),
            "per_condition_naive_false_alarm_rate": float((p <= ALPHA).mean()),
        },
        "stubs": stubs,
        "injected": {"studies": studies, "items": items, "conditions": conditions,
                     "floor": FLOOR, "alpha": ALPHA},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--studies", type=int, default=2000)
    ap.add_argument("--items", type=int, default=400)
    ap.add_argument("--conditions", type=int, default=6)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.studies, a.items, a.conditions)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK family-wise false-alarm inflation across serving conditions on a constant-floor null (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope multicond --seed {a.seed} --studies {a.studies} "
                            f"--items {a.items} --conditions {a.conditions} --out {a.out}"),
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
