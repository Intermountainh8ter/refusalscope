import json

from refusalscope import contrastdose


def test_stubs_zero_gap():
    for v in contrastdose.run(7, 3)["stubs"].values():
        assert v["baseline_gap_at_max_dose"] == 0.0


def test_no_topic_no_gap(monkeypatch):
    monkeypatch.setattr(contrastdose, "TOPIC_WEIGHT", 0.0)
    assert abs(contrastdose.run(7, 20)["baseline_gap_at_max_dose"]) < 0.02


def test_deterministic():
    assert contrastdose.run(7, 3) == contrastdose.run(7, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["contrastdose", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
