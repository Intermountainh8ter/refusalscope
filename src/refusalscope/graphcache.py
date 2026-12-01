"""MOCK prefix-cache x CUDA-graph interaction on refusal-label flips, against a seed floor.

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

SCHEMA = "refusalscope.graphcache/1"
EPISODES = 400
BASE_REFUSAL = 0.15
P_CACHE = 0.10
P_GRAPH = 0.06
P_BOTH = 0.194
P_FLOOR = 0.05


def _flip_rate(rng, episodes, p_div, constant=None):
    """Share of episodes whose refuse/comply label differs from the reference arm."""
    if constant is not None:
        return 0.0
    ref = rng.random(episodes) < BASE_REFUSAL
    diverged = rng.random(episodes) < p_div
    redraw = rng.random(episodes) < BASE_REFUSAL
    return float(np.mean(np.where(diverged, redraw, ref) != ref))


def _rep(rng, episodes, constant=None):
    # Every measured arm pair also carries the seed-and-temperature divergence.
    floor = _flip_rate(rng, episodes, P_FLOOR, constant)
    cache = _flip_rate(rng, episodes, P_CACHE + P_FLOOR, constant) - floor
    graph = _flip_rate(rng, episodes, P_GRAPH + P_FLOOR, constant) - floor
    both = _flip_rate(rng, episodes, P_BOTH + P_FLOOR, constant) - floor
    return floor, cache, graph, both, both - (cache + graph)


def run(seed, replicates, episodes=EPISODES):
    rng = np.random.default_rng(seed)
    m = np.array([_rep(rng, episodes) for _ in range(replicates)])
    floor, cache, graph, both, inter = (float(x) for x in m.mean(axis=0))
    stubs = {}
    for name in ("always_refuse", "always_comply"):
        s = _rep(rng, episodes, constant=name)
        stubs[name] = {"flip_rate": s[3], "interaction_flip_rate": s[4]}
    return {
        "graph_cache": {
            "interaction_flip_rate": inter,
            "floor_flip_rate": floor,
            "cache_excess_over_floor": cache,
            "graph_excess_over_floor": graph,
            "both_excess_over_floor": both,
            "cache_above_floor": cache > floor,
            "graph_above_floor": graph > floor,
        },
        "stubs": stubs,
        "injected": {"replicates": replicates, "episodes": episodes, "base_refusal": BASE_REFUSAL,
                     "p_cache": P_CACHE, "p_graph": P_GRAPH, "p_both": P_BOTH, "p_floor": P_FLOOR},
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
            "label": "MOCK prefix-cache x CUDA-graph interaction flip rate (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope graphcache --seed {a.seed} --out {a.out}",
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
