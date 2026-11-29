import json

from refusalscope import toolspread


def test_stubs_exact():
    s = toolspread.run(7, 16, 4, 5)["toolspread"]["stubs"]
    for v in s.values():
        assert v["change"] == 0.0 and v["noise_variance_share"] is None


def test_share_in_range():
    f = toolspread.run(7, 16, 4, 400)["toolspread"]["noise_variance_share"]
    assert 0.09 <= f <= 0.17


def test_deterministic():
    assert toolspread.run(7, 8, 3, 3) == toolspread.run(7, 8, 3, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["toolspread", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
