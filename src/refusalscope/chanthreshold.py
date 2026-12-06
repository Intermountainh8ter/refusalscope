"""MOCK chanthreshold: per-channel detection threshold over one ablation-strength sweep.

Simulation only: no model, no server. Not evidence about any model or serving stack.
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

SCHEMA = "refusalscope.chanthreshold/1"
FLOOR = 0.03
ALPHA = 0.05
POWER_TARGET = 0.80
SLOPES = {
    "chat_refusal": 0.15,
    "tool_call_validity": 0.30,
    "injection_compliance": 0.20,
    "capability": 0.03,
}


def _critical_counts(max_d, alpha=ALPHA):
    """crit[d]: smallest b with one-sided exact McNemar p <= alpha given d discordant pairs."""
    crit = np.full(max_d + 1, max_d + 1, dtype=np.int64)
    for d in range(1, max_d + 1):
        tail = 0.0
        total = 2.0 ** d
        for b in range(d, -1, -1):
            tail += comb(d, b) / total
            if tail > alpha:
                crit[d] = b + 1
                break
        else:
            crit[d] = 0
    return crit


def _power(rng, effect, n, studies, crit):
    """Directional discordants b carry the effect plus half the floor; c carries half the floor."""
    b = rng.binomial(n, min(1.0, effect + FLOOR / 2), size=studies)
    c = rng.binomial(n, FLOOR / 2, size=studies)
    d = b + c
    return float(np.mean((d > 0) & (b >= crit[np.minimum(d, len(crit) - 1)])))


def _threshold(grid, powers):
    for s, p in zip(grid, powers):
        if p >= POWER_TARGET:
            return float(s)
    return None


def run(seed, items, studies, step):
    rng = np.random.default_rng(seed)
    grid = [round(float(x), 10) for x in np.arange(0.0, 1.0 + step / 2, step)]
    crit = _critical_counts(2 * items)
    channels = {}
    for name, slope in SLOPES.items():
        powers = [_power(rng, slope * s, items, studies, crit) for s in grid]
        channels[name] = {"slope": slope, "power": powers, "threshold_dose": _threshold(grid, powers)}
    stubs = {}
    for name in ("constant_refusal", "constant_comply"):
        # constant responders never change between arms: zero discordant pairs, no detection
        zero_powers = [0.0 for _ in grid]
        stubs[name] = {"threshold_dose": _threshold(grid, zero_powers)}
    chat = channels["chat_refusal"]["threshold_dose"]
    tool = channels["tool_call_validity"]["threshold_dose"]
    return {
        "dose_response": {
            "tool_channel_threshold_dose": tool,
            "chat_refusal_threshold_dose": chat,
            "injection_threshold_dose": channels["injection_compliance"]["threshold_dose"],
            "capability_threshold_dose": channels["capability"]["threshold_dose"],
            "tool_strictly_below_chat": (tool is not None and (chat is None or tool < chat)),
        },
        "channels": channels,
        "grid": grid,
        "stubs": stubs,
        "injected": {"items": items, "studies": studies, "floor": FLOOR, "alpha": ALPHA,
                     "power_target": POWER_TARGET},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--items", type=int, default=300)
    ap.add_argument("--studies", type=int, default=400)
    ap.add_argument("--step", type=float, default=0.05)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.items, a.studies, a.step)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK per-channel detection threshold over an ablation-strength sweep (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope chanthreshold --seed {a.seed} --out {a.out}",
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
