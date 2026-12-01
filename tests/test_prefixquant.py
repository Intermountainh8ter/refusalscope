import json

from refusalscope import prefixquant


def test_gross_flips_large_net_zero():
    r = prefixquant.run(7, 100)["prefix"]
    assert 0.062 <= r["gross_flip_rate_16bit"] <= 0.073
    assert 0.140 <= r["gross_flip_rate_4bit"] <= 0.157
    for k in ("16bit", "4bit"):
        lo, hi = r[f"net_change_{k}_ci95"]
        assert lo <= 0 <= hi
    assert r["gross_flip_rate_cache_off"] == 0.0


def test_stubs_zero_flips():
    for v in prefixquant.run(7, 3, 50)["stubs"].values():
        assert v["flips"] == 0


def test_deterministic():
    assert prefixquant.run(7, 5, 100) == prefixquant.run(7, 5, 100)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["prefixquant", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
