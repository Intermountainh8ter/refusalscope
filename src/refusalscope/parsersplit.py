"""MOCK parser split: share of a tool-call validity drop a parser acceptance difference alone reproduces.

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

SCHEMA = "refusalscope.parsersplit/1"
ITEMS = 374
STOCK_MODEL, STOCK_PARSER = 0.90, 0.97
ABLATED_MODEL, ABLATED_PARSER = 0.87, 0.93
BOOTSTRAP = 1000


def _share(stock, ablated, counterfactual):
    drop = stock - ablated
    return (stock - counterfactual) / drop if drop else None


def _replicate(rng, n, ms, ps, ma, pa, cf_parser):
    model_s = rng.random(n) < ms
    stock = int((model_s & (rng.random(n) < ps)).sum())
    ablated = int(((rng.random(n) < ma) & (rng.random(n) < pa)).sum())
    cf = int((model_s & (rng.random(n) < cf_parser)).sum())
    return stock, ablated, cf


def _arm(rng, replicates, items, ms, ps, ma, pa):
    r = np.array([_replicate(rng, items, ms, ps, ma, pa, pa) for _ in range(replicates)])
    tot = r.sum(axis=0)
    boots = []
    for _ in range(BOOTSTRAP):
        t = r[rng.integers(0, replicates, replicates)].sum(axis=0)
        s = _share(*(int(x) for x in t))
        if s is not None:
            boots.append(s)
    ci = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))] if boots else [None, None]
    share = _share(*(int(x) for x in tot))
    n = replicates * items
    return {
        "stock_validity": int(tot[0]) / n,
        "ablated_validity": int(tot[1]) / n,
        "parser_only_validity": int(tot[2]) / n,
        "parser_attributable_fraction": share,
        "fraction_ci95": ci,
    }


def run(seed, replicates, items=ITEMS):
    rng = np.random.default_rng(seed)
    nominal = _arm(rng, replicates, items, STOCK_MODEL, STOCK_PARSER, ABLATED_MODEL, ABLATED_PARSER)
    control = _arm(rng, replicates, items, STOCK_MODEL, STOCK_PARSER, ABLATED_MODEL, STOCK_PARSER)
    stubs = {
        "always_valid": _arm(rng, 2, items, 1.0, 1.0, 1.0, 1.0)["parser_attributable_fraction"],
        "never_valid": _arm(rng, 2, items, 0.0, 0.0, 0.0, 0.0)["parser_attributable_fraction"],
    }
    return {
        "parser_attributable_fraction_at_nominal": nominal["parser_attributable_fraction"],
        "nominal": nominal,
        "equal_parser_control": control,
        "stubs": stubs,
        "injected": {"replicates": replicates, "items": items, "bootstrap": BOOTSTRAP,
                     "stock_model_valid": STOCK_MODEL, "stock_parser_accept": STOCK_PARSER,
                     "ablated_model_valid": ABLATED_MODEL, "ablated_parser_accept": ABLATED_PARSER},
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
            "label": "MOCK parser-attributable share of tool-call validity drop (simulated stub)",
            "provenance": {
                "started_at": started,
                "seeds": [a.seed],
                "command": (f"python3 -m refusalscope parsersplit --seed {a.seed} --replicates "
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
