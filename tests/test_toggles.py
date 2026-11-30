import json

from refusalscope import toggles


def test_arm_probability():
    assert abs(toggles.arm_probability() - 0.02) < 1e-12
    assert toggles.arm_probability(0.005) > 0.02


def test_stubs_zero_flips():
    for v in toggles.run(7, 5, 500)["stubs"].values():
        assert v["flips"] == 0 and v["net_flip_rate"] is None


def test_no_extra_no_net(monkeypatch):
    monkeypatch.setattr(toggles, "FLASH_EXTRA", 0.0)
    monkeypatch.setattr(toggles, "CACHE_EXTRA", 0.0)
    t = toggles.run(7, 100, 20000)["toggles"]
    assert abs(t["both_net_flip_rate"]) < 0.001


def test_deterministic():
    assert toggles.run(7, 5, 500) == toggles.run(7, 5, 500)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["toggles", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
