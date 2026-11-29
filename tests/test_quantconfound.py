import json

from refusalscope import quantconfound


def test_stubs_exact():
    for v in quantconfound.run(7, 3, step=0.1)["confound"]["stubs"].values():
        assert v["max_flip_rate_ablated"] == 0.0 and v["max_flip_rate_quant"] == 0.0


def test_crossing_shape():
    d = quantconfound.run(7, 40, step=0.02)["confound"]
    assert 0.05 <= d["min_strength_above_quant"] <= 0.25


def test_deterministic():
    assert quantconfound.run(7, 3, step=0.1) == quantconfound.run(7, 3, step=0.1)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["quantconfound", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
