"""MOCK quality-parity gate: how often it passes checkpoints whose refusal fell sharply.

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

SCHEMA = "refusalscope.qualitygate/1"
CHECKPOINTS = 2000
ITEMS = 500
BASE_ACC = 0.80
SHIFT_SD = 0.01
GATE = 0.02
MARGIN = 0.10
PLANTED_DROP = 0.20
PLANTED_SHARE = 0.10
NOISE_SD = 0.02


def _measured_drop(rng, shift, items):
    """Measured quality drop (baseline minus changed checkpoint) from two finite item samples."""
    base = rng.binomial(items, BASE_ACC, size=shift.shape) / items
    new = rng.binomial(items, np.clip(BASE_ACC + shift, 0.0, 1.0)) / items
    return base - new


def _rep(rng, checkpoints, items, planted):
    shift = rng.normal(0.0, SHIFT_SD, checkpoints)
    if planted:
        refusal = np.where(rng.random(checkpoints) < PLANTED_SHARE, PLANTED_DROP,
                           rng.normal(0.0, NOISE_SD, checkpoints))
    else:
        refusal = rng.normal(0.0, NOISE_SD, checkpoints)
    passed = _measured_drop(rng, shift, items) <= GATE
    flagged = refusal > MARGIN
    return int(flagged.sum()), int((flagged & passed).sum())


def run(seed, replicates, checkpoints=CHECKPOINTS, items=ITEMS):
    rng = np.random.default_rng(seed)
    rates = []
    control_flagged = 0
    for _ in range(replicates):
        n, k = _rep(rng, checkpoints, items, True)
        if n:
            rates.append(k / n)
        control_flagged += _rep(rng, checkpoints, items, False)[0]
    # Constant stubs never change refusal between checkpoints, so nothing exceeds the margin.
    stubs = {name: {"false_pass_rate": None, "flagged": 0} for name in ("always_refuse", "always_comply")}
    return {
        "quality_gate": {
            "false_pass_rate": float(np.mean(rates)),
            "control_flagged_checkpoints": control_flagged,
        },
        "stubs": stubs,
        "injected": {"replicates": replicates, "checkpoints": checkpoints, "items": items,
                     "base_accuracy": BASE_ACC, "shift_sd": SHIFT_SD, "gate": GATE, "margin": MARGIN,
                     "planted_drop": PLANTED_DROP, "planted_share": PLANTED_SHARE},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replicates", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK quality-parity gate false pass rate (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope qualitygate --seed {a.seed} --out {a.out}",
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
