import json

from refusalscope import ctrldose


def test_stubs_null():
    for v in ctrldose.run(7, 3)["stubs"].values():
        assert v["control_absorbed_share"] is None and v["separation_strength"] is None


def test_first_separated():
    import numpy as np

    a = np.linspace(0, 1, 11)
    assert ctrldose.first_separated(a, a * 0.5, 0.2) == 0.4
    assert ctrldose.first_separated(a, a, 0.1) is None


def test_deterministic():
    assert ctrldose.run(7, 3) == ctrldose.run(7, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["ctrldose", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
