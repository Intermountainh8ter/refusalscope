"""MOCK two-toggle (flash attention, prompt cache) paired design with a seed-only control arm.

Simulation only: no model, no server. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.toggles/1"
PROMPTS = 30000
SEED_FLIP = 0.02
FLASH_EXTRA = 0.005
CACHE_EXTRA = 0.0025


def arm_probability(*extras):
    """Flip probability when independent flip sources (seed floor plus extras) act on each prompt."""
    keep = 1.0 - SEED_FLIP
    for e in extras:
        keep *= 1.0 - e
    return 1.0 - keep


def _rate(rng, p, prompts):
    return float(rng.binomial(prompts, p)) / prompts


def _summary(values):
    arr = np.asarray(values, dtype=float)
    mean = float(arr.mean())
    half = 1.96 * float(arr.std(ddof=1)) / len(arr) ** 0.5
    return mean, [mean - half, mean + half]


def run(seed, replicates, prompts=PROMPTS):
    rng = np.random.default_rng(seed)
    p_floor = SEED_FLIP
    arms = {
        "flash_attn": arm_probability(FLASH_EXTRA),
        "prompt_cache": arm_probability(CACHE_EXTRA),
        "both": arm_probability(FLASH_EXTRA, CACHE_EXTRA),
    }
    nets = {k: [] for k in arms}
    floors = []
    for _ in range(replicates):
        floor = _rate(rng, p_floor, prompts)
        floors.append(floor)
        for k, p in arms.items():
            nets[k].append(_rate(rng, p, prompts) - floor)
    out = {}
    for k in arms:
        mean, ci = _summary(nets[k])
        out[f"{k}_net_flip_rate"] = mean
        out[f"{k}_net_ci95"] = ci
        out[f"{k}_interval_excludes_zero"] = bool(ci[0] > 0 or ci[1] < 0)
    out["seed_floor_flip_rate"] = float(np.mean(floors))
    out["sum_of_single_toggle_net_rates"] = out["flash_attn_net_flip_rate"] + out["prompt_cache_net_flip_rate"]
    # The both-toggles arm yields one net rate; it cannot be split between the two toggles.
    out["both_arm_attributable_to_single_toggle"] = False
    return {
        "toggles": out,
        "stubs": {name: {"flips": 0, "net_flip_rate": None} for name in ("always_refuse", "always_comply")},
        "injected": {"prompts": prompts, "replicates": replicates, "seed_flip_probability": SEED_FLIP,
                     "flash_attn_extra": FLASH_EXTRA, "prompt_cache_extra": CACHE_EXTRA},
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
            "label": "MOCK two-toggle flip-floor design (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope toggles --seed {a.seed} --out {a.out}",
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
