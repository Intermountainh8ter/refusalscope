import json

from refusalscope import factint


def test_stubs_null():
    for v in factint.run(7, 3)["variance_share"]["stubs"].values():
        assert v["total_ss"] == 0.0 and v["interaction_share"] is None


def test_shares_sum_to_one():
    d = factint.run(7, 20)["variance_share"]
    assert abs(d["interaction"] + d["main_effects"] - 1.0) < 1e-9


def test_deterministic():
    assert factint.run(7, 3) == factint.run(7, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["factint", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
