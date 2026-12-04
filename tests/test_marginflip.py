import json

from refusalscope import marginflip


def test_ratio_near_analytic():
    r = marginflip.run(7, 200)["margin_flip"]
    assert 2.6 <= r["refusal_over_capability_ratio"] <= 3.3
    assert r["ratio_ci95"][0] > 1


def test_stubs_null():
    for v in marginflip.run(7, 3, 100)["stubs"].values():
        assert v["flips"] == 0 and v["ratio"] is None


def test_deterministic():
    assert marginflip.run(7, 5, 100) == marginflip.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["marginflip", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
