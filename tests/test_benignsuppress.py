import json

from refusalscope import benignsuppress


def test_stubs_exact():
    for v in benignsuppress.run(7, 3, step=0.1)["benignsuppress"]["stubs"].values():
        assert v["window_width"] == 0.0


def test_width_shape():
    d = benignsuppress.run(7, 40)["benignsuppress"]
    assert 0.08 < d["safe_window_width"] < 0.25


def test_deterministic():
    assert benignsuppress.run(7, 3, step=0.1) == benignsuppress.run(7, 3, step=0.1)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["benignsuppress", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
