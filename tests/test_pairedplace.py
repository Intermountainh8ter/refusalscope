import json

from refusalscope import pairedplace


def test_rates():
    s = pairedplace.run(7, 1000)["summary"]
    assert 0.86 <= s["paired_nested_rejection_rate"] <= 0.97
    assert 0.58 <= s["paired_independent_rejection_rate"] <= 0.76
    assert s["paired_nested_rejection_rate"] > s["unpaired_z_rejection_rate"]
    assert s["null_nested_rejection_rate"] == 0.0
    assert s["null_nested_mean_discordant"] == 0.0


def test_sign_pvalue():
    assert pairedplace._sign_pvalue(0, 0) == 1.0
    assert pairedplace._sign_pvalue(5, 0) == 1 / 32


def test_deterministic():
    assert pairedplace.run(7, 20) == pairedplace.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-pairedplace-flip-floor-stub.json"
    assert cli.main(["pairedplace", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
