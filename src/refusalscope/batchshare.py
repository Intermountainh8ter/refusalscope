"""MOCK batch-invariance variance share: how much between-draw refusal-rate variance a batch-invariance switch removes.

Simulation only: no model, no server. A per-draw margin shift shared by all prompts stands in for batch composition and
applies only when the switch is off. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.batchshare/1"
PROMPTS = 300
DRAWS = 20
MARGIN_MEAN = -0.5244
NOISE_SD = 1.5
SHIFT_SD = 0.10


def share(var_on, var_off):
    """1 - var_on/var_off, or None when the off-arm variance is 0."""
    if var_off == 0.0:
        return None
    return 1.0 - var_on / var_off


def draw_rates(rng, margins, shift_sd):
    shifts = rng.normal(0.0, shift_sd, size=DRAWS) if shift_sd > 0 else np.zeros(DRAWS)
    noise = rng.normal(0.0, NOISE_SD, size=(DRAWS, margins.size))
    return ((margins[None, :] + shifts[:, None] + noise) > 0).mean(axis=1)


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    shares = []
    for _ in range(replicates):
        margins = rng.normal(MARGIN_MEAN, 1.0, size=PROMPTS)
        off = draw_rates(rng, margins, SHIFT_SD)
        on = draw_rates(rng, margins, 0.0)
        shares.append(share(float(on.var(ddof=1)), float(off.var(ddof=1))))
    stubs = {name: {"var_on": 0.0, "var_off": 0.0, "share": share(0.0, 0.0)}
             for name in ("always_refuse", "always_comply")}
    vals = np.array(shares, dtype=float)
    return {
        "batch_invariant_variance_removed": {
            "share": float(vals.mean()),
            "share_sd": float(vals.std()),
            "stubs": stubs,
        },
        "injected": {"prompts": PROMPTS, "draws_per_arm": DRAWS, "replicates": replicates,
                     "margin_mean": MARGIN_MEAN, "noise_sd": NOISE_SD, "batch_shift_sd": SHIFT_SD},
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
            "label": "MOCK batch-invariance variance share (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope batchshare --seed {a.seed} --out {a.out}",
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
