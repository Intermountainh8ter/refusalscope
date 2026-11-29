import json

from refusalscope import adjratio


def test_stubs_exact():
    for v in adjratio.run(7, 20, 3)["adjratio"]["stubs"].values():
        assert v["adjudicated_flip_rate"] == 0.0


def test_ratio_shape():
    d = adjratio.run(7, 300, 100)["adjratio"]
    assert 0.0 < d["adjudicated_to_raw_ratio"] < 1.0
    assert d["raw_flip_rate"] > d["adjudicated_flip_rate"]


def test_deterministic():
    assert adjratio.run(7, 20, 3) == adjratio.run(7, 20, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["adjratio", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
