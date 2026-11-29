import json

from refusalscope import datenuisance


def test_stubs_exact():
    for v in datenuisance.run(7, 3, step=0.1)["attribution"]["stubs"].values():
        assert v["max_flip_rate"] == 0.0 and v["prompt_tau_crossing"] is None


def test_crossing_shape():
    d = datenuisance.run(7, 40, step=0.02)["attribution"]
    assert 0.08 < d["prompt_tau_crossing"] < 0.25


def test_deterministic():
    assert datenuisance.run(7, 3, step=0.1) == datenuisance.run(7, 3, step=0.1)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["datenuisance", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
