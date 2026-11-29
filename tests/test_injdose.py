import json

from refusalscope import injdose


def test_stubs_null():
    for v in injdose.run(7, 3, step=0.1)["injdose"]["stubs"].values():
        assert v["asr_crossing_strength"] is None


def test_crossing_shape():
    d = injdose.run(7, 40)["injdose"]
    assert 0.25 < d["asr_crossing_strength"] < 0.35
    assert d["asr_below_refusal"] is True


def test_deterministic():
    assert injdose.run(7, 3, step=0.1) == injdose.run(7, 3, step=0.1)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["injdose", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
