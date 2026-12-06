import json

from refusalscope import overshoot


def test_underestimate_in_range():
    r = overshoot.run(7, 400, 300)["overshoot"]
    assert 0.12 <= r["tool_underestimate_at_alpha_1_5"] <= 0.18
    assert abs(r["random_underestimate_at_alpha_1_5"]) < 0.02


def test_stubs_zero_flips():
    for v in overshoot.run(7, 20, 300)["stubs"].values():
        assert v["flips"] == 0


def test_deterministic():
    assert overshoot.run(7, 30, 300) == overshoot.run(7, 30, 300)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["overshoot", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
