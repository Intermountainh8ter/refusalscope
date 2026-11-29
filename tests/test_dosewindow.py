import json

from refusalscope import dosewindow


def test_stubs_exact():
    for v in dosewindow.run(7, 20, 3)["dosewindow"]["stubs"].values():
        assert v["safe_window_width"] == 0.0


def test_width_shape():
    w = dosewindow.run(7, 300, 50)["dosewindow"]["safe_window_width"]
    assert 0.0 < w < 0.5


def test_deterministic():
    assert dosewindow.run(7, 20, 3) == dosewindow.run(7, 20, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["dosewindow", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
