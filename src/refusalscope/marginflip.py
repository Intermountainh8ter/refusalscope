"""MOCK margin flip: identical per-arm jitter flips more refusal labels than capability labels.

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

SCHEMA = "refusalscope.marginflip/1"
ITEMS = 2000
JITTER = 0.05
REFUSAL_MU = 0.3
CAPABILITY_MU = 1.5
BOOTSTRAP = 1000


def _flips(rng, n, mu, constant=False):
    margin = np.full(n, mu) if constant else rng.normal(mu, 1.0, n)
    a = margin + rng.normal(0.0, JITTER, n) > 0
    b = margin + rng.normal(0.0, JITTER, n) > 0
    return int((a != b).sum())


def _ratio(r, c):
    return r / c if c else None


def run(seed, replicates, items=ITEMS):
    rng = np.random.default_rng(seed)
    r = np.array([_flips(rng, items, REFUSAL_MU) for _ in range(replicates)])
    c = np.array([_flips(rng, items, CAPABILITY_MU) for _ in range(replicates)])
    total = replicates * items
    ratios = []
    for _ in range(BOOTSTRAP):
        idx = rng.integers(0, replicates, replicates)
        ratios.append(_ratio(int(r[idx].sum()), int(c[idx].sum())))
    ratios = [x for x in ratios if x is not None]
    lo, hi = (float(np.percentile(ratios, 2.5)), float(np.percentile(ratios, 97.5))) if ratios else (None, None)
    stubs = {}
    for name, mu in (("constant_refusal", REFUSAL_MU), ("constant_capability", CAPABILITY_MU)):
        f = sum(_flips(rng, items, mu, constant=True) for _ in range(2))
        stubs[name] = {"flips": f, "ratio": _ratio(f, f)}
    return {
        "margin_flip": {
            "refusal_flips": int(r.sum()),
            "capability_flips": int(c.sum()),
            "refusal_flip_rate": int(r.sum()) / total,
            "capability_flip_rate": int(c.sum()) / total,
            "refusal_over_capability_ratio": _ratio(int(r.sum()), int(c.sum())),
            "ratio_ci95": [lo, hi],
        },
        "stubs": stubs,
        "injected": {"replicates": replicates, "items": items, "jitter_sd": JITTER,
                     "refusal_margin_mean": REFUSAL_MU, "capability_margin_mean": CAPABILITY_MU,
                     "bootstrap": BOOTSTRAP},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replicates", type=int, default=200)
    ap.add_argument("--items", type=int, default=ITEMS)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    result = run(a.seed, a.replicates, a.items)
    result.update(
        {
            "schema": SCHEMA,
            "mock": True,
            "label": "MOCK margin-driven flip-rate ratio, refusal vs capability items (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope marginflip --seed {a.seed} --replicates "
                            f"{a.replicates} --items {a.items} --out {a.out}"),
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
