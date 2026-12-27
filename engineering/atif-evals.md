# ATIF-evals: agent traces to calibrated benchmarks

Independent open source · December 2026 · Author and maintainer

[Case study](../case-studies/atif-evals.md) · [Diagram spec](../diagrams/specs/atif-evals.json)

![ATIF-evals trace conversion, labeling, and calibration pipeline](../diagrams/atif-evals.svg)

## Data contract

| Stage | Interface or output | Purpose |
|---|---|---|
| Conversion | One ATIF file per trajectory (ATIF v1.0 to v1.8) | Normalize harness logs once across evaluations |
| Review | Trace-level annotations linked to trajectory, step, field, and character span | Ground every failure category in trace evidence |
| Dataset | Human labels with deterministic development and test splits | Keep test labels outside prompt iteration |
| Scoring | Deterministic code checks or model judges | Match check cost to the signal needed |
| Calibration | True-positive and true-negative rates on held-out labels | Measure judge false alarms and misses directly |
| Benchmark | Harbor tasks with environment setup and the calibrated scorer | Compare live runs and trace replays under one contract |

## Reusable harness plumbing

Claude Code's `SessionEnd` hook and Pi's session-shutdown extension convert traces as runs finish, while other harnesses support batch conversion. The converter also ingests OpenAI-style logs, Inspect logs, and OpenInference-compatible OpenTelemetry spans. Its local review UI outputs the annotation schema expected by the error-discovery workflow.

Parsing, validation, dataset splitting, task generation, and report generation all run deterministically. Models help iterate on judge prompts and checks while human reference labels do not change. Once calibrated, Harbor reuses the exact same scorer on live agents under identical task conditions.

## Shared collaboration window

The [interaction API](https://github.com/dramdass/atif-evals/blob/v0.1.12/src/atif_evals/interaction.py) slices each selected human input into one window with an exclusive action label and explicit capture coverage. User-only message histories cannot prove tool activity. Blind review uses session-grouped splits with separate representative and diagnostic cohorts. Coverage and accuracy among accepted labels measure classifier quality and say nothing about the value of a human idea.

Harbor 0.28.0 reads ATIF v1 snapshots. The release flags v2-only captures as unsupported instead of converting them silently, and mixed-version trials keep the v1 snapshot once.

## Scope and reproduction artifacts

The bundled 12-run labeled quickstart uses synthetic traces to exercise the full pipeline locally. Production deployments still require representative traces, reliable human labels, crisp failure definitions, and held-out scorer agreement. Training data and RL reward generation stay out of scope.

The API-free quickstart converts 12 synthetic Claude traces into development and test splits and builds Inspect tasks. It then scores an objective unnecessary-search check and emits Harbor tasks. Its recorded TPR/TNR on the test split is 1.00/0.67, where the one false positive flags a rule gap to tighten. Setting `GRADER` enables optional model-judge calls. Harbor's live verifier reads trajectories from `/logs/agent/trajectory.json`. See [quickstart inputs, annotations, and check](https://github.com/dramdass/atif-evals/tree/v0.1.12/examples/quickstart).

The [v0.1.12 decision-receipt example](https://github.com/dramdass/atif-evals/tree/v0.1.12/examples/decision-receipts) adds fail-closed receipt joins (`expected-report.json` records 2 matched receipts, 1 pass, 1 fail, and zero full trajectories) verified against an independently supplied receipt-file digest.

## Run the public example

Install Git, `uv`, and the pinned Python version. The synthetic quickstart runs deterministic local checks with no API key or model call:

```sh
git clone --branch v0.1.12 https://github.com/dramdass/atif-evals
cd atif-evals
env -u GRADER uv run examples/quickstart/run.sh
```

The script writes outputs to `examples/quickstart/work/` with normalized trajectories, the generated evaluation, Inspect logs, and 12 Harbor tasks. On December 25, 2026, a local run of v0.1.3 reproduced TP 3, FN 0, TN 2, and FP 1 (TPR 1.00, TNR 0.67) and generated all 12 tasks. Inspect the false positive and recalibrate any updated check on fresh labels.

## Audit a real Harbor job

Point the commands below at a local Harbor job containing ATIF v1 snapshots and recorded verifier outcomes:

```sh
uv run atif-evals convert /path/to/harbor/job --from harbor-job --out atif
uv run inspect eval examples/tb2-audit/task.py -T trajectories=atif --model mockllm/model --log-dir logs
uv run atif-evals breakdown logs/<log>.eval --given declared-done
uv run atif-evals breakdown logs/<log>.eval --given declared-done --outcome failed
```

The breakdown separates declared completion from verifier outcome and counts recorded actions inside failed completions. Trials missing verifier evidence count as unknown. That breakdown provides a triage queue for error analysis and does not rank tool behavior causally.

The [public Terminus2 / GLM-5 replay](https://github.com/dramdass/atif-evals/blob/c037660b3e0cf525b0cbbe7a9a914dd751fcb8b8/examples/tb2-audit/results/terminus2-glm5-public-replay.md) publishes aggregate counts, pinned source and dataset revisions, exact denominators, a 95% task-bootstrap interval, and a bounded replay command over historical public trials. It requires explicit completion with no clean-stop proxy and excludes partial histories from outcome evaluation.

## Sources

- [Public design](https://github.com/dramdass/atif-evals/blob/v0.1.12/docs/design.md)
- [Harness recipes](https://github.com/dramdass/atif-evals/tree/v0.1.12/harnesses)
- [Inference-incident synthetic fixtures](https://github.com/dramdass/atif-evals/tree/v0.1.12/examples/inference-incident)
- [Decision-receipt synthetic fixtures](https://github.com/dramdass/atif-evals/tree/v0.1.12/examples/decision-receipts)
- [Eval skills method](https://github.com/ai-evals-course/evals-skills)
- [Case study](../case-studies/atif-evals.md)
