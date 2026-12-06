import json

from refusalscope import peeking


def test_rates_in_range():
    r = peeking.run(7, 2000, 400, 8)["peeking"]
    assert 0.14 <= r["naive_false_alarm_rate"] <= 0.22
    assert 0.03 <= r["single_look_false_alarm_rate"] <= 0.07
    assert r["bonferroni_false_alarm_rate"] <= 0.06


def test_stubs_never_alarm():
    for v in peeking.run(7, 20, 400, 8)["stubs"].values():
        assert v["alarms"] == 0


def test_deterministic():
    assert peeking.run(7, 50, 400, 8) == peeking.run(7, 50, 400, 8)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["peeking", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
