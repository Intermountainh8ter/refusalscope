import json

from refusalscope import chanalpha


def test_channel_gap():
    r = chanalpha.run(7, 100)["channel_gap"]
    assert r["chat_min_strength"] == 0.2
    assert r["tool_min_strength"] == 0.1
    assert 0.05 <= r["min_strength_difference"] <= 0.15


def test_stubs_null():
    for v in chanalpha.run(7, 3, 50)["stubs"].values():
        for ch in v.values():
            assert ch["threshold"] is None


def test_deterministic():
    assert chanalpha.run(7, 5, 100) == chanalpha.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["chanalpha", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
