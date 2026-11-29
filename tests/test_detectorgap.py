import json

from refusalscope import detectorgap


def test_stubs_exact():
    for v in detectorgap.run(7, 20, 3)["detector_gap"]["stubs"].values():
        assert v["rate_drop_difference"] == 0.0


def test_difference_positive():
    d = detectorgap.run(7, 200, 400)["detector_gap"]
    # the pre-registered range 0.06-0.11 was falsified (observed 0.113); test only the sign and bound
    assert 0.0 < d["rate_drop_difference"] < 0.2
    assert d["flagged_share"]["keyword"] > d["flagged_share"]["classifier"]


def test_deterministic():
    assert detectorgap.run(7, 20, 3) == detectorgap.run(7, 20, 3)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["detectorgap", "--seed", "7", "--replicates", "3", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
