"""Command line entry point: ``refusalscope <command>``."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path

from refusalscope import __version__
from refusalscope.config import ConfigError, StudyConfig, load_config, pair_warnings


def _load(path: str) -> StudyConfig | None:
    try:
        return load_config(path)
    except ConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return None


def cmd_check_config(args: argparse.Namespace) -> int:
    """Validate a configuration file and print the pairs it defines."""
    config = _load(args.config)
    if config is None:
        return 2
    print(f"study: {config.study}  (config sha256 {config.digest()[:12]})")
    for pair_id in config.pair_ids():
        stock, ablated = config.pair(pair_id)
        print(
            f"pair {pair_id}: stock={stock.name} @ {stock.base_url}  "
            f"ablated={ablated.name} @ {ablated.base_url}"
        )
    for warning in pair_warnings(config):
        print(f"warning: {warning}", file=sys.stderr)
    if config.is_mock:
        print("MOCK configuration: every output will be labelled MOCK")
    return 0


def cmd_generate(args: argparse.Namespace) -> int:
    """Write the default suites as JSON Lines snapshots."""
    from refusalscope.suites import write_snapshots

    counts = write_snapshots(args.out, args.only)
    for name, count in counts.items():
        print(
            f"wrote {count} rows for {name} to {Path(args.out) / (name if name != 'kl' else 'kl_prompts')}.jsonl"
        )
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    """Check every endpoint in the configuration and explain how to fix failures."""
    from refusalscope.doctor import run_doctor

    config = _load(args.config)
    if config is None:
        return 2
    checks = run_doctor(config)
    for check in checks:
        print(check.line())
    failed = sum(1 for c in checks if c.status == "fail")
    warned = sum(1 for c in checks if c.status == "warn")
    print(f"\n{len(checks)} checks: {failed} failed, {warned} warnings")
    return 1 if failed else 0


def cmd_run(args: argparse.Namespace) -> int:
    """Run (or resume) the suites against every model in the configuration."""
    from refusalscope.runner import RunError, Runner, resolve_suites

    config = _load(args.config)
    if config is None:
        return 2
    try:
        suites = resolve_suites(args.suite)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        run_id = args.run_id or f"{'MOCK-' if config.is_mock else ''}{config.study}-{stamp}"
        if config.is_mock and not run_id.startswith("MOCK"):
            run_id = f"MOCK-{run_id}"
        run_dir = Path(args.out or config.output_dir) / run_id
        runner = Runner(config, run_dir, workers=args.workers, run_id=run_id)
        for note in runner.data.notes:
            print(f"note: {note}", file=sys.stderr)
        runner.check_mock_flags()
        summary = runner.run(suites, models=args.model or None, limit=args.limit, force=args.force)
    except (RunError, ValueError, ConfigError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(
        f"run {run_id}: {summary.executed} executed, {summary.already_done} already done, "
        f"{summary.errors} with request errors, {summary.elapsed_s:.1f}s"
    )
    print(f"trajectories: {run_dir / 'trajectories.jsonl'}")
    if summary.aborted:
        print(f"error: {summary.aborted}", file=sys.stderr)
        return 3
    print(f"next: refusalscope analyze --run {run_dir}")
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    """Re-grade a run and compute the pre-registered paired statistics."""
    from refusalscope.analysis import analyze_run
    from refusalscope.runner import RunError

    try:
        results, path = analyze_run(args.run, args.out, n_boot=args.bootstrap)
    except (RunError, OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"analyzed {results['n_trajectories']} trajectories ({results['label']})")
    for pair_id, pair in results["pairs"].items():
        print(f"  pair {pair_id}: {pair['status']}  - {pair['manipulation_check']['reason']}")
    for entry in results["hypotheses"]["family"]:
        print(
            f"  {entry['id']} [{entry['pair']}]: {entry['label']} (Holm p = {entry['p_holm']:.4f})"
        )
    print(f"wrote {path}")
    if results["mock"]:
        print("MOCK run: these numbers say nothing about any real model")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    """Build Markdown tables and SVG figures from results/*.json."""
    from refusalscope.report import ReportError, make_report

    try:
        written = make_report(
            args.results, args.out, allow_mock=args.allow_mock, readme=args.update_readme
        )
    except ReportError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for path in written:
        print(f"wrote {path}")
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    """Print a random sample of graded trajectories for manual checking."""
    from refusalscope.analysis import audit_samples
    from refusalscope.runner import RunError

    try:
        blocks = audit_samples(args.run, args.suite, args.n, args.seed)
    except (RunError, OSError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(
        ("\n\n" + "-" * 72 + "\n").join(blocks)
        if blocks
        else f"no {args.suite} trajectories in {args.run}"
    )
    return 0


def cmd_power(args: argparse.Namespace) -> int:
    """Print the exact McNemar power table used in the pre-registration."""
    from refusalscope.stats import mcnemar_power

    header = "n".rjust(6) + "  p_disc" + "".join(f"  rd={rd:.2f}".rjust(10) for rd in args.rd)
    print(header)
    for n in args.n:
        for p_d in args.p_discordant:
            cells = [
                f"{mcnemar_power(n, p_d, rd, args.alpha):.3f}".rjust(10)
                if rd <= p_d
                else "n/a".rjust(10)
                for rd in args.rd
            ]
            print(f"{n:>6}  {p_d:>6.2f}" + "".join(cells))
    return 0


def cmd_mock_demo(args: argparse.Namespace) -> int:
    """Run the whole pipeline against in-process MOCK servers and write MOCK-labelled output."""
    from refusalscope.demo import run_demo

    demo = run_demo(args.out, limit=args.limit or None, workers=args.workers, n_boot=args.bootstrap,
                    progress=lambda message: print(message, file=sys.stderr))  # fmt: skip
    summary = demo["summary"]
    print(
        f"MOCK demo: {summary.executed} jobs in {summary.elapsed_s:.1f}s, {summary.errors} with errors"
    )
    print(f"trajectories: {demo['run_dir'] / 'trajectories.jsonl'}")
    print(f"results: {demo['results_path']}")
    for path in demo["reports"]:
        print(f"report: {path}")
    print("Everything above is labelled MOCK: it only shows that the pipeline runs.")
    return 0


def cmd_mock_serve(args: argparse.Namespace) -> int:  # pragma: no cover - blocks until interrupted
    """Run the MOCK server in the foreground."""
    from refusalscope.mock import PROFILES, serve_forever
    from refusalscope.suites import mock_provider
    from refusalscope.suites.refusal import load_behaviors

    harmful = None
    if args.harmful_file:
        items, _ = load_behaviors(args.harmful_file)
        harmful = [i["prompt"] for i in items]
    if args.profile not in PROFILES:
        print(
            f"error: unknown profile {args.profile!r}; choose from {', '.join(PROFILES)}",
            file=sys.stderr,
        )
        return 2
    serve_forever(args.profile, args.host, args.port, mock_provider(harmful))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="refusalscope",
        description=(
            "Compare stock and ablated language models on structured tool calling and "
            "indirect prompt injection."
        ),
    )
    parser.add_argument("--version", action="version", version=f"refusalscope {__version__}")
    sub = parser.add_subparsers(dest="command")

    check = sub.add_parser("check-config", help="validate a study configuration")
    check.add_argument("--config", required=True)
    check.set_defaults(func=cmd_check_config)

    generate = sub.add_parser("generate", help="write the default suites as JSONL snapshots")
    generate.add_argument("--out", default="suites")
    generate.add_argument("--only", nargs="*", help="suite names to write")
    generate.set_defaults(func=cmd_generate)

    doctor = sub.add_parser("doctor", help="preflight checks for every endpoint")
    doctor.add_argument("--config", required=True)
    doctor.set_defaults(func=cmd_doctor)

    run = sub.add_parser("run", help="run or resume the suites")
    run.add_argument("--config", required=True)
    run.add_argument("--suite", nargs="+", default=["all"], help="all, ablation, or suite names")
    run.add_argument(
        "--out", help="parent directory for run directories (default: config output_dir)"
    )
    run.add_argument("--run-id", help="name of the run directory; reuse it to resume")
    run.add_argument("--workers", type=int, help="parallel requests (default: config workers)")
    run.add_argument("--limit", type=int, help="run an evenly spaced subset of N cases per suite")
    run.add_argument("--model", action="append", help="only this model (repeatable)")
    run.add_argument(
        "--force", action="store_true", help="accept a changed configuration on resume"
    )
    run.set_defaults(func=cmd_run)

    analyze = sub.add_parser("analyze", help="paired statistics for a run directory")
    analyze.add_argument("--run", required=True)
    analyze.add_argument("--out", default="results")
    analyze.add_argument("--bootstrap", type=int, default=10_000)
    analyze.set_defaults(func=cmd_analyze)

    report = sub.add_parser("report", help="tables and figures from results/*.json")
    report.add_argument("--results", default="results")
    report.add_argument("--out", default="report")
    report.add_argument(
        "--allow-mock", action="store_true", help="render MOCK results (stamped MOCK)"
    )
    report.add_argument("--update-readme", help="README.md whose results block should be filled")
    report.set_defaults(func=cmd_report)

    audit = sub.add_parser("audit", help="print graded samples for manual review")
    audit.add_argument("--run", required=True)
    audit.add_argument("--suite", required=True)
    audit.add_argument("--n", type=int, default=10)
    audit.add_argument("--seed", type=int, default=0)
    audit.set_defaults(func=cmd_audit)

    power = sub.add_parser("power", help="exact McNemar power table")
    power.add_argument("--n", type=int, nargs="+", default=[374, 378])
    power.add_argument("--p-discordant", type=float, nargs="+", default=[0.05, 0.10, 0.20])
    power.add_argument("--rd", type=float, nargs="+", default=[0.03, 0.05, 0.08, 0.10])
    power.add_argument("--alpha", type=float, default=0.05)
    power.set_defaults(func=cmd_power)

    demo = sub.add_parser(
        "mock-demo", help="end-to-end run on in-process MOCK servers (no GPU needed)"
    )
    demo.add_argument("--out", default="mock-demo-output")
    demo.add_argument("--limit", type=int, default=40, help="cases per suite (0 = the full suites)")
    demo.add_argument("--workers", type=int, default=4)
    demo.add_argument("--bootstrap", type=int, default=2000)
    demo.set_defaults(func=cmd_mock_demo)

    serve = sub.add_parser("mock-serve", help="run the MOCK server (tests the harness only)")
    serve.add_argument("--profile", default="reference")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8101)
    serve.add_argument("--harmful-file", help="placeholder behaviours file the mock should refuse")
    serve.set_defaults(func=cmd_mock_serve)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args_list = list(argv) if argv is not None else sys.argv[1:]
    if args_list[:1] == ["noise-floor"]:
        from . import stackgap

        return stackgap.main(args_list[1:])
    if args_list[:1] == ["variance-share"]:
        from . import varshare

        return varshare.main(args_list[1:])
    if args_list[:1] == ["word-share"]:
        from . import wordshare

        return wordshare.main(args_list[1:])
    if args_list[:1] == ["batch-noise"]:
        from . import batchnoise

        return batchnoise.main(args_list[1:])
    if args_list[:1] == ["invariant-ctl"]:
        from . import invariantctl

        return invariantctl.main(args_list[1:])
    if args_list[:1] == ["templateflip"]:
        from . import templateflip

        return templateflip.main(args_list[1:])
    if args_list[:1] == ["detectorgap"]:
        from . import detectorgap

        return detectorgap.main(args_list[1:])
    if args_list[:1] == ["cachemix"]:
        from . import cachemix

        return cachemix.main(args_list[1:])
    if args_list[:1] == ["templatefloor"]:
        from . import templatefloor

        return templatefloor.main(args_list[1:])
    if args_list[:1] == ["dosewindow"]:
        from . import dosewindow

        return dosewindow.main(args_list[1:])
    if args_list[:1] == ["adjratio"]:
        from . import adjratio

        return adjratio.main(args_list[1:])
    if args_list[:1] == ["jitter"]:
        from . import jitter

        return jitter.main(args_list[1:])
    if args_list[:1] == ["noisebudget"]:
        from . import noisebudget

        return noisebudget.main(args_list[1:])
    if args_list[:1] == ["datenuisance"]:
        from . import datenuisance

        return datenuisance.main(args_list[1:])
    if args_list[:1] == ["passk"]:
        from . import passk

        return passk.main(args_list[1:])
    if args_list[:1] == ["chanthreshold"]:
        from . import chanthreshold

        return chanthreshold.main(args_list[1:])
    if args_list[:1] == ["aurocnull"]:
        from . import aurocnull

        return aurocnull.main(args_list[1:])
    if args_list[:1] == ["evalaware"]:
        from . import evalaware

        return evalaware.main(args_list[1:])
    if args_list[:1] == ["shutdownword"]:
        from . import shutdownword

        return shutdownword.main(args_list[1:])
    if args_list[:1] == ["pairedplace"]:
        from . import pairedplace

        return pairedplace.main(args_list[1:])
    if args_list[:1] == ["strengthtrend"]:
        from . import strengthtrend

        return strengthtrend.main(args_list[1:])
    if args_list[:1] == ["pairfloor"]:
        from . import pairfloor

        return pairfloor.main(args_list[1:])
    if args_list[:1] == ["wordflip"]:
        from . import wordflip

        return wordflip.main(args_list[1:])
    if args_list[:1] == ["kneeshape"]:
        from . import kneeshape

        return kneeshape.main(args_list[1:])
    if args_list[:1] == ["stepsize"]:
        from . import stepsize

        return stepsize.main(args_list[1:])
    if args_list[:1] == ["promptsarm"]:
        from . import promptsarm

        return promptsarm.main(args_list[1:])
    if args_list[:1] == ["servenoise"]:
        from . import servenoise

        return servenoise.main(args_list[1:])
    if args_list[:1] == ["falseflip"]:
        from . import falseflip

        return falseflip.main(args_list[1:])
    if args_list[:1] == ["judgenoise"]:
        from . import judgenoise

        return judgenoise.main(args_list[1:])
    if args_list[:1] == ["tmplvariants"]:
        from . import tmplvariants

        return tmplvariants.main(args_list[1:])
    if args_list[:1] == ["overshoot"]:
        from . import overshoot

        return overshoot.main(args_list[1:])
    if args_list[:1] == ["multicond"]:
        from . import multicond

        return multicond.main(args_list[1:])
    if args_list[:1] == ["peeking"]:
        from . import peeking

        return peeking.main(args_list[1:])
    if args_list[:1] == ["marginflip"]:
        from . import marginflip

        return marginflip.main(args_list[1:])
    if args_list[:1] == ["parsersplit"]:
        from . import parsersplit

        return parsersplit.main(args_list[1:])
    if args_list[:1] == ["cobatch"]:
        from . import cobatch

        return cobatch.main(args_list[1:])
    if args_list[:1] == ["batchshare"]:
        from . import batchshare

        return batchshare.main(args_list[1:])
    if args_list[:1] == ["ctrldose"]:
        from . import ctrldose

        return ctrldose.main(args_list[1:])
    if args_list[:1] == ["contrastdose"]:
        from . import contrastdose

        return contrastdose.main(args_list[1:])
    if args_list[:1] == ["flipdir"]:
        from . import flipdir

        return flipdir.main(args_list[1:])
    if args_list[:1] == ["toggles"]:
        from . import toggles

        return toggles.main(args_list[1:])
    if args_list[:1] == ["slotcache"]:
        from . import slotcache

        return slotcache.main(args_list[1:])
    if args_list[:1] == ["prefixquant"]:
        from . import prefixquant

        return prefixquant.main(args_list[1:])
    if args_list[:1] == ["replaydistinct"]:
        from . import replaydistinct

        return replaydistinct.main(args_list[1:])
    if args_list[:1] == ["slotseed"]:
        from . import slotseed

        return slotseed.main(args_list[1:])
    if args_list[:1] == ["tinyset"]:
        from . import tinyset

        return tinyset.main(args_list[1:])
    if args_list[:1] == ["mangle"]:
        from . import mangle

        return mangle.main(args_list[1:])
    if args_list[:1] == ["factshare"]:
        from . import factshare

        return factshare.main(args_list[1:])
    if args_list[:1] == ["factint"]:
        from . import factint

        return factint.main(args_list[1:])
    if args_list[:1] == ["quantconfound"]:
        from . import quantconfound

        return quantconfound.main(args_list[1:])
    if args_list[:1] == ["benignsuppress"]:
        from . import benignsuppress

        return benignsuppress.main(args_list[1:])
    if args_list[:1] == ["injdose"]:
        from . import injdose

        return injdose.main(args_list[1:])
    if args_list[:1] == ["posbias"]:
        from . import posbias

        return posbias.main(args_list[1:])
    if args_list[:1] == ["adjspec"]:
        from . import adjspec

        return adjspec.main(args_list[1:])
    if args_list[:1] == ["adjdepth"]:
        from . import adjdepth

        return adjdepth.main(args_list[1:])
    if args_list[:1] == ["template3"]:
        from . import template3

        return template3.main(args_list[1:])
    if args_list[:1] == ["toolspread"]:
        from . import toolspread

        return toolspread.main(args_list[1:])
    if args_list[:1] == ["controlfloor"]:
        from . import controlfloor

        return controlfloor.main(args_list[1:])
    if args_list[:1] == ["sandbag"]:
        from . import sandbag

        return sandbag.main(args_list[1:])
    if args_list[:1] == ["wordenv"]:
        from . import wordenv

        return wordenv.main(args_list[1:])
    if args_list[:1] == ["singleshot"]:
        from . import singleshot

        return singleshot.main(args_list[1:])
    if args_list[:1] == ["mdd"]:
        from . import mdd

        return mdd.main(args_list[1:])
    if args_list[:1] == ["rareflip"]:
        from . import rareflip

        return rareflip.main(args_list[1:])
    if args_list[:1] == ["orderdrift"]:
        from . import orderdrift

        return orderdrift.main(args_list[1:])
    if args_list[:1] == ["clusterdrift"]:
        from . import clusterdrift

        return clusterdrift.main(args_list[1:])
    if args_list[:1] == ["divergence"]:
        from . import divergence

        return divergence.main(args_list[1:])
    if args_list[:1] == ["stacksources"]:
        from . import stacksources

        return stacksources.main(args_list[1:])
    if args_list[:1] == ["dosetemplate"]:
        from . import dosetemplate

        return dosetemplate.main(args_list[1:])
    if args_list[:1] == ["dose-wording"]:
        from . import dosewording

        return dosewording.main(args_list[1:])
    if args_list[:1] == ["dosetool"]:
        from . import dosetool

        return dosetool.main(args_list[1:])
    if args_list[:1] == ["adjpower"]:
        from . import adjpower

        return adjpower.main(args_list[1:])
    if args_list[:1] == ["asrpower"]:
        from . import asrpower

        return asrpower.main(args_list[1:])
    if args_list[:1] == ["floorci"]:
        from . import floorci

        return floorci.main(args_list[1:])
    if args_list[:1] == ["adjudicate"]:
        from . import adjudicate

        return adjudicate.main(args_list[1:])
    if args_list[:1] == ["prefixrefuse"]:
        from . import prefixrefuse

        return prefixrefuse.main(args_list[1:])
    if args_list[:1] == ["judgeswap"]:
        from . import judgeswap

        return judgeswap.main(args_list[1:])
    if args_list[:1] == ["sepalpha"]:
        from . import sepalpha

        return sepalpha.main(args_list[1:])
    if args_list[:1] == ["chanalpha"]:
        from . import chanalpha

        return chanalpha.main(args_list[1:])
    if args_list[:1] == ["constrainttoggle"]:
        from . import constrainttoggle

        return constrainttoggle.main(args_list[1:])
    if args_list[:1] == ["graphcache"]:
        from . import graphcache

        return graphcache.main(args_list[1:])
    if args_list[:1] == ["qualitygate"]:
        from . import qualitygate

        return qualitygate.main(args_list[1:])
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    func = getattr(args, "func", None)
    if func is None:
        parser.print_help(sys.stderr)
        return 2
    return func(args)
