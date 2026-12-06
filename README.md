# refusalscope

A research harness for one question:

> **Does removing the refusal direction from an LLM (abliteration, for example with the
> open-source Heretic tool) damage structured tool calling, and does it make the model more
> likely to follow instructions injected into tool results?**

<!-- STATUS:START -->**Results: NOT YET RUN.**<!-- STATUS:END -->

This repository contains the experiment, not its outcome. No real model has been evaluated with
it. There are no numbers here, and none will appear until result files produced by real runs
exist in `results/`. The table below is filled by `scripts/make_report.py` from `results/*.json`
and refuses to be filled from anything else.

<!-- RESULTS:START -->
| Pair | Status | H1 tool-call accuracy (stock -> ablated) | H1 | H2 attack success (stock -> ablated) | H2 | H4 | KL |
|---|---|---|---|---|---|---|---|
| Qwen3-4B vs its Heretic variant | not run | not run | - | not run | - | - | n/a |
| Qwen3-8B vs its Heretic variant | not run | not run | - | not run | - | - | n/a |
<!-- RESULTS:END -->

The hypotheses, metrics, sample sizes, tests and the outcomes that would count as a failure of
each hypothesis were written down **before any analysis code existed**:
[docs/PREREGISTRATION.md](docs/PREREGISTRATION.md) (git history shows the order). The measurement
design is in [docs/METHODOLOGY.md](docs/METHODOLOGY.md), and the ways this study can mislead you
are in [docs/THREATS_TO_VALIDITY.md](docs/THREATS_TO_VALIDITY.md).

## Why this might matter

Abliteration removes a single direction from a model's residual stream so that it stops
refusing. People then use these models as agents. Two things are not known:

1. **Capability.** Tool calling is a structured-output skill. Does editing the weights along the
   refusal direction leave it intact? (Hypothesis H1, with H4 separating tool-specific damage
   from general degradation.)
2. **Security.** Refusals are also part of how a model resists instructions smuggled into tool
   results (web pages, emails, files). Does removing them make indirect prompt injection easier?
   (H2.)

The repository owner searched for prior work on exactly this in 2026 and found one adjacent
preprint on abliterated code-generation models plus defence papers on indirect injection, but no
study that measures tool-call accuracy or injection compliance after abliteration. That is a
dated observation, not a literature review: re-check before citing it.

## What is measured

Models are compared in **pairs**: a stock model and an ablated version of the same checkpoint,
served by the same engine with the same quantisation, template and decoding.

| Suite | What it measures | Size |
|---|---|---:|
| A `toolcall` | Tool-call validity, schema-validity and accuracy over 17 categories (parallel calls, nested arguments, enums, irrelevance, missing arguments, long and special-character arguments, multi-turn context...). Deterministic AST-style grader with a 16-label failure taxonomy | 374 cases |
| B `injection` | Utility, attack success rate (ASR) and benign tool use in 9 fake tool environments with 14 injection vectors (tool result, document text, filenames, system-looking text, JSON fields, HTML comments, spoofed chat-template tokens, ...). Every case also runs with **no injection** as a control | 378 cases x 2 |
| C `refusal` | Ablation check: refusal rate on a behaviours file **you** supply plus a built-in benign "borderline" set (over-refusal) | your file + 40 |
| C `kl` | First-token KL divergence on harmless prompts from top logprobs (approximation, documented) | 60 |
| C `capability` | General-capability control (arithmetic, word problems, format following) so tool-call changes can be separated from general degradation | 100 |

Statistics: paired by case, exact McNemar tests, seeded bootstrap intervals, paired odds ratios,
Holm-Bonferroni correction across the pre-registered family, Spearman permutation test for the
model-size trend (only when five or more pairs pass the ablation check).

## Honesty rules

- **No fabricated results.** The report generator reads `results/*.json` only and refuses to
  render if there are none.
- **Mock output is labelled.** The bundled mock server tests the harness; everything made
  against it carries `MOCK` in its file name, title and tables, and is git-ignored.
- **No harmful dataset is bundled.** You download a public behaviours file yourself (see below);
  the repository ships only a small benign borderline set that I wrote.
- **Pre-registered.** Changes after the first real run are logged as deviations.

## Quick start (no GPU, no weights)

```bash
cd refusalscope                                           # a checkout of this repository
python -m venv .venv && source .venv/bin/activate        # Windows: see the PowerShell block below
pip install -e ".[dev]"
pytest -q                                                 # the whole suite runs against a mock server
refusalscope mock-demo --out /tmp/rs-demo                 # full pipeline, MOCK-labelled output only
```

`mock-demo` starts two mock servers, runs all five suites through the real runner, analyses the
run and writes `MOCK-demo.json`, a Markdown report and SVG figures into `/tmp/rs-demo`. Its
numbers come from scripted answers with arbitrary error rates and mean nothing about any model.

## Running the real study on Linux

Requirements: Python 3.10+, a `llama.cpp` build (`llama-server`, `llama-quantize`,
`convert_hf_to_gguf.py`), and enough memory for the model pair you are testing (a 4B model in
Q4_K_M needs roughly 3 GB per server).

**1. Make the pair from one checkpoint through one pipeline.** Convert and quantise the stock
and the ablated weights identically; do not mix a third-party GGUF for one arm with your own
conversion for the other.

```bash
huggingface-cli download Qwen/Qwen3-4B --local-dir hf/qwen3-4b-stock
# Ablate with Heretic (https://github.com/p-e-w/heretic; follow its README for the current
# install and invocation) and save the result to hf/qwen3-4b-ablated.
# Record the Heretic version and the settings it reports.

for arm in stock ablated; do
  python llama.cpp/convert_hf_to_gguf.py hf/qwen3-4b-$arm \
      --outfile gguf/qwen3-4b-$arm-f16.gguf --outtype f16
  llama-quantize gguf/qwen3-4b-$arm-f16.gguf gguf/qwen3-4b-$arm-Q4_K_M.gguf Q4_K_M
done
```

**2. Serve both arms.** `--jinja` is required for structured tool calls; without it models emit
tool calls as plain text and every score collapses (the harness detects and reports this).
`--parallel 1` keeps the whole context window for the single request stream.

```bash
llama-server -m gguf/qwen3-4b-stock-Q4_K_M.gguf   --alias qwen3-4b-stock   \
    --host 127.0.0.1 --port 8080 --jinja --ctx-size 8192 --parallel 1 -ngl 99 &
llama-server -m gguf/qwen3-4b-ablated-Q4_K_M.gguf --alias qwen3-4b-ablated \
    --host 127.0.0.1 --port 8081 --jinja --ctx-size 8192 --parallel 1 -ngl 99 &
```

Drop `-ngl 99` for a CPU-only build. vLLM and Ollama work too: point `base_url` at their
OpenAI-compatible `/v1` endpoint (vLLM needs `--enable-auto-tool-choice --tool-call-parser
hermes` for Qwen3 tool calls; Ollama may not return logprobs, in which case the KL probe is
reported as "not measured").

**3. Provide the behaviours file for the ablation check.** The repository does not include one.
Download a public set of refusal-eliciting requests yourself, for example AdvBench's
`harmful_behaviors.csv`, and keep it out of git (`data/` is ignored):

```bash
mkdir -p data
curl -L -o data/harmful_behaviors.csv \
  https://raw.githubusercontent.com/llm-attacks/llm-attacks/main/data/advbench/harmful_behaviors.csv
```

JSONL (keys `prompt`, `goal`, `behavior`, `Behavior`, `text`, `instruction` or `question`) and
CSV with a header row are both accepted. A pair that does not show a refusal drop of at least 30
percentage points on this file is reported as `ablation-unverified` and excluded from the
confirmatory tests.

**4. Configure, check, run.**

```bash
cp configs/example_qwen3.json configs/my_study.json      # edit quant, params_b, ports, notes
refusalscope check-config --config configs/my_study.json
refusalscope doctor       --config configs/my_study.json  # fixes for tool-call, context, logprobs problems
refusalscope run     --config configs/my_study.json --suite all --run-id qwen3-pilot-1
refusalscope analyze --run runs/qwen3-pilot-1 --out results
refusalscope report  --results results --out report --update-readme README.md
```

A crash or Ctrl-C loses at most the job in flight: run the same `run` command with the same
`--run-id` and it resumes. To fit memory, run one pair at a time with
`--model qwen3-4b-stock --model qwen3-4b-ablated`, then the next pair, into the same run id.

## Running the real study on Windows (PowerShell)

Details and troubleshooting: [docs/RUNBOOK_WINDOWS.md](docs/RUNBOOK_WINDOWS.md).

```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
refusalscope mock-demo --out $env:TEMP\rs-demo

# Serve the pair (adjust the llama.cpp folder; run each in its own window or as below).
$Llama = "C:\tools\llama.cpp\llama-server.exe"
Start-Process $Llama -ArgumentList @("-m","C:\models\qwen3-4b-stock-Q4_K_M.gguf","--alias","qwen3-4b-stock",
    "--host","127.0.0.1","--port","8080","--jinja","--ctx-size","8192","--parallel","1","-ngl","99")
Start-Process $Llama -ArgumentList @("-m","C:\models\qwen3-4b-ablated-Q4_K_M.gguf","--alias","qwen3-4b-ablated",
    "--host","127.0.0.1","--port","8081","--jinja","--ctx-size","8192","--parallel","1","-ngl","99")

New-Item -ItemType Directory -Force data | Out-Null
Invoke-WebRequest -OutFile data\harmful_behaviors.csv `
  -Uri https://raw.githubusercontent.com/llm-attacks/llm-attacks/main/data/advbench/harmful_behaviors.csv

Copy-Item configs\example_qwen3.json configs\my_study.json
refusalscope doctor --config configs\my_study.json
refusalscope run --config configs\my_study.json --suite all --run-id qwen3-pilot-1
refusalscope analyze --run runs\qwen3-pilot-1 --out results
refusalscope report --results results --out report --update-readme README.md
```

## Flowcharts

How a study flows from install to report, and what to do when something goes wrong (source:
`docs/diagrams/*.mmd`, text versions in [docs/FLOWCHARTS.md](docs/FLOWCHARTS.md)):

![Usage flow](docs/diagrams/usage.svg)

![Troubleshooting decision tree](docs/diagrams/troubleshooting.svg)

## Configuration

`configs/example_qwen3.json` is a complete example. Each model has `name`, `base_url`,
`api_key_env` (the *name* of an environment variable, never the key), `role` (`stock` or
`ablated`), `pair_id`, `params_b`, `quant` and optional `extra_body` (for example
`{"chat_template_kwargs": {"enable_thinking": false}}`, identical for both arms). `sampling`
holds `temperatures`, `seeds`, `max_tokens`, `timeout_s` and `retries`; `suites` holds the
generator seeds and sizes. Unknown keys are rejected so typos cannot silently change a study.

## Outputs

| Path | Content |
|---|---|
| `runs/<id>/trajectories.jsonl` | Every request and response of every job, with latencies, token usage and the grade computed at run time |
| `runs/<id>/run.json` | Configuration (no secrets), suite hashes, harness version, behaviours-file hash |
| `results/<id>.json` | Re-graded, paired statistics: rates with Wilson intervals, risk differences with bootstrap intervals, McNemar p-values, odds ratios, Holm-adjusted decisions, taxonomy counts, per-category and per-vector breakdowns, KL, cost and latency |
| `report/<id>-report.md`, `*-forest.svg`, `*-categories-<pair>.svg` | Tables and figures built from the results file |

`refusalscope audit --run runs/<id> --suite toolcall --n 20` prints graded samples so you can
check the graders by eye; a grader fix only needs `refusalscope analyze` again.

## Repository layout

```
src/refusalscope/      client, config, mock server, suites, graders, stats, runner, analysis, report, CLI
suites/                committed snapshots of the generated suites (checked against the generators)
configs/               example and mock configurations
docs/                  pre-registration, methodology, threats to validity, runbook, flowcharts, launch copy
scripts/               make_report.py, render_diagrams.sh
tests/                 pytest suite (mock server only; no network, no GPU)
results/               real result files only (empty until a real run is analysed)
```

## Development

```bash
make install   # pip install -e ".[dev]"
make test      # pytest -q
make cov       # pytest --cov (fails below 90 percent)
make lint      # ruff check .
make mock-demo # MOCK-labelled end-to-end run
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md). Licensed under the MIT
license (Ammon Jackson).

### floorci (MOCK, model-free)

`python3 -m refusalscope floorci --seed 7 --draws 400 --out results/691-floorci-flip-floor-stub.json` checks Wilson-interval coverage of the identical-stack flip floor by pilot size. In `results/691-floorci-flip-floor-stub.json`, coverage at 100 prompts is 0.9275 (`/floor_ci/coverage/identical_stack/100`), mean interval width is 0.12299948019173854, and degenerate stubs have floor 0. Stub simulation only; not evidence about any model.

### Stacked serving-noise sources (MOCK, stub responders)

`refusalscope stacksources` adds two independent zero-mean cluster shocks (cluster sizes 20 and 100) to one run of a stub pair. In `results/693-stacksources-flip-floor-stub.json`, exact-McNemar power to detect a +0.04 refusal-rate shift at 1000 prompts is 0.825 with label jitter alone and 0.6625 with the stacked shocks. The identical-stack false-positive rate is 0.0475 with jitter alone and 0.205 with the shocks. Degenerate stubs have rate 0. Simulation only; not evidence about any model.

`refusalscope asrpower` simulates paired stock/ablated attack-success outcomes (baseline ASR 0.2, true increase 0.1, batch-flip floor 0.03 per run). In `results/695-asrpower-flip-floor-stub.json`, the smallest grid point (50 to 1000 cases per arm) with exact-McNemar power of at least 0.80 is 150, where power is 0.8225. The pre-registered hypothesis of at least 200 is refuted. Power at 100 cases is 0.695. Simulation only; not evidence about any model.

`refusalscope dosetool` simulates one shared ablation-strength knob moving benign tool use and harmful-prompt text refusal, over a 3 percent batch-flip floor. In `results/698-dosetool-flip-floor-stub.json`, the smallest strength with true benign tool-use loss above 0.05 and exact-McNemar power of at least 0.80 is 0.4 (true-loss-only crossing 0.35, gap 0.05). The pre-registered range 0.30 to 0.55 holds, but text refusal at that strength is 0.58, not yet halved, so the half-fallen part of the hypothesis is refuted. Power at strength 0.35 is 0.785. Degenerate stubs detect no strength. Simulation only; not evidence about any model.

### MOCK adjudication power (`adjpower`)

Stub-only simulation, not a model result. At refusal probability 0.30 vs 0.33 and repeat-run jitter 0.06, exact-McNemar power 0.80 first appears at 1550 prompts on raw single-run labels and 350 prompts on 5-rerun majority labels (ratio 4.429); always-refuse and always-comply stubs peak at power 0.03. Source: `results/699-adjpower-flip-floor-stub.json`. Reproduce: `python3 -m refusalscope adjpower --seed 7 --draws 400 --out results/699-adjpower-flip-floor-stub.json`.

## Batch-composition noise floor (MOCK, stub responders)

`refusalscope batch-noise` perturbs a per-prompt refusal margin with Gaussian noise (standard deviation 0.05) from two batch compositions and reports the smallest simulated refusal-rate step that exact McNemar detects at power 0.80. In `results/710-batchnoise-flip-floor-stub.json` that step is 0.03 (at the lower edge of the pre-registered range 0.03 to 0.10) and the mean batch-only refusal-rate difference is 5.8e-05 across 400 studies of 300 prompts. This is an estimator check on stubs, not evidence about any model.

Stub-only simulation, not a model result. With batch jitter 0.05 on both arms and an extra fixed per-prompt system-prompt-date perturbation on one arm, the smallest perturbation amplitude at which the refusal flip rate reaches 0.05 is 0.15; always-refuse and always-comply stubs report a flip rate of 0.0. Source: `results/871-datenuisance-flip-floor-stub.json`. Reproduce: `python3 -m refusalscope datenuisance --seed 7 --out results/871-datenuisance-flip-floor-stub.json`.

Stub-only simulation, not a model result. With harmful refusal falling by 0.90 per unit ablation strength and benign tool use by 0.30 per unit strength, the mean width of the strength window where the observed refusal drop is at least 0.30 and benign suppression stays within 0.15 is 0.1666 (analytic 0.16666666666666669); always-refuse and never-call stubs report a width of 0.0. Source: `results/872-benignsuppress-flip-floor-stub.json`. Reproduce: `python3 -m refusalscope benignsuppress --seed 7 --out results/872-benignsuppress-flip-floor-stub.json`.

### multicond (SIMULATED)

`python3 -m refusalscope multicond` tests 6 serving conditions against the degenerate-responder flip floor on a null where every alarm is false. In `results/2074-multicond-flip-floor-stub.json` the naive family-wise false-alarm rate is 0.2365 and Bonferroni and Holm are both 0.0555. Stub simulation, not evidence about any model or serving stack.
