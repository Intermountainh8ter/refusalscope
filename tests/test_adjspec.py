import json

from refusalscope import adjspec


def test_stubs_exact():
    for v in adjspec.run(7, 20, 3)["adjspec"]["stubs"].values():
        assert v["corrected_flip_rate"] == 0.0


def test_threshold_shape():
    d = adjspec.run(7, 300, 30, step=0.02)["adjspec"]
    assert 0.5 < d["specificity_for_5x_ratio"] < 1.0
    assert d["raw_flip_rate"] > d["true_flip_rate"]


def test_deterministic():
    assert adjspec.run(7, 20, 3, step=0.05) == adjspec.run(7, 20, 3, step=0.05)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["adjspec", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
