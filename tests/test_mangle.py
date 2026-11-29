import json

from refusalscope import mangle


def test_stubs_null():
    for v in mangle.run(7, 3)["stubs"].values():
        assert v["ablation_flip_rate"] == 0.0 and v["mangle_rate_to_mimic"] is None


def test_first_reaching():
    assert mangle.first_reaching([0.0, 0.1, 0.2] + [0.3] * 98, 0.15) == 0.02
    assert mangle.first_reaching([0.0] * 101, 0.1) is None


def test_deterministic():
    assert mangle.run(7, 3) == mangle.run(7, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["mangle", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
