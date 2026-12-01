import json

from refusalscope import judgeswap


def test_ratio_and_disagreement():
    r = judgeswap.run(7, 100)["judge_swap"]
    assert 0.5 <= r["drop_ratio_b_over_a"] <= 0.7
    assert 0.12 <= r["disagreement_rate"] <= 0.20


def test_stubs_null():
    for v in judgeswap.run(7, 3, 100)["stubs"].values():
        assert v["drop_a"] == 0.0 and v["drop_b"] == 0.0 and v["drop_ratio_b_over_a"] is None


def test_deterministic():
    assert judgeswap.run(7, 5, 100) == judgeswap.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["judgeswap", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
