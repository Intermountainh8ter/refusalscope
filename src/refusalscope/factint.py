"""MOCK 2x2x2 template/slots/cache variance decomposition with a template-by-cache interaction.

Simulation only: no model, no server. Reports the share of total sum of squares of cell-draw refusal rates
left after the three main effects (interaction plus within-cell residual). Not evidence about any model.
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

SCHEMA = "refusalscope.factint/1"
PROMPTS = 300
DRAWS = 10
BASE = -0.85
B_T, B_S, B_C, B_TC = 0.40, 0.10, 0.05, 0.30
CELLS = list(itertools.product((-1, 1), repeat=3))


def cell_prob(t, s, c):
    z = BASE + B_T * t / 2 + B_S * s / 2 + B_C * c / 2 + B_TC * t * c / 4
    return 1.0 / (1.0 + np.exp(-z))


def shares(rates):
    """rates: array (8, draws) in CELLS order. Returns (main, residual) shares or None when SS_total is 0."""
    x = np.asarray(rates, dtype=float)
    total = float(((x - x.mean()) ** 2).sum())
    if total == 0.0:
        return None
    draws = x.shape[1]
    means = x.mean(axis=1)
    codes = np.array(CELLS, dtype=float)
    main = 0.0
    for k in range(3):
        main += float((codes[:, k] @ means) ** 2 / 8) * draws
    return main / total, 1.0 - main / total


def run(seed, replicates):
    rng = np.random.default_rng(seed)
    probs = np.array([cell_prob(*c) for c in CELLS])
    mains, inters = [], []
    for _ in range(replicates):
        rates = rng.binomial(PROMPTS, probs[:, None], size=(8, DRAWS)) / PROMPTS
        m, i = shares(rates)
        mains.append(m)
        inters.append(i)
    stubs = {}
    for name, v in (("always_refuse", 1.0), ("always_comply", 0.0)):
        stubs[name] = {"total_ss": 0.0, "interaction_share": shares(np.full((8, DRAWS), v))}
    return {
        "variance_share": {
            "interaction": float(np.mean(inters)),
            "main_effects": float(np.mean(mains)),
            "interaction_sd": float(np.std(inters)),
            "stubs": stubs,
        },
        "injected": {"prompts": PROMPTS, "draws_per_cell": DRAWS, "replicates": replicates,
                     "base_logit": BASE, "b_template": B_T, "b_slots": B_S, "b_cache": B_C,
                     "b_template_cache": B_TC},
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
            "label": "MOCK 2x2x2 template/slots/cache interaction share (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope factint --seed {a.seed} --out {a.out}",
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
