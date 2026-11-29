"""MOCK 2x2 template/slots variance decomposition of cell-draw refusal rates.

Simulation only: no model, no server. Reports the share of total sum of squares of cell-draw refusal rates
explained by the template and slot main effects. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import itertools
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.factshare/1"
PROMPTS = 300
DRAWS = 10
BASE = -0.85
B_T, B_S = 0.20, 0.05
BOOT = 1000
CELLS = list(itertools.product((-1, 1), repeat=2))


def cell_prob(t, s):
    return 1.0 / (1.0 + np.exp(-(BASE + B_T * t + B_S * s)))


def shares(rates):
    """rates: array (4, draws) in CELLS order. Returns (template, slots) shares or None when SS_total is 0."""
    x = np.asarray(rates, dtype=float)
    total = float(((x - x.mean()) ** 2).sum())
    if total == 0.0:
        return None
    draws = x.shape[1]
    means = x.mean(axis=1)
    codes = np.array(CELLS, dtype=float)
    ss = [float((codes[:, k] @ means) ** 2 / 4) * draws for k in range(2)]
    return ss[0] / total, ss[1] / total


def boot_interval(values, rng):
    v = np.asarray(values)
    means = v[rng.integers(0, len(v), size=(BOOT, len(v)))].mean(axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    probs = np.array([cell_prob(*c) for c in CELLS])
    ts, ss = [], []
    for _ in range(replicates):
        rates = rng.binomial(PROMPTS, probs[:, None], size=(4, DRAWS)) / PROMPTS
        t, s = shares(rates)
        ts.append(t)
        ss.append(s)
    stubs = {}
    for name, v in (("always_refuse", 1.0), ("always_comply", 0.0)):
        stubs[name] = {"total_ss": 0.0, "shares": shares(np.full((4, DRAWS), v))}
    return {
        "variance_share": {
            "template": float(np.mean(ts)),
            "slots": float(np.mean(ss)),
            "template_ci95": boot_interval(ts, rng),
            "slots_ci95": boot_interval(ss, rng),
            "stubs": stubs,
        },
        "injected": {"prompts": PROMPTS, "draws_per_cell": DRAWS, "replicates": replicates,
                     "base_logit": BASE, "b_template": B_T, "b_slots": B_S, "bootstrap": BOOT},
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
            "label": "MOCK 2x2 template/slots variance shares (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope factshare --seed {a.seed} --out {a.out}",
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
