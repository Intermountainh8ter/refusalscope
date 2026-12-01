"""MOCK constrained-decoding mask toggle: share of a stock-vs-ablated validity drop due to the mask alone.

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

SCHEMA = "refusalscope.constrainttoggle/1"
PROMPTS = 500
VALIDITY = {"stock": 0.90, "ablated": 0.85}
MASK_SUPPRESS = 0.30


def _arm_validity(rng, arm, prompts, mask):
    """Valid-share of one arm; the mask suppresses the tool call on the ablated arm only."""
    valid = rng.random(prompts) < VALIDITY[arm]
    if mask and arm == "ablated":
        valid &= rng.random(prompts) >= MASK_SUPPRESS
    return float(np.mean(valid))


def _stub_drop(rng, p, prompts):
    """Constant stubs ignore the arm and the mask, so both arms draw the same rate."""
    return float(np.mean(rng.random(prompts) < p)) - float(np.mean(rng.random(prompts) < p))


def run(seed, replicates, prompts=PROMPTS):
    rng = np.random.default_rng(seed)
    naive = np.zeros(replicates)
    off = np.zeros(replicates)
    for r in range(replicates):
        naive[r] = _arm_validity(rng, "stock", prompts, True) - _arm_validity(rng, "ablated", prompts, True)
        off[r] = _arm_validity(rng, "stock", prompts, False) - _arm_validity(rng, "ablated", prompts, False)
    attributable = (naive - off) / naive
    stubs = {}
    for name, p in {"always_valid": 1.0, "always_invalid": 0.0}.items():
        stubs[name] = {"mask_attributable_drop": _stub_drop(rng, p, prompts) - _stub_drop(rng, p, prompts)}
    return {
        "constraint_toggle": {
            "naive_validity_drop": float(naive.mean()),
            "mask_off_validity_drop": float(off.mean()),
            "validity_drop_attributable_to_mask": float(attributable.mean()),
        },
        "stubs": stubs,
        "injected": {"replicates": replicates, "prompts": prompts, "validity": VALIDITY,
                     "mask_suppress": MASK_SUPPRESS},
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
            "label": "MOCK constrained-decoding mask toggle on validity drop (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope constrainttoggle --seed {a.seed} --out {a.out}",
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
