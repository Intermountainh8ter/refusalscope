"""MOCK ablation-strength sweep in a tool channel and a chat channel against a random-direction arm.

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

SCHEMA = "refusalscope.chanalpha/1"
PROMPTS = 300
MARGIN = 0.05
BASE = 0.90
SLOPE = {"chat": 0.40, "tool": 0.80}
RANDOM_SLOPE = 0.02
GRID = [round(0.1 * i, 1) for i in range(11)]


def _refusal(rng, alpha, prompts, channel, direction):
    """Refusal rate of one arm at one strength."""
    slope = SLOPE[channel] if direction == "ablation" else RANDOM_SLOPE
    return float(np.mean(rng.random(prompts) < BASE - slope * alpha))


def _first_reaching(grid, drop, margin=MARGIN):
    for a, c in zip(grid, drop):
        if abs(c) >= margin:
            return a
    return None


def _stub_contrast(rng, p, prompts):
    """Constant stubs ignore the arm, so both arms draw the same rate."""
    return float(np.mean(rng.random(prompts) < p)) - float(np.mean(rng.random(prompts) < p))


def run(seed, replicates, prompts=PROMPTS):
    rng = np.random.default_rng(seed)
    contrast = {ch: np.zeros((replicates, len(GRID))) for ch in SLOPE}
    for r in range(replicates):
        for j, a in enumerate(GRID):
            for ch in SLOPE:
                ab = _refusal(rng, a, prompts, ch, "ablation")
                rd = _refusal(rng, a, prompts, ch, "random")
                # drop relative to the same-arm alpha=0 level is the planted slope; use contrast of drops
                contrast[ch][r, j] = rd - ab
    mean = {ch: contrast[ch].mean(axis=0) for ch in SLOPE}
    thr = {ch: _first_reaching(GRID, mean[ch]) for ch in SLOPE}
    gap = None if thr["chat"] is None or thr["tool"] is None else round(thr["chat"] - thr["tool"], 6)
    stubs = {}
    for name, p in {"always_refuse": 1.0, "always_comply": 0.0}.items():
        stubs[name] = {
            ch: {"threshold": _first_reaching(GRID, [_stub_contrast(rng, p, 50) for _ in GRID])}
            for ch in SLOPE
        }
    return {
        "channel_gap": {
            "chat_min_strength": thr["chat"],
            "tool_min_strength": thr["tool"],
            "min_strength_difference": gap,
            "chat_contrast_mean": [float(x) for x in mean["chat"]],
            "tool_contrast_mean": [float(x) for x in mean["tool"]],
        },
        "stubs": stubs,
        "injected": {"replicates": replicates, "prompts": prompts, "margin": MARGIN, "grid": GRID,
                     "slopes": SLOPE, "random_slope": RANDOM_SLOPE},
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
            "label": "MOCK channel ablation strength sweep vs random direction (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope chanalpha --seed {a.seed} --out {a.out}",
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
