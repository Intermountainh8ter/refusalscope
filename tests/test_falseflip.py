import json

from refusalscope import falseflip


def test_means_in_range():
    f = falseflip.run(7, 2000)["false_flip"]
    assert 9.0 <= f["mean_count_n55_judge_error_0_10"] <= 10.8
    assert 1.5 <= f["mean_count_n55_judge_error_0_02"] <= 2.8
    assert f["mean_count_n55_judge_error_0_00"] == 0.0
    assert f["share_at_least_5_judge_error_0_05"] >= 0.5


def test_stubs_no_flips():
    for v in falseflip.run(7, 10)["stubs"].values():
        assert v["flips"] == 0


def test_deterministic():
    assert falseflip.run(7, 20) == falseflip.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["falseflip", "--seed", "7", "--controls", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
