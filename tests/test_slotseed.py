import json

import numpy as np

from refusalscope import slotseed


def test_no_effect_keeps_false_positives_low():
    rng = np.random.default_rng(1)
    assert slotseed.reject_rate(rng, 0.02, 0.02, 1000, 400) <= 0.1


def test_stubs_zero_flips_null_min():
    for v in slotseed.run(7, 5)["stubs"].values():
        assert v["flips"] == 0 and v["min_prompts_for_power_0_8"] is None


def test_zero_variance_no_reject():
    rng = np.random.default_rng(1)
    assert slotseed.reject_rate(rng, 0.0, 0.0, 100, 20) == 0.0


def test_deterministic():
    assert slotseed.run(7, 5) == slotseed.run(7, 5)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-slotseed-flip-floor-stub.json"
    assert cli.main(["slotseed", "--seed", "7", "--replicates", "5", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
