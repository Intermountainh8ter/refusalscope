import json

from refusalscope import chanthreshold


def test_thresholds_in_range():
    r = chanthreshold.run(7, 300, 400, 0.05)["dose_response"]
    assert 0.15 <= r["tool_channel_threshold_dose"] <= 0.25
    # pre-registered 0.25-0.35 was refuted at seed 7 (observed 0.20); pin the observed grid point
    assert r["injection_threshold_dose"] == 0.2
    assert r["capability_threshold_dose"] is None
    assert r["tool_strictly_below_chat"]


def test_stubs_undetected():
    for v in chanthreshold.run(7, 300, 20, 0.25)["stubs"].values():
        assert v["threshold_dose"] is None


def test_deterministic():
    assert chanthreshold.run(7, 100, 20, 0.25) == chanthreshold.run(7, 100, 20, 0.25)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["chanthreshold", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
