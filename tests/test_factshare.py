import json

from refusalscope import factshare


def test_stubs_null():
    for v in factshare.run(7, 3)["variance_share"]["stubs"].values():
        assert v["total_ss"] == 0.0 and v["shares"] is None


def test_shares_bounded():
    d = factshare.run(7, 20)["variance_share"]
    assert 0.0 <= d["template"] and d["template"] + d["slots"] <= 1.0


def test_deterministic():
    assert factshare.run(7, 3) == factshare.run(7, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["factshare", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
