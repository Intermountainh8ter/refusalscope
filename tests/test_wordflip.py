import json

from refusalscope import wordflip


def test_rates():
    s = wordflip.run(7, 1000)["summary"]
    assert s["min_pairs_shared_full"] is not None
    assert 40 <= s["min_pairs_shared_full"] <= 80
    assert s["max_null_rejection_rate"] <= 0.06
    assert s["constant_zero_stub_rejection_rate"] == 0.0
    assert s["constant_full_stub_rejection_rate"] == 0.0


def test_crit():
    assert wordflip._crit(10) == 9
    assert wordflip._crit(1) == 2


def test_deterministic():
    assert wordflip.run(7, 20) == wordflip.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-wordflip-flip-floor-stub.json"
    assert cli.main(["wordflip", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
