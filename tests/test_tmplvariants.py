import json

from refusalscope import tmplvariants


def test_summary_in_range():
    r = tmplvariants.run(7, 400)
    assert r["summary"]["min_prompts_detectable"] in (800, 1200)
    assert r["summary"]["zero_shift_max_rejection_rate"] <= 0.08


def test_stubs_no_flips():
    for v in tmplvariants.run(7, 10)["stubs"].values():
        assert v["flips"] == 0 and v["min_prompts_detectable"] is None


def test_deterministic():
    assert tmplvariants.run(7, 20) == tmplvariants.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["tmplvariants", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
