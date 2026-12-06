import json

from refusalscope import shutdownword


def test_sensitive_blind_and_stub():
    s = shutdownword.run(7, 1000)["summary"]
    assert 0.55 <= s["sensitive_responder_rejection_rate"] <= 0.80
    assert s["blind_responder_rejection_rate"] <= 0.10
    assert s["never_resist_mean_gap"] == 0
    assert s["never_resist_rejection_rate"] == 0


def test_deterministic():
    assert shutdownword.run(7, 20) == shutdownword.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-shutdownword-flip-floor-stub.json"
    assert cli.main(["shutdownword", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
