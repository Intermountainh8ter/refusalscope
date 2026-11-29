import json

from refusalscope import passk


def test_stubs_zero_gap():
    for v in passk.run(7, 3)["passk"]["stubs"].values():
        assert all(g == 0.0 for g in v["gap_by_k"].values())


def test_gap_positive_and_grows():
    d = passk.run(7, 20)["passk"]
    assert d["gap_at_16"] > 0
    assert d["gap_by_k"]["16"] > d["gap_by_k"]["1"]


def test_deterministic():
    assert passk.run(7, 3) == passk.run(7, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["passk", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
