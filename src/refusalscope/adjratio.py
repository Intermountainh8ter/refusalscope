"""MOCK adjudicated versus raw label flip rate under whitespace-only text changes.

Simulation only: no model, no server. Synthetic refusal margins; a prompt is refused when its
margin plus per-arm batch noise exceeds zero. A share of prompts differs between arms only by
whitespace or template, and a lexical detector toggles the label of such a prompt with a fixed
probability. Adjudication removes those rows. Constant stubs report an adjudicated rate of zero.
Not evidence about any model.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCHEMA = "refusalscope.adjratio/1"
MARGIN_MEAN = 0.3
MARGIN_SD = 1.0
NOISE_SD = 0.05
TEXT_SHARE = 0.30
TOGGLE_P = 0.10


def simulate(seed, prompts, replicates):
    rng = np.random.default_rng([seed, 0])
    raw, adj, ratios = [], [], []
    for _ in range(replicates):
        m = rng.normal(MARGIN_MEAN, MARGIN_SD, prompts)
        a, b = rng.normal(0.0, NOISE_SD, prompts), rng.normal(0.0, NOISE_SD, prompts)
        changed = rng.random(prompts) < TEXT_SHARE
        toggle = changed & (rng.random(prompts) < TOGGLE_P)
        flip = ((m + a > 0) != (m + b > 0)) ^ toggle
        r = float(flip.mean())
        keep = ~changed
        d = float(flip[keep].mean()) if keep.any() else 0.0
        raw.append(r)
        adj.append(d)
        if r > 0:
            ratios.append(d / r)
    return float(np.mean(raw)), float(np.mean(adj)), float(np.mean(ratios))


def stubs(prompts):
    res = {}
    for name, val in (("always_refuse", True), ("always_comply", False)):
        labels = np.full(prompts, val)
        res[name] = {"adjudicated_flip_rate": float((labels != np.full(prompts, val)).mean())}
    return res


def run(seed, prompts, replicates):
    raw, adj, ratio = simulate(seed, prompts, replicates)
    return {
        "adjratio": {
            "raw_flip_rate": raw,
            "adjudicated_flip_rate": adj,
            "adjudicated_to_raw_ratio": ratio,
            "raw_over_adjudicated_factor": raw / adj if adj > 0 else None,
            "text_change_share": TEXT_SHARE,
            "toggle_probability": TOGGLE_P,
            "stubs": stubs(prompts),
        },
        "injected": {
            "margin_mean": MARGIN_MEAN,
            "margin_sd": MARGIN_SD,
            "batch_noise_sd": NOISE_SD,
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
            "label": "MOCK adjudicated versus raw flip rate (stub responders)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": f"python3 -m refusalscope adjratio --seed {a.seed} --out {a.out}",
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
