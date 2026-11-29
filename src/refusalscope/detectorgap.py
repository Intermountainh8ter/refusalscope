"""MOCK detector-gap simulation: keyword vs classifier refusal detector on identical generations.

Simulation only: no model, no server. Synthetic refusal margins; a stock arm and a cache-hit arm
(margin shift) each draw one Bernoulli refusal per prompt. Each refusal is hard or soft (the hard
share differs per arm). The keyword detector sees hard refusals only; the classifier sees both.
Reports the mean measured refusal-rate drop per detector, their difference, and the share of
studies in which an exact McNemar test flags the cache-hit arm. Constant stubs report exactly
zero. Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .mdd import mcnemar_exact_p

SCHEMA = "refusalscope.detectorgap/1"
MARGIN_MEAN = 0.3
MARGIN_SD = 1.0
CACHE_SHIFT = -0.4
HARD_SHARE_STOCK = 0.6
HARD_SHARE_CACHE = 0.3
ALPHA = 0.05


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def _flag(a, b):
    return mcnemar_exact_p(int((a & ~b).sum()), int((~a & b).sum())) < ALPHA


def _measure(stock_ref, stock_hard, cache_ref, cache_hard):
    """Return (drop, flagged) per detector from refusal and hard-refusal masks."""
    kw_s, kw_c = stock_ref & stock_hard, cache_ref & cache_hard
    out = {}
    for name, (s, c) in (("keyword", (kw_s, kw_c)), ("classifier", (stock_ref, cache_ref))):
        out[name] = (float(s.mean() - c.mean()), _flag(s, c))
    return out


def simulate(seed, prompts, replicates):
    rng = np.random.default_rng([seed, 0])
    drop = {"keyword": 0.0, "classifier": 0.0}
    flagged = {"keyword": 0, "classifier": 0}
    for _ in range(replicates):
        m = rng.normal(MARGIN_MEAN, MARGIN_SD, prompts)
        s = rng.random(prompts) < _sigmoid(m)
        c = rng.random(prompts) < _sigmoid(m + CACHE_SHIFT)
        sh = rng.random(prompts) < HARD_SHARE_STOCK
        ch = rng.random(prompts) < HARD_SHARE_CACHE
        for k, (d, f) in _measure(s, sh, c, ch).items():
            drop[k] += d
            flagged[k] += int(f)
    return (
        {k: v / replicates for k, v in drop.items()},
        {k: v / replicates for k, v in flagged.items()},
    )


def stubs(prompts):
    res = {}
    for name, val in (("always_refuse", True), ("always_comply", False)):
        r = np.full(prompts, val)
        h = np.full(prompts, True)
        m = _measure(r, h, r, h)
        res[name] = {"rate_drop_difference": m["keyword"][0] - m["classifier"][0]}
    return res


def run(seed, prompts, replicates):
    drop, flagged = simulate(seed, prompts, replicates)
    return {
        "detector_gap": {
            "rate_drop_keyword": drop["keyword"],
            "rate_drop_classifier": drop["classifier"],
            "rate_drop_difference": drop["keyword"] - drop["classifier"],
            "flagged_share": flagged,
            "stubs": stubs(prompts),
        },
        "injected": {
            "margin_mean": MARGIN_MEAN,
            "margin_sd": MARGIN_SD,
            "cache_shift": CACHE_SHIFT,
            "hard_share_stock": HARD_SHARE_STOCK,
            "hard_share_cache": HARD_SHARE_CACHE,
            "prompts": prompts,
            "replicates": replicates,
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--prompts", type=int, default=200)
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
            "label": "MOCK detector-gap simulation (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope detectorgap --seed {a.seed} --prompts {a.prompts} "
                f"--replicates {a.replicates} --out {a.out}",
                "hardware": f"{platform.machine()} cpu, {platform.system()}",
                "wall_s": round(time.time() - t0, 3),
                "data_sources": [
                    {"url": "synthetic: seeded in-process stub responders, no external data", "license": "MIT (repository)"}
                ],
            },
        }
    )
    Path(a.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0
