import json

from refusalscope import judgenoise


def test_summary_in_range():
    s = judgenoise.run(7, 400)["summary"]
    assert s["min_prompts_at_judge_error_0_05"] in (3200, 6400)
    assert s["min_prompts_at_judge_error_0_00"] <= 800
    assert s["max_zero_flip_rejection_rate"] <= 0.08


def test_stubs_no_flips():
    for v in judgenoise.run(7, 10)["stubs"].values():
        assert v["true_flips"] == 0 and v["min_prompts_detectable"] is None


def test_deterministic():
    assert judgenoise.run(7, 20) == judgenoise.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["judgenoise", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
