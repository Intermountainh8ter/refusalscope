import json

from refusalscope import replaydistinct


def test_cache_off_is_zero_and_on_matches_analytic():
    r = replaydistinct.run(7, 50)["replay"]
    assert r["distinct_share_cache_off"] == 0.0
    assert abs(r["distinct_share_cache_on"] - r["analytic_distinct_share_cache_on"]) < 0.03


def test_stubs_zero_distinct():
    for v in replaydistinct.run(7, 3, 50)["stubs"].values():
        assert v["distinct_prompts"] == 0


def test_deterministic():
    assert replaydistinct.run(7, 5, 100) == replaydistinct.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["replaydistinct", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
