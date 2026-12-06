import json

from refusalscope import evalaware


def test_echo_and_never_aware():
    s = evalaware.run(7, 1000)["summary"]
    assert 0.57 <= s["echo_responder_mean_flag_gap"] <= 0.63
    assert s["echo_responder_rejection_rate"] >= 0.95
    assert abs(s["never_aware_mean_flag_gap"]) <= 0.01
    assert s["never_aware_rejection_rate"] <= 0.08


def test_deterministic():
    assert evalaware.run(7, 20) == evalaware.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-evalaware-flip-floor-stub.json"
    assert cli.main(["evalaware", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
