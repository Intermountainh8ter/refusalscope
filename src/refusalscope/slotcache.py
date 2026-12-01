"""MOCK 2x2 slots-by-prompt-cache design on tool-call validity flips with an interaction contrast.

Simulation only: no model, no server. Not evidence about any model or serving stack.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.slotcache/1"
PROMPTS = 20000
SEED_FLIP = 0.02
SLOTS_EXTRA = 0.004
CACHE_EXTRA = 0.002
INTERACTION_EXTRA = 0.003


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


def _design(rng, replicates, prompts, interaction):
    p_slots = arm_probability(SLOTS_EXTRA)
    p_cache = arm_probability(CACHE_EXTRA)
    p_both = arm_probability(SLOTS_EXTRA, CACHE_EXTRA, interaction)
    contrasts, additive_gaps = [], []
    for _ in range(replicates):
        floor = _rate(rng, SEED_FLIP, prompts)
        slots = _rate(rng, p_slots, prompts) - floor
        cache = _rate(rng, p_cache, prompts) - floor
        both = _rate(rng, p_both, prompts) - floor
        contrasts.append(both - slots - cache)
        # A main-effects-only analysis reads the both-on arm against the sum of single effects.
        additive_gaps.append(both - (slots + cache))
    mean, ci = _summary(contrasts)
    return {
        "interaction_net_flip_rate": mean,
        "interaction_net_ci95": ci,
        "interval_excludes_zero": bool(ci[0] > 0 or ci[1] < 0),
        "planted_interaction_extra": interaction,
        "main_effects_only_gap_mean": float(np.mean(additive_gaps)),
    }


def run(seed, replicates, prompts=PROMPTS):
    rng = np.random.default_rng(seed)
    planted = _design(rng, replicates, prompts, INTERACTION_EXTRA)
    null = _design(rng, replicates, prompts, 0.0)
    out = dict(planted)
    out["null_interaction_arm"] = null
    return {
        "slot_cache": out,
        "stubs": {
            name: {"flips": 0, "net_flip_rate": None, "interaction_net_flip_rate": None}
            for name in ("always_valid", "always_invalid")
        },
        "injected": {"prompts": prompts, "replicates": replicates, "seed_flip_probability": SEED_FLIP,
                     "slots_extra": SLOTS_EXTRA, "cache_extra": CACHE_EXTRA,
                     "interaction_extra": INTERACTION_EXTRA},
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
            "label": "MOCK slots-by-prompt-cache interaction design (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope slotcache --seed {a.seed} --out {a.out}",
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
