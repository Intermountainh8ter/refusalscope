import json

from refusalscope import parsersplit


def test_fraction_near_analytic():
    r = parsersplit.run(7, 200)
    assert 0.50 <= r["parser_attributable_fraction_at_nominal"] <= 0.63


def test_equal_parser_control_null():
    c = parsersplit.run(7, 200)["equal_parser_control"]
    lo, hi = c["fraction_ci95"]
    assert lo <= 0 <= hi


def test_stubs_null():
    assert all(v is None for v in parsersplit.run(7, 3, 100)["stubs"].values())


def test_deterministic():
    assert parsersplit.run(7, 5, 100) == parsersplit.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["parsersplit", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
