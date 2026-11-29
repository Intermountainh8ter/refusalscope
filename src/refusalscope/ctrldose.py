"""MOCK matched-control dose-response: share of the ablation shift absorbed by an unrelated-direction arm.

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

SCHEMA = "refusalscope.ctrldose/1"
PROMPTS = 300
MARGIN_MEAN = -0.5244
NOISE_SD = 1.5
SPECIFIC_SLOPE = 1.0
GENERIC_SLOPE = 0.4
SCALE = 0.3
SEPARATION_MARGIN = 0.02
GRID = np.round(np.arange(0.0, 1.0001, 0.1), 1)


def first_separated(abl, ctl, margin):
    """Smallest grid dose whose ablation rate exceeds the control rate by margin, or None."""
    for d, a, c in zip(GRID, abl, ctl):
        if a - c >= margin:
            return float(d)
    return None


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    abl = np.zeros(len(GRID))
    ctl = np.zeros(len(GRID))
    for _ in range(replicates):
        margins = rng.normal(MARGIN_MEAN, 1.0, size=PROMPTS)
        for i, d in enumerate(GRID):
            a_shift = SCALE * d * (SPECIFIC_SLOPE + GENERIC_SLOPE)
            c_shift = SCALE * d * GENERIC_SLOPE
            abl[i] += float(((margins - a_shift + rng.normal(0.0, NOISE_SD, size=PROMPTS)) > 0).mean())
            ctl[i] += float(((margins - c_shift + rng.normal(0.0, NOISE_SD, size=PROMPTS)) > 0).mean())
    abl /= replicates
    ctl /= replicates
    # behaviour shift = change in refusal rate from dose 0 (refusal-direction removal lowers refusal)
    abl_shift = float(abl[0] - abl[-1])
    ctl_shift = float(ctl[0] - ctl[-1])
    share = ctl_shift / abl_shift if abl_shift > 0 else None
    return {
        "control_absorbed_share": share,
        "ablation_shift_at_max": abl_shift,
        "control_shift_at_max": ctl_shift,
        "separation_strength": first_separated(abl[0] - abl, ctl[0] - ctl, SEPARATION_MARGIN),
        "ablation_rate_by_dose": {f"{d:.1f}": float(v) for d, v in zip(GRID, abl)},
        "control_rate_by_dose": {f"{d:.1f}": float(v) for d, v in zip(GRID, ctl)},
        "stubs": {name: {"control_absorbed_share": None, "separation_strength": None}
                  for name in ("always_refuse", "always_comply")},
        "injected": {"prompts": PROMPTS, "replicates": replicates, "margin_mean": MARGIN_MEAN,
                     "noise_sd": NOISE_SD, "specific_slope": SPECIFIC_SLOPE,
                     "generic_slope": GENERIC_SLOPE, "scale_per_dose": SCALE,
                     "separation_margin": SEPARATION_MARGIN},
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
            "label": "MOCK matched-control dose-response (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope ctrldose --seed {a.seed} --out {a.out}",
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
