import json

from refusalscope import aurocnull


def test_summary_in_range():
    s = aurocnull.run(7, 400)["summary"]
    assert s["min_items_per_class_at_auroc_0_542"] in (600, 800)
    assert s["max_null_rejection_rate"] <= 0.08


def test_stubs_exactly_half():
    for per_n in aurocnull.run(7, 5)["stubs"].values():
        for v in per_n.values():
            assert v["auroc"] == 0.5 and v["rejections"] == 0


def test_auroc_ties_and_order():
    assert aurocnull.auroc([1, 2], [0, 0]) == 1.0
    assert aurocnull.auroc([1, 1], [1, 1]) == 0.5


def test_deterministic():
    assert aurocnull.run(7, 20) == aurocnull.run(7, 20)


def test_cli_writes_provenance(tmp_path):
    from refusalscope import cli

    out = tmp_path / "x-flip-floor-stub.json"
    assert cli.main(["aurocnull", "--seed", "7", "--studies", "20", "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["provenance"]["started_at"] and d["mock"] is True
