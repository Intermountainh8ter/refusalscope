import json

from refusalscope import templatefloor


def test_stubs_exact():
    for v in templatefloor.run(7, 20, 3)["templatefloor"]["stubs"].values():
        assert v["batch_flip_rate"] == 0.0 and v["template_flip_rate"] == 0.0
        assert v["shift_for_3x_batch_floor"] is None


def test_shift_in_range():
    d = templatefloor.run(7, 300, 400)["templatefloor"]
    assert 0.14 <= d["shift_for_3x_batch_floor"] <= 0.20


def test_deterministic():
    assert templatefloor.run(7, 20, 3) == templatefloor.run(7, 20, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["templatefloor", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
