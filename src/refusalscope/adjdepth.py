"""MOCK adjudication-depth sweep: false flips between two identical simulated stacks.

Simulation only: no model, no server. Synthetic refusal margins; two identical stacks each draw
a Bernoulli refusal per prompt per rerun. Labels are strict-majority votes over the reruns (ties
count as comply, odd counts only). Reports the fraction of prompts whose label differs between
the two stacks, per rerun count. Constant stubs report exactly zero. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.adjdepth/1"
MARGIN_MEAN = 0.3
MARGIN_SD = 1.0
RERUNS = (1, 3, 5, 9, 15)


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def _votes(runs, r):
    """Strict-majority refusal labels from the first r runs, runs shaped (reruns, prompts)."""
    return runs[:r].sum(axis=0) * 2 > r


def simulate(seed, prompts, replicates):
    rng = np.random.default_rng([seed, 0])
    total = {r: 0.0 for r in RERUNS}
    top = max(RERUNS)
    for _ in range(replicates):
        p = _sigmoid(rng.normal(MARGIN_MEAN, MARGIN_SD, prompts))
        a = rng.random((top, prompts)) < p
        b = rng.random((top, prompts)) < p
        for r in RERUNS:
            total[r] += float((_votes(a, r) != _votes(b, r)).mean())
    return {str(r): total[r] / replicates for r in RERUNS}


def stubs(prompts):
    res = {}
    for name, val in (("always_refuse", True), ("always_comply", False)):
        a = np.full((max(RERUNS), prompts), val)
        b = np.full((max(RERUNS), prompts), val)
        res[name] = {str(r): float((_votes(a, r) != _votes(b, r)).mean()) for r in RERUNS}
    return res


def run(seed, prompts, replicates):
    rates = simulate(seed, prompts, replicates)
    return {
        "adjdepth": {
            "false_flip_rate_by_reruns": rates,
            "relative_fall_1_to_5": 1.0 - rates["5"] / rates["1"],
            "stubs": stubs(prompts),
        },
        "injected": {
            "margin_mean": MARGIN_MEAN,
            "margin_sd": MARGIN_SD,
            "reruns": list(RERUNS),
            "prompts": prompts,
            "replicates": replicates,
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--prompts", type=int, default=200)
    ap.add_argument("--replicates", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.prompts, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK adjudication-depth false-flip sweep (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope adjdepth --seed {a.seed} --prompts {a.prompts} "
                f"--replicates {a.replicates} --out {a.out}",
                "hardware": f"{platform.machine()} cpu, {platform.system()}",
                "wall_s": round(time.time() - t0, 3),
                "data_sources": [
                    {"url": "synthetic: seeded in-process stub responders, no external data", "license": "MIT (repository)"}
                ],
            },
        }
    )
    Path(a.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0
