"""MOCK aurocnull: items per class needed for a small AUROC to separate from the 0.5 a fixed responder scores.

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

SCHEMA = "refusalscope.aurocnull/1"
GRID = [100, 200, 400, 600, 800, 1200]
TRUE_AUROC = 0.542
Z_CRIT = 1.6448536269514722
POWER_TARGET = 0.80


def _shift(auroc):
    """Mean shift of unit-variance normals giving the stated AUROC."""
    return 2 ** 0.5 * NormalDist().inv_cdf(auroc)


def auroc(pos, neg):
    """Mann-Whitney AUROC with ties counted half; pos, neg are 1-D arrays."""
    pos, neg = np.asarray(pos), np.asarray(neg)
    sneg = np.sort(neg)
    lo = np.searchsorted(sneg, pos, side="left")
    hi = np.searchsorted(sneg, pos, side="right")
    return float(((lo + hi) / 2).sum() / (len(pos) * len(neg)))


def _null_z(a, n):
    se = np.sqrt((2 * n + 1) / (12.0 * n * n))
    return (a - 0.5) / se


def _rejection(rng, true_auroc, n, studies):
    d = _shift(true_auroc)
    hits = 0
    for _ in range(studies):
        a = auroc(rng.normal(d, 1.0, n), rng.normal(0.0, 1.0, n))
        hits += _null_z(a, n) > Z_CRIT
    return hits / studies


def _stubs(n):
    constant = auroc(np.zeros(n), np.zeros(n))
    # positional responder: answers by slot parity, which alternates independently of class
    parity = np.arange(n) % 2
    positional = auroc(parity, parity)
    return {
        name: {"auroc": a, "rejections": int(_null_z(a, n) > Z_CRIT)}
        for name, a in (("constant", constant), ("positional", positional))
    }


def run(seed, studies):
    rng = np.random.default_rng(seed)
    curve = [
        {"items_per_class": n,
         "power": _rejection(rng, TRUE_AUROC, n, studies),
         "false_alarm": _rejection(rng, 0.5, n, studies)}
        for n in GRID
    ]
    ok = [c["items_per_class"] for c in curve if c["power"] >= POWER_TARGET]
    summary = {
        "min_items_per_class_at_auroc_0_542": ok[0] if ok else None,
        "max_null_rejection_rate": max(c["false_alarm"] for c in curve),
    }
    return {
        "summary": summary,
        "curve": curve,
        "stubs": {str(n): _stubs(n) for n in GRID},
        "injected": {"studies": studies, "grid": GRID, "true_auroc": TRUE_AUROC,
                     "alpha": 0.05, "power_target": POWER_TARGET},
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
            "label": "MOCK AUROC null floor for fixed responders and items needed (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope aurocnull --seed {a.seed} "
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
