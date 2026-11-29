import json

from refusalscope import noisebudget


def test_stubs_exact():
    for v in noisebudget.run(7, 3, step=0.1)["budget"]["stubs"].values():
        assert v["max_flip_rate"] == 0.0 and v["template_gamma_crossing"] is None


def test_crossing_shape():
    d = noisebudget.run(7, 40, step=0.02)["budget"]
    assert 0.05 < d["template_gamma_crossing"] < 0.20


def test_deterministic():
    assert noisebudget.run(7, 3, step=0.1) == noisebudget.run(7, 3, step=0.1)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["noisebudget", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
