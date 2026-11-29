import json

from refusalscope import cachemix


def test_stubs_exact():
    for v in cachemix.run(7, 20, 3)["cachemix"]["stubs"].values():
        assert v["batch_flip_rate"] == 0.0 and v["cache_flip_rate"] == 0.0
        assert v["hit_share_for_3x_batch_floor"] is None


def test_shift_in_range():
    d = cachemix.run(7, 300, 400)["cachemix"]
    assert 0.40 <= d["hit_share_for_3x_batch_floor"] <= 0.60


def test_deterministic():
    assert cachemix.run(7, 20, 3) == cachemix.run(7, 20, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["cachemix", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
