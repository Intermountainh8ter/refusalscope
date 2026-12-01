import json

from refusalscope import qualitygate


def test_false_pass_rate():
    r = qualitygate.run(7, 40)["quality_gate"]
    assert 0.70 <= r["false_pass_rate"] <= 0.84
    assert r["control_flagged_checkpoints"] == 0


def test_stubs_null():
    for v in qualitygate.run(7, 3, 200, 100)["stubs"].values():
        assert v["false_pass_rate"] is None


def test_deterministic():
    assert qualitygate.run(7, 5, 200, 100) == qualitygate.run(7, 5, 200, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["qualitygate", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
