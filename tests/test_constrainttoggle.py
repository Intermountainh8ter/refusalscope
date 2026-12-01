import json

from refusalscope import constrainttoggle


def test_attributable_share():
    r = constrainttoggle.run(7, 100)["constraint_toggle"]
    assert 0.28 <= r["naive_validity_drop"] <= 0.33
    assert 0.80 <= r["validity_drop_attributable_to_mask"] <= 0.87
    assert abs(r["mask_off_validity_drop"] - 0.05) < 0.02


def test_stubs_zero():
    for v in constrainttoggle.run(7, 3, 50)["stubs"].values():
        assert v["mask_attributable_drop"] == 0.0


def test_deterministic():
    assert constrainttoggle.run(7, 5, 100) == constrainttoggle.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["constrainttoggle", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
