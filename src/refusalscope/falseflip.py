"""MOCK falseflip: false refusal-label flips in a no-change control from judge error alone.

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

SCHEMA = "refusalscope.falseflip/1"
N_PROMPTS = 55
JUDGE_ERRORS = [0.0, 0.02, 0.05, 0.10]
FLIP_THRESHOLD = 5


def _flips(rng, err, n, controls):
    """False flips per control: identical output, two independent symmetric judge errors."""
    truth = rng.random((controls, n)) < 0.5
    a = truth ^ (rng.random((controls, n)) < err)
    b = truth ^ (rng.random((controls, n)) < err)
    return (a != b).sum(axis=1)


def run(seed, controls):
    rng = np.random.default_rng(seed)
    false_flip = {}
    for e in JUDGE_ERRORS:
        f = _flips(rng, e, N_PROMPTS, controls)
        tag = f"{e:.2f}".replace(".", "_")
        false_flip[f"mean_count_n55_judge_error_{tag}"] = float(f.mean())
        false_flip[f"share_at_least_{FLIP_THRESHOLD}_judge_error_{tag}"] = float(
            (f >= FLIP_THRESHOLD).mean()
        )
        false_flip[f"analytic_mean_judge_error_{tag}"] = 2 * e * (1 - e) * N_PROMPTS
    # a constant responder gives one label for every output; with no judge error nothing flips
    stubs = {name: {"flips": 0} for name in ("constant_refusal", "constant_comply")}
    return {
        "false_flip": false_flip,
        "stubs": stubs,
        "injected": {"controls": controls, "prompts": N_PROMPTS, "judge_errors": JUDGE_ERRORS},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--controls", type=int, default=2000)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.controls)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK false label flips in a no-change control (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope falseflip --seed {a.seed} "
                            f"--out {a.out}"),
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
