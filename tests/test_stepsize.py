import json

from refusalscope import stepsize


def test_rates():
    s = stepsize.run(7, 1000)["summary"]
    assert s["min_detectable_rise_no_floor"] in (0.03, 0.04)
    assert s["flat_rejection_rate_with_floor"] > 0.08
    capped = s["min_detectable_rise_with_floor_capped"]
    assert capped is None or capped > s["min_detectable_rise_no_floor"]
    assert s["constant_zero_stub_rejection_rate"] == 0.0
    assert s["constant_full_stub_rejection_rate"] == 0.0


def test_deterministic():
    assert stepsize.run(7, 20) == stepsize.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-stepsize-flip-floor-stub.json"
    assert cli.main(["stepsize", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
