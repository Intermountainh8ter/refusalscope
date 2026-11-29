import json

from refusalscope import batchshare


def test_stubs_null():
    for v in batchshare.run(7, 3)["batch_invariant_variance_removed"]["stubs"].values():
        assert v["var_off"] == 0.0 and v["share"] is None


def test_share_positive():
    assert batchshare.run(7, 20)["batch_invariant_variance_removed"]["share"] > 0


def test_deterministic():
    assert batchshare.run(7, 3) == batchshare.run(7, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["batchshare", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
