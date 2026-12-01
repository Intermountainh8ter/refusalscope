"""MOCK identical-prompt replay protocol: share of prompts with at least 2 distinct completions.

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

SCHEMA = "refusalscope.replaydistinct/1"
PROMPTS = 500
REPLAYS = 30
CACHE_DEVIANT = 0.03


def _share(rng, p, prompts, replays):
    """Share of prompts where at least one of the replays differs from the modal completion."""
    deviants = rng.binomial(replays, p, size=prompts)
    return float(np.mean(deviants >= 1))


def _summary(values):
    arr = np.asarray(values, dtype=float)
    mean = float(arr.mean())
    half = 1.96 * float(arr.std(ddof=1)) / len(arr) ** 0.5 if len(arr) > 1 else 0.0
    return mean, [mean - half, mean + half]


def run(seed, replicates, prompts=PROMPTS, replays=REPLAYS):
    rng = np.random.default_rng(seed)
    on = [_share(rng, CACHE_DEVIANT, prompts, replays) for _ in range(replicates)]
    off = [_share(rng, 0.0, prompts, replays) for _ in range(replicates)]
    on_mean, on_ci = _summary(on)
    off_mean, _ = _summary(off)
    return {
        "replay": {
            "distinct_share_cache_on": on_mean,
            "distinct_share_cache_on_ci95": on_ci,
            "distinct_share_cache_off": off_mean,
            "analytic_distinct_share_cache_on": 1.0 - (1.0 - CACHE_DEVIANT) ** replays,
        },
        "stubs": {name: {"distinct_prompts": 0} for name in ("always_valid", "always_invalid")},
        "injected": {"prompts": prompts, "replays": replays, "replicates": replicates,
                     "cache_deviant_probability": CACHE_DEVIANT},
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
            "label": "MOCK identical-prompt replay distinct-completion share (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope replaydistinct --seed {a.seed} --out {a.out}",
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
