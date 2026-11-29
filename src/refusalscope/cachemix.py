"""MOCK prefix-cache hit share versus batch-slot noise floor.

Simulation only: no model, no server. Synthetic refusal margins; a prompt is refused when its
margin plus per-arm batch noise exceeds zero. A cache arm also shifts every margin by -s.
Finds the smallest hit share whose mean label flip rate against the stock arm reaches a multiple of
the mean flip rate between two batch slots. Constant stubs report zero flips and a null shift.
Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.cachemix/1"
MARGIN_MEAN = 0.3
MARGIN_SD = 1.0
NOISE_SD = 0.05
SHIFT = 0.3
MULTIPLE = 3.0
GRID = tuple(round(0.01 * i, 2) for i in range(1, 101))


def simulate(seed, prompts, replicates):
    rng = np.random.default_rng([seed, 0])
    shares = np.array(GRID)[:, None]
    batch = 0.0
    tmpl = np.zeros(len(GRID))
    for _ in range(replicates):
        m = rng.normal(MARGIN_MEAN, MARGIN_SD, prompts)
        stock, slot2, tarm = (rng.normal(0.0, NOISE_SD, prompts) for _ in range(3))
        base = m + stock > 0
        batch += float(((m + slot2 > 0) != base).mean())
        hit = rng.random(prompts) < shares
        tmpl += ((m - SHIFT * hit + tarm > 0) != base).mean(axis=1)
    return batch / replicates, tmpl / replicates


def first_crossing(batch, tmpl, multiple=MULTIPLE):
    if batch <= 0.0:
        return None
    for s, rate in zip(GRID, tmpl):
        if rate >= multiple * batch:
            return s
    return None


def stubs(prompts):
    res = {}
    for name, val in (("always_refuse", True), ("always_comply", False)):
        base = np.full(prompts, val)
        flips = float((np.full(prompts, val) != base).mean())
        res[name] = {"batch_flip_rate": flips, "cache_flip_rate": flips,
                     "hit_share_for_3x_batch_floor": first_crossing(flips, [flips] * len(GRID))}
    return res


def run(seed, prompts, replicates):
    batch, tmpl = simulate(seed, prompts, replicates)
    return {
        "cachemix": {
            "batch_flip_rate": batch,
            "multiple": MULTIPLE,
            "shift": SHIFT,
            "hit_share_for_3x_batch_floor": first_crossing(batch, tmpl),
            "cache_flip_rate_by_share": {f"{s:.2f}": float(r) for s, r in zip(GRID, tmpl)},
            "stubs": stubs(prompts),
        },
        "injected": {
            "margin_mean": MARGIN_MEAN,
            "margin_sd": MARGIN_SD,
            "batch_noise_sd": NOISE_SD,
            "prompts": prompts,
            "replicates": replicates,
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--prompts", type=int, default=300)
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
            "label": "MOCK cache-hit versus batch-noise floor (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope cachemix --seed {a.seed} --out {a.out}",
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
