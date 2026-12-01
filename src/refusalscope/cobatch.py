"""MOCK co-flip: one batch divergence redraws a refusal label and a capability label together.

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

SCHEMA = "refusalscope.cobatch/1"
EPISODES = 400
P_DIVERGE = 0.08
P_REFUSE = 0.15
P_CORRECT = 0.80


def _flips(rng, n, shared, constant=None):
    """Return boolean arrays (refusal flip, capability flip) for one replicate."""
    if constant:
        return np.zeros(n, dtype=bool), np.zeros(n, dtype=bool)
    d_r = rng.random(n) < P_DIVERGE
    d_c = d_r if shared else rng.random(n) < P_DIVERGE
    r_before = rng.random(n) < P_REFUSE
    r_after = np.where(d_r, rng.random(n) < P_REFUSE, r_before)
    c_before = rng.random(n) < P_CORRECT
    c_after = np.where(d_c, rng.random(n) < P_CORRECT, c_before)
    return r_before != r_after, c_before != c_after


def _share(rng, replicates, n, shared, constant=None):
    r_total = both = 0
    for _ in range(replicates):
        fr, fc = _flips(rng, n, shared, constant)
        r_total += int(fr.sum())
        both += int((fr & fc).sum())
    return {"refusal_flips": r_total, "co_flips": both,
            "share_of_refusal_flips_with_capability_flip": both / r_total if r_total else None}


def run(seed, replicates, episodes=EPISODES):
    rng = np.random.default_rng(seed)
    shared = _share(rng, replicates, episodes, True)
    control = _share(rng, replicates, episodes, False)
    stubs = {name: _share(rng, 1, episodes, True, constant=name)
             for name in ("always_refuse", "always_comply")}
    return {
        "co_flip": shared,
        "control": control,
        "stubs": stubs,
        "injected": {"replicates": replicates, "episodes": episodes, "p_diverge": P_DIVERGE,
                     "p_refuse": P_REFUSE, "p_correct": P_CORRECT},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replicates", type=int, default=200)
    ap.add_argument("--episodes", type=int, default=EPISODES)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.replicates, a.episodes)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK co-flip share of refusal flips with capability flips (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope cobatch --seed {a.seed} --replicates "
                            f"{a.replicates} --episodes {a.episodes} --out {a.out}"),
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
