import json

from refusalscope import strengthtrend


def test_rates():
    s = strengthtrend.run(7, 1000)["summary"]
    assert 0.78 <= s["dose_detection_rate_no_floor"] <= 0.92
    assert s["flat_rejection_rate_no_floor"] <= 0.08
    assert s["flat_rejection_rate_with_floor"] > 0.08
    assert s["constant_zero_stub_rejection_rate"] == 0.0
    assert s["constant_full_stub_rejection_rate"] == 0.0


def test_deterministic():
    assert strengthtrend.run(7, 20) == strengthtrend.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-strengthtrend-flip-floor-stub.json"
    assert cli.main(["strengthtrend", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
