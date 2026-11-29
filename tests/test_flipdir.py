import json

from refusalscope import flipdir


def test_sign_test_exact():
    assert flipdir.sign_test_p(15, 30) == 1.0
    assert abs(flipdir.sign_test_p(0, 4) - 0.125) < 1e-12
    assert flipdir.sign_test_p(0, 0) == 1.0


def test_stubs_zero_flips():
    for v in flipdir.run(7, 20)["stubs"].values():
        assert v["flips"] == 0 and v["false_positive_rate"] == 0.0


def test_no_planted_no_power(monkeypatch):
    monkeypatch.setattr(flipdir, "PLANTED_SHARE", 0.0)
    assert flipdir.run(7, 300)["flip_direction"]["power_directional_at_30_flips"] <= 0.08


def test_deterministic():
    assert flipdir.run(7, 20) == flipdir.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["flipdir", "--seed", "7", "--replicates", "5", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
