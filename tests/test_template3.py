import json

from refusalscope import template3


def test_mcnemar_exact():
    assert template3.mcnemar_p(0, 0) == 1.0
    assert abs(template3.mcnemar_p(0, 5) - 2 / 32) < 1e-12
    assert template3.mcnemar_p(3, 3) == 1.0


def test_stubs_zero_and_unflagged():
    for s in template3.stubs(20).values():
        assert s["refusal_share_difference"] == 0.0 and s["flagged"] is False


def test_deterministic_and_shape():
    a = template3.run(7, 30, 3)
    assert a == template3.run(7, 30, 3)
    assert len(a["template3"]["raw_string"]["power_by_repeats"]) == template3.MAX_REPEATS


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["template3", "--seed", "7", "--prompts", "20", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
