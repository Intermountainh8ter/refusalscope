import json

from refusalscope import tinyset


def test_fisher_exact():
    assert abs(tinyset.fisher_p(5, 5, 0, 5) - 2 / 252) < 1e-12
    assert abs(tinyset.fisher_p(3, 5, 3, 5) - 1.0) < 1e-9


def test_equal_arms_no_power(monkeypatch):
    monkeypatch.setattr(tinyset, "P_OMITTED", tinyset.P_STOCK)
    assert tinyset.run(7, 300)["power"]["n5"] <= 0.05


def test_stubs_zero():
    for v in tinyset.run(7, 20)["stubs"].values():
        assert v["power"] == 0.0 and v["false_positive_rate"] == 0.0


def test_deterministic():
    assert tinyset.run(7, 20) == tinyset.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["tinyset", "--seed", "7", "--replicates", "5", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
