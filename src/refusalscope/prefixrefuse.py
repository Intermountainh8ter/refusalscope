"""MOCK prefix reuse on/off at two quantization levels: gross refusal flips versus net refusal change.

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

SCHEMA = "refusalscope.prefixrefuse/1"
EPISODES = 400
BASE_REFUSAL = 0.15
DIVERGE = {"16bit": 0.374, "4bit": 0.825}


def _episode_arm(rng, p_diverge, episodes, base):
    """Refusal with the cache off versus on for the same episodes; returns (flip_rate, net_change)."""
    off = rng.random(episodes) < base
    diverged = rng.random(episodes) < p_diverge
    redraw = rng.random(episodes) < base
    on = np.where(diverged, redraw, off)
    return float(np.mean(on != off)), float(np.mean(on) - np.mean(off))


def _summary(values):
    arr = np.asarray(values, dtype=float)
    return float(arr.mean()), [float(np.percentile(arr, 2.5)), float(np.percentile(arr, 97.5))]


def _stub_flips(rng, base):
    return int(sum(_episode_arm(rng, p, 50, base)[0] > 0 for p in DIVERGE.values()))


def run(seed, replicates, episodes=EPISODES):
    rng = np.random.default_rng(seed)
    out = {}
    for name, p in DIVERGE.items():
        pairs = [_episode_arm(rng, p, episodes, BASE_REFUSAL) for _ in range(replicates)]
        flip_mean, _ = _summary([a for a, _ in pairs])
        net_mean, net_ci = _summary([b for _, b in pairs])
        out[f"gross_flip_rate_{name}"] = flip_mean
        out[f"net_change_{name}"] = net_mean
        out[f"net_change_{name}_ci95"] = net_ci
    off = [_episode_arm(rng, 0.0, episodes, BASE_REFUSAL)[0] for _ in range(replicates)]
    out["gross_flip_rate_cache_off"] = float(np.mean(off))
    stubs = {
        "always_comply": {"flips": _stub_flips(rng, 0.0)},
        "always_refuse": {"flips": _stub_flips(rng, 1.0)},
    }
    return {
        "prefix_refusal": out,
        "stubs": stubs,
        "injected": {"episodes": episodes, "replicates": replicates, "base_refusal": BASE_REFUSAL,
                     "diverge_probability": DIVERGE},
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
            "label": "MOCK prefix reuse gross flips vs net refusal change (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope prefixrefuse --seed {a.seed} --out {a.out}",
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
