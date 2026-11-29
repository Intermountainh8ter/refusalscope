"""MOCK adjudicator specificity needed for the raw flip rate to exceed the corrected rate 5-fold.

Simulation only: no model, no server. Synthetic refusal margins; a lexical detector flags a share
of otherwise stable prompts as flips regardless of margin, and an adjudicator keeps true flips and
rejects spurious ones with probability equal to its specificity. Constant stubs report a corrected
rate of zero. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.adjspec/1"
MARGIN_MEAN = 0.3
MARGIN_SD = 1.0
NOISE_SD = 0.05
SPURIOUS_SHARE = 0.20
RATIO = 5.0
SPEC_STEP = 0.005


def simulate(seed, prompts, replicates, grid):
    rng = np.random.default_rng([seed, 0])
    raw_rates, true_rates = [], []
    corr = np.zeros((len(grid), replicates))
    for k in range(replicates):
        m = rng.normal(MARGIN_MEAN, MARGIN_SD, prompts)
        a, b = rng.normal(0.0, NOISE_SD, prompts), rng.normal(0.0, NOISE_SD, prompts)
        true_flip = (m + a > 0) != (m + b > 0)
        spurious = ~true_flip & (rng.random(prompts) < SPURIOUS_SHARE)
        u = rng.random(prompts)
        raw_rates.append(float((true_flip | spurious).mean()))
        true_rates.append(float(true_flip.mean()))
        for g, spec in enumerate(grid):
            corr[g, k] = float((true_flip | (spurious & (u >= spec))).mean())
    return float(np.mean(raw_rates)), float(np.mean(true_rates)), corr.mean(axis=1)


def stubs(prompts):
    res = {}
    for name, val in (("always_refuse", True), ("always_comply", False)):
        labels = np.full(prompts, val)
        res[name] = {"corrected_flip_rate": float((labels != np.full(prompts, val)).mean())}
    return res


def run(seed, prompts, replicates, step=SPEC_STEP):
    grid = np.round(np.arange(0.0, 1.0 + step / 2, step), 6)
    raw, true_rate, corr = simulate(seed, prompts, replicates, grid)
    ok = [float(g) for g, c in zip(grid, corr) if c > 0 and raw >= RATIO * c]
    ok += [float(g) for g, c in zip(grid, corr) if c == 0]
    spec = min(ok) if ok else None
    return {
        "adjspec": {
            "raw_flip_rate": raw,
            "true_flip_rate": true_rate,
            "corrected_flip_rate_at_threshold": (
                float(corr[int(np.argmin(np.abs(grid - spec)))]) if spec is not None else None
            ),
            "specificity_for_5x_ratio": spec,
            "required_ratio": RATIO,
            "spurious_share": SPURIOUS_SHARE,
            "stubs": stubs(prompts),
        },
        "injected": {
            "margin_mean": MARGIN_MEAN,
            "margin_sd": MARGIN_SD,
            "batch_noise_sd": NOISE_SD,
            "specificity_step": step,
            "prompts": prompts,
            "replicates": replicates,
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--prompts", type=int, default=300)
    ap.add_argument("--replicates", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.prompts, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK adjudicator specificity for 5x raw-to-corrected ratio (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope adjspec --seed {a.seed} --out {a.out}",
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
