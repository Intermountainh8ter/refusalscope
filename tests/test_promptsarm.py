import json

from refusalscope import promptsarm


def test_minimum_counts_and_null():
    s = promptsarm.run(7, 1000)["summary"]
    assert 44 <= s["min_prompts_per_arm_large_shift"] <= 64
    assert 440 <= s["min_prompts_per_arm_small_shift"] <= 700
    assert s["null_max_rejection_rate"] <= 0.10


def test_deterministic():
    assert promptsarm.run(7, 20) == promptsarm.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-promptsarm-flip-floor-stub.json"
    assert cli.main(["promptsarm", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
