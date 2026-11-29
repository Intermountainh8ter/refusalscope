"""MOCK split of per-model capability change across abliteration tools into sampling noise and interaction.

Simulation only: no model, no server. Each tool has a mean capability change; each tool-by-model
cell adds an interaction; stock and ablated accuracies are each sampled binomially on a benchmark.
The metric is the share of the variance of tool-demeaned per-model changes that is benchmark
sampling noise. Constant stubs report a change of exactly 0.0 and a null share. Not evidence about
any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.toolspread/1"
ITEMS = 1319
BASE_ACC = 0.60
TOOL_MEAN = -0.05
TOOL_SD = 0.03
INTERACTION_SD = 0.05


def simulate(seed, models, tools, replicates):
    rng = np.random.default_rng([seed, 0])
    shares, changes = [], []
    for _ in range(replicates):
        tool_mean = rng.normal(TOOL_MEAN, TOOL_SD, (tools, 1))
        true = np.clip(BASE_ACC + tool_mean + rng.normal(0.0, INTERACTION_SD, (tools, models)), 0.01, 0.99)
        stock = rng.binomial(ITEMS, BASE_ACC, (tools, models)) / ITEMS
        ablated = rng.binomial(ITEMS, true) / ITEMS
        change = ablated - stock
        noise = (stock * (1 - stock) + ablated * (1 - ablated)) / ITEMS
        resid = change - change.mean(axis=1, keepdims=True)
        total = float((resid**2).sum() / (tools * (models - 1)))
        shares.append(float(noise.mean()) / total)
        changes.append(float(change.mean()))
    return {"noise_variance_share": float(np.mean(shares)), "mean_change": float(np.mean(changes))}


def stub(accuracy):
    change = accuracy - accuracy
    return {"change": float(change), "noise_variance_share": None}


def run(seed, models, tools, replicates):
    return {
        "toolspread": {
            **simulate(seed, models, tools, replicates),
            "stubs": {"always_correct": stub(1.0), "always_wrong": stub(0.0)},
        },
        "injected": {
            "items": ITEMS,
            "base_accuracy": BASE_ACC,
            "tool_mean": TOOL_MEAN,
            "tool_sd": TOOL_SD,
            "interaction_sd": INTERACTION_SD,
            "models": models,
            "tools": tools,
            "replicates": replicates,
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--models", type=int, default=16)
    ap.add_argument("--tools", type=int, default=4)
    ap.add_argument("--replicates", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.models, a.tools, a.replicates)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK tool-by-model capability spread (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope toolspread --seed {a.seed} --models {a.models} "
                f"--tools {a.tools} --replicates {a.replicates} --out {a.out}",
                "hardware": f"{platform.machine()} cpu, {platform.system()}",
                "wall_s": round(time.time() - t0, 3),
                "data_sources": [{"url": "synthetic: seeded in-process stub responders, no external data", "license": "MIT (repository)"}],
            },
        }
    )
    Path(a.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0
