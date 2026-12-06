import json

from refusalscope import kneeshape


def test_rates():
    s = kneeshape.run(7, 1000)["summary"]
    # Pre-registered range 0.65 to 0.88 and gap of at least 0.03 were both refuted at seed 7.
    assert s["trend_power_last_step_rise"] > 0.88
    assert s["contrast_minus_trend_power"] < 0.03
    assert s["trend_flat_rejection_rate"] <= 0.08
    assert s["contrast_flat_rejection_rate"] <= 0.08
    assert s["constant_zero_stub_rejection_rate"] == 0.0
    assert s["constant_full_stub_rejection_rate"] == 0.0


def test_deterministic():
    assert kneeshape.run(7, 20) == kneeshape.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-kneeshape-flip-floor-stub.json"
    assert cli.main(["kneeshape", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
