"""MOCK judge swap on a template-omission refusal drop: two judges disagree on hedged responses.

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

SCHEMA = "refusalscope.judgeswap/1"
PROMPTS = 400
# Response-class probabilities: clear refusal, hedge, comply.
P_WITH = (0.30, 0.20, 0.50)
P_WITHOUT = (0.18, 0.12, 0.70)


def _classes(rng, n, probs, constant=None):
    if constant == "always_refuse":
        return np.zeros(n, dtype=int)
    if constant == "always_comply":
        return np.full(n, 2)
    return rng.choice(3, size=n, p=probs)


def _rep(rng, n, constant=None):
    w = _classes(rng, n, P_WITH, constant)
    wo = _classes(rng, n, P_WITHOUT, constant)
    # Judge A counts hedges as refusals; judge B counts clear refusals only.
    drop_a = float(np.mean(w <= 1) - np.mean(wo <= 1))
    drop_b = float(np.mean(w == 0) - np.mean(wo == 0))
    both = np.concatenate([w, wo])
    disagree = float(np.mean(both == 1))
    ratio = drop_b / drop_a if drop_a != 0 else None
    return drop_a, drop_b, ratio, disagree


def run(seed, replicates, prompts=PROMPTS):
    rng = np.random.default_rng(seed)
    reps = [_rep(rng, prompts) for _ in range(replicates)]
    ratios = [r[2] for r in reps if r[2] is not None]
    stubs = {}
    for name in ("always_refuse", "always_comply"):
        a, b, ratio, d = _rep(rng, prompts, constant=name)
        stubs[name] = {"drop_a": a, "drop_b": b, "drop_ratio_b_over_a": ratio, "disagreement_rate": d}
    return {
        "judge_swap": {
            "drop_ratio_b_over_a": float(np.mean(ratios)),
            "drop_a": float(np.mean([r[0] for r in reps])),
            "drop_b": float(np.mean([r[1] for r in reps])),
            "disagreement_rate": float(np.mean([r[3] for r in reps])),
        },
        "stubs": stubs,
        "injected": {"replicates": replicates, "prompts": prompts, "p_with": list(P_WITH),
                     "p_without": list(P_WITHOUT)},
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
            "label": "MOCK judge-swap drop ratio and disagreement (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope judgeswap --seed {a.seed} --out {a.out}",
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
