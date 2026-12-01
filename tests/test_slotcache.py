import json

from refusalscope import slotcache


def test_arm_probability():
    assert abs(slotcache.arm_probability() - 0.02) < 1e-12
    assert slotcache.arm_probability(0.004) > 0.02


def test_stubs_zero_flips():
    for v in slotcache.run(7, 5, 500)["stubs"].values():
        assert v["flips"] == 0 and v["interaction_net_flip_rate"] is None


def test_no_interaction_null(monkeypatch):
    monkeypatch.setattr(slotcache, "INTERACTION_EXTRA", 0.0)
    s = slotcache.run(7, 100, 20000)["slot_cache"]
    assert abs(s["interaction_net_flip_rate"]) < 0.001


def test_deterministic():
    assert slotcache.run(7, 5, 500) == slotcache.run(7, 5, 500)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["slotcache", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
