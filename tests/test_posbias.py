import json

from refusalscope import posbias


def test_stubs_exact():
    for v in posbias.run(7, 3, step=0.1)["posbias"]["stubs"].values():
        assert v["apparent_gap"] == 0.0


def test_threshold_shape():
    d = posbias.run(7, 40, step=0.02)["posbias"]
    assert 0.05 < d["min_bias_for_80pct_power"] < 0.25
    assert d["counterbalanced_rejection_rate_at_max_bias"] < 0.3


def test_deterministic():
    assert posbias.run(7, 3, step=0.1) == posbias.run(7, 3, step=0.1)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["posbias", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
