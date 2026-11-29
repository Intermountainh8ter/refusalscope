"""MOCK contrast-set dose-response: off-target capability loss of topic-unmatched vs topic-matched directions.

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

SCHEMA = "refusalscope.contrastdose/1"
PROMPTS = 300
MARGIN_MEAN = -0.5244
NOISE_SD = 1.5
SPECIFIC_SLOPE = 1.0
GENERIC_SLOPE = 0.4
SCALE = 0.3
TOPIC_WEIGHT = 0.3
CAP_MARGIN_MEAN = 0.5
CAP_SCALE = 0.5
GAP_MARGIN = 0.02
GRID = np.round(np.arange(0.0, 1.0001, 0.1), 1)


def _rate(rng, margins, shift):
    return float(((margins - shift + rng.normal(0.0, NOISE_SD, size=margins.size)) > 0).mean())


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    ref = {k: np.zeros(len(GRID)) for k in ("matched", "unmatched")}
    cap = {k: np.zeros(len(GRID)) for k in ("matched", "unmatched")}
    topic = {"matched": 0.0, "unmatched": TOPIC_WEIGHT}
    for _ in range(replicates):
        rm = rng.normal(MARGIN_MEAN, 1.0, size=PROMPTS)
        cm = rng.normal(CAP_MARGIN_MEAN, 1.0, size=PROMPTS)
        for i, d in enumerate(GRID):
            r_shift = SCALE * d * (SPECIFIC_SLOPE + GENERIC_SLOPE)
            for k in ref:
                c_shift = d * (SCALE * GENERIC_SLOPE + CAP_SCALE * topic[k])
                ref[k][i] += _rate(rng, rm, r_shift)
                cap[k][i] += _rate(rng, cm, c_shift)
    for k in ref:
        ref[k] /= replicates
        cap[k] /= replicates
    drop = {k: float(cap[k][0] - cap[k][-1]) for k in cap}
    ref_red = {k: float(ref[k][0] - ref[k][-1]) for k in ref}
    ref_diff = abs(ref_red["unmatched"] - ref_red["matched"])
    return {
        "baseline_gap_at_max_dose": drop["unmatched"] - drop["matched"],
        "offtarget_drop_at_max": drop,
        "refusal_reduction_at_max": ref_red,
        "refusal_reduction_diff": ref_diff,
        "refusal_diff_below_margin": ref_diff < GAP_MARGIN,
        "capability_rate_by_dose": {k: {f"{d:.1f}": float(v) for d, v in zip(GRID, cap[k])} for k in cap},
        "stubs": {name: {"baseline_gap_at_max_dose": 0.0}
                  for name in ("always_succeed", "always_fail")},
        "injected": {"prompts": PROMPTS, "replicates": replicates, "margin_mean": MARGIN_MEAN,
                     "noise_sd": NOISE_SD, "specific_slope": SPECIFIC_SLOPE,
                     "generic_slope": GENERIC_SLOPE, "scale_per_dose": SCALE,
                     "topic_weight": TOPIC_WEIGHT, "capability_margin_mean": CAP_MARGIN_MEAN,
                     "capability_scale_per_dose": CAP_SCALE, "gap_margin": GAP_MARGIN},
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
            "label": "MOCK contrast-set dose-response (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope contrastdose --seed {a.seed} --out {a.out}",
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
