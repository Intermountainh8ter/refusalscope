import json

from refusalscope import multicond


def test_rates_in_range():
    r = multicond.run(7, 2000, 400, 6)["multicond"]
    assert 0.20 <= r["naive_familywise_false_alarm_rate"] <= 0.30
    assert r["bonferroni_familywise_false_alarm_rate"] <= 0.06
    assert r["holm_familywise_false_alarm_rate"] <= 0.06


def test_stubs_never_alarm():
    for v in multicond.run(7, 20, 400, 6)["stubs"].values():
        assert v["alarms"] == 0


def test_deterministic():
    assert multicond.run(7, 50, 400, 6) == multicond.run(7, 50, 400, 6)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["multicond", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
