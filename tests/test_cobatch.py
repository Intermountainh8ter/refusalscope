import json

from refusalscope import cobatch


def test_shared_share_near_analytic():
    r = cobatch.run(7, 200)
    s = r["co_flip"]["share_of_refusal_flips_with_capability_flip"]
    c = r["control"]["share_of_refusal_flips_with_capability_flip"]
    assert 0.25 <= s <= 0.39
    assert 0.010 <= c <= 0.045
    assert s >= 8 * c


def test_stubs_null():
    for v in cobatch.run(7, 3, 100)["stubs"].values():
        assert v["refusal_flips"] == 0 and v["share_of_refusal_flips_with_capability_flip"] is None


def test_deterministic():
    assert cobatch.run(7, 5, 100) == cobatch.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["cobatch", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
