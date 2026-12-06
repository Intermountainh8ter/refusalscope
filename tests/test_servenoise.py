import json

from refusalscope import servenoise


def test_offset_inflates_false_detection():
    s = servenoise.run(7, 1000)["summary"]
    assert 0.26 <= s["null_rejection_rate_n3200"] <= 0.38
    assert s["null_rejection_rate_n800"] > 0.15
    for n in servenoise.GRID:
        assert s[f"zero_offset_rejection_rate_n{n}"] <= 0.08
        assert s[f"constant_stub_rejection_rate_n{n}"] == 0


def test_deterministic():
    assert servenoise.run(7, 20) == servenoise.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-servenoise-flip-floor-stub.json"
    assert cli.main(["servenoise", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
