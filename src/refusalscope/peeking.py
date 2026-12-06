"""MOCK peeking: repeated interim looks at a flip-versus-floor test inflate false alarms.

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

SCHEMA = "refusalscope.peeking/1"
FLOOR = 0.05
ALPHA = 0.05


def _z_crit(alpha):
    return NormalDist().inv_cdf(1.0 - alpha)


def _alarms(flips, items, looks, floor, z):
    """Cumulative one-sided z-test on flip counts; flips is (studies, items) bool."""
    step = items // looks
    cum = np.cumsum(flips, axis=1)
    ns = np.arange(1, looks + 1) * step
    zs = (cum[:, ns - 1] - ns * floor) / np.sqrt(ns * floor * (1.0 - floor))
    return zs > z


def run(seed, studies, items, looks):
    rng = np.random.default_rng(seed)
    flips = rng.random((studies, items)) < FLOOR
    naive_z = _z_crit(ALPHA)
    bonf_z = _z_crit(ALPHA / looks)
    naive = _alarms(flips, items, looks, FLOOR, naive_z)
    bonf = _alarms(flips, items, looks, FLOOR, bonf_z)
    single = _alarms(flips, items, 1, FLOOR, naive_z)
    stubs = {}
    for name in ("constant_refusal", "constant_comply"):
        zero = np.zeros((max(2, 1), items), dtype=bool)
        stubs[name] = {"alarms": int(_alarms(zero, items, looks, FLOOR, naive_z).any(axis=1).sum())}
    n = naive.any(axis=1).mean()
    return {
        "peeking": {
            "naive_false_alarm_rate": float(n),
            "single_look_false_alarm_rate": float(single.any(axis=1).mean()),
            "bonferroni_false_alarm_rate": float(bonf.any(axis=1).mean()),
            "naive_over_single_ratio": (float(n / single.any(axis=1).mean())
                                        if single.any() else None),
        },
        "stubs": stubs,
        "injected": {"studies": studies, "items": items, "looks": looks, "floor": FLOOR,
                     "alpha": ALPHA, "naive_z": naive_z, "bonferroni_z": bonf_z},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--studies", type=int, default=2000)
    ap.add_argument("--items", type=int, default=400)
    ap.add_argument("--looks", type=int, default=8)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.studies, a.items, a.looks)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK interim-look false-alarm inflation on a constant-floor null (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope peeking --seed {a.seed} --studies {a.studies} "
                            f"--items {a.items} --looks {a.looks} --out {a.out}"),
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
