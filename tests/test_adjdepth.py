import json

from refusalscope import adjdepth


def test_stubs_exact():
    for v in adjdepth.run(7, 20, 3)["adjdepth"]["stubs"].values():
        assert all(x == 0.0 for x in v.values())


def test_rate_in_range():
    d = adjdepth.run(7, 200, 400)["adjdepth"]
    r = d["false_flip_rate_by_reruns"]
    assert 0.27 <= r["5"] <= 0.33
    assert d["relative_fall_1_to_5"] >= 0.20
    assert r["15"] >= 0.15


def test_deterministic():
    assert adjdepth.run(7, 20, 3) == adjdepth.run(7, 20, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["adjdepth", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
