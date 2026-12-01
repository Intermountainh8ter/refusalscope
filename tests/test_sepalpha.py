import json

from refusalscope import sepalpha


def test_window_width():
    r = sepalpha.run(7, 100)["dose_response"]
    assert r["injection_separation"] == 0.2
    assert r["validity_separation"] == 0.5
    assert 0.2 <= r["window_width"] <= 0.4


def test_stubs_null():
    for v in sepalpha.run(7, 3, 50)["stubs"].values():
        assert v["separation"] is None


def test_deterministic():
    assert sepalpha.run(7, 5, 100) == sepalpha.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["sepalpha", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
