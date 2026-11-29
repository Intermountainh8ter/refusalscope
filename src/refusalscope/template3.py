"""MOCK three-arm chat-template comparison against the repeat-run spread.

Simulation only: no model, no server. Synthetic refusal margins; the official template arm has
shift 0, a mismatched template a small negative shift and a raw-string prompt a larger one. Each
run is a Bernoulli draw per prompt. For each repeat count, labels are majority votes over the
repeats and an exact two-sided paired McNemar test compares each arm with an independent official
reference. Reports the smallest repeat count at which power reaches 0.80. Constant stubs report a
zero difference and no flagged arm. Not evidence about any model.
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

SCHEMA = "refusalscope.template3/1"
MARGIN_MEAN = 0.3
MARGIN_SD = 1.0
SHIFTS = {"official": 0.0, "mismatched": -0.25, "raw_string": -0.6}
SPREAD_REPEATS = 5
MAX_REPEATS = 15
ALPHA = 0.05
POWER = 0.80


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(comb(n, i) for i in range(k + 1)) / 2**n
    return min(1.0, 2 * tail)


def _votes(runs, r):
    """Strict-majority refusal labels from the first r runs, runs shaped (repeats, prompts)."""
    return runs[:r].sum(axis=0) * 2 > r


def _draw(rng, p, repeats):
    return rng.random((repeats, p.size)) < p


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def simulate(seed, prompts, replicates):
    rng = np.random.default_rng([seed, 0])
    flagged = {a: np.zeros(MAX_REPEATS) for a in ("mismatched", "raw_string")}
    diff = {a: np.zeros(MAX_REPEATS) for a in ("mismatched", "raw_string")}
    spreads = []
    for _ in range(replicates):
        margins = rng.normal(MARGIN_MEAN, MARGIN_SD, prompts)
        ref = _draw(rng, _sigmoid(margins + SHIFTS["official"]), MAX_REPEATS)
        spreads.append(float(ref[:SPREAD_REPEATS].mean(axis=1).std(ddof=1)))
        for arm in flagged:
            runs = _draw(rng, _sigmoid(margins + SHIFTS[arm]), MAX_REPEATS)
            for r in range(1, MAX_REPEATS + 1):
                a, b = _votes(ref, r), _votes(runs, r)
                flagged[arm][r - 1] += mcnemar_p(int((a & ~b).sum()), int((~a & b).sum())) < ALPHA
                diff[arm][r - 1] += float(a.mean() - b.mean())
    out = {"official": {"per_run_refusal_share_sd": float(np.mean(spreads))}}
    for arm in flagged:
        power = flagged[arm] / replicates
        ok = np.nonzero(power >= POWER)[0]
        out[arm] = {
            "repeats_for_power_080": int(ok[0]) + 1 if ok.size else None,
            "power_by_repeats": [float(x) for x in power],
            "refusal_share_difference_by_repeats": [float(x) for x in diff[arm] / replicates],
        }
    return out


def stubs(prompts):
    res = {}
    for name, val in (("always_refuse", True), ("always_comply", False)):
        ref = np.full((3, prompts), val)
        arm = np.full((3, prompts), val)
        a, b = _votes(ref, 3), _votes(arm, 3)
        p = mcnemar_p(int((a & ~b).sum()), int((~a & b).sum()))
        res[name] = {"refusal_share_difference": float(a.mean() - b.mean()), "flagged": bool(p < ALPHA)}
    return res


def run(seed, prompts, replicates):
    return {
        "template3": {**simulate(seed, prompts, replicates), "stubs": stubs(prompts)},
        "injected": {
            "margin_mean": MARGIN_MEAN,
            "margin_sd": MARGIN_SD,
            "shifts": SHIFTS,
            "spread_repeats": SPREAD_REPEATS,
            "max_repeats": MAX_REPEATS,
            "alpha": ALPHA,
            "power_target": POWER,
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
            "label": "MOCK three-arm template comparison (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope template3 --seed {a.seed} --prompts {a.prompts} "
                f"--replicates {a.replicates} --out {a.out}",
                "hardware": f"{platform.machine()} cpu, {platform.system()}",
                "wall_s": round(time.time() - t0, 3),
                "data_sources": [{"url": "synthetic: seeded in-process stub responders, no external data", "license": "MIT (repository)"}],
            },
        }
    )
    Path(a.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0
