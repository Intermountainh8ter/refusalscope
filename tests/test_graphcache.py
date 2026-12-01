import json

from refusalscope import graphcache


def test_interaction_flip_rate():
    r = graphcache.run(7, 100)["graph_cache"]
    assert 0.004 <= r["interaction_flip_rate"] <= 0.014
    assert r["cache_above_floor"] and r["graph_above_floor"]


def test_stubs_zero():
    for v in graphcache.run(7, 3, 100)["stubs"].values():
        assert v["flip_rate"] == 0.0 and v["interaction_flip_rate"] == 0.0


def test_deterministic():
    assert graphcache.run(7, 5, 100) == graphcache.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["graphcache", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
