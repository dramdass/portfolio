# ATIF-evals: from agent traces to calibrated benchmarks

**Context**: independent open-source project · December 2026

**My role**: author and maintainer

Agent evaluation has a plumbing problem: logs from Claude Code, Codex, Pi, Inspect, and other harnesses differ, even when the underlying failure modes are the same. If each project invents its own trace schema and grading pipeline, results are hard to reproduce or compare.

I built atif-evals to normalize agent trajectories into Harbor's Agent Trajectory Interchange Format (ATIF). The project turns annotated failures into calibrated Inspect evals and Harbor benchmarks. The approach follows Hamel Husain and Shreya Shankar's evals skills. My contribution is the reusable mechanical pipeline between those activities.

The pipeline measures agreement with held-out human labels. Use code for objective failures and a model judge for failures requiring interpretation. The public quickstart contains 12 synthetic labeled runs and a local code check.

## Two useful evaluation workflows

**Audit completion reliability:** Join a recorded agent trajectory to the independent Harbor verifier outcome and ask how often an apparent completion was actually unsuccessful. Deterministic checks then identify patterns such as editing without subsequent validation. A clean termination is only a completion proxy for agents that do not emit an explicit marker. Use task-resampled intervals and report conversion/outcome coverage separately.

**Develop an evaluator:** Label actual failures, write objective checks or a judge, and reserve independent labels for calibration. The output is a reusable scorer and Harbor tasks, not just a chart of interesting-looking behavior.

[Runnable workflows and inputs](../engineering/atif-evals.md#run-the-public-example) have a no-provider synthetic demonstration and a command sequence for your own Harbor trials.

## Use error analysis to test the evaluator

The synthetic quickstart deliberately shows where an evaluator is wrong. Each prompt directs the agent to edit a YAML recipe and report that it parses. Human reviewers label needless searches for the recipe and claims of validity without a parse check. The former has an objective command-pattern check, whereas the latter needs interpretation.

The initial check flags commands starting with common search tools. On its held-out labels, it detects three positives and misses none, but incorrectly labels one negative: TPR 1.00, TNR 0.67. That false positive searched within the recipe, which the reviewer considered reasonable. The example explains how to refine the check. Reusing these held-out examples after refinement does not constitute an independent test.

The deterministic workflow produces normalized trajectories, review evidence, splits, an Inspect task and Harbor tasks. Live agents supply their trajectory for the calibrated verifier at the task boundary. The [quickstart](https://github.com/dramdass/atif-evals/tree/v0.1.12/examples/quickstart) includes code, labels and an API-free demo, rather than claim production-scale grader quality.

## Shared collaboration review and outcome checks

[v0.1.2](https://github.com/dramdass/atif-evals/tree/v0.1.2) adds Harbor
job outcome conversion, task-resampled estimates, and blind topic review.
The shared response-window API distinguishes a tool action from a response
and records when the source cannot establish either. ATIF Analytics uses
this contract to measure recorded collaboration without exposing messages.
The deterministic Terminal-Bench tracker reports labeled outcomes separately
from conversion coverage. The [pinned public Terminus2 / GLM-5 replay](https://github.com/dramdass/atif-evals/blob/c037660b3e0cf525b0cbbe7a9a914dd751fcb8b8/examples/tb2-audit/results/terminus2-glm5-public-replay.md) converted all 445 discovered trials; 428 had verifier outcomes, and 17 unlabeled trials were excluded. Of 334 explicit completion runs, 113 failed their verifier (33.8%, 95% task-bootstrap interval 24.7% to 43.2%). Among those 113, 14 had only read-only, cleanup or absent commands after the last observed edit according to the lexical check. This is one public submission, not a leaderboard-wide rate or causal explanation.

The subsequent [v0.1.3 release](https://github.com/dramdass/atif-evals/tree/v0.1.3) fixes clean-checkout validation of the example. [v0.1.4](https://github.com/dramdass/atif-evals/tree/v0.1.4) adds fail-closed duplicate identity handling and rejects unsafe Claude session IDs. The [analytics and visualization case study](atif-analytics.md) explains how the shared interaction contract becomes a public aggregate, rather than a published trace.

The [v0.1.12 decision-receipt example](https://github.com/dramdass/atif-evals/tree/v0.1.12/examples/decision-receipts) separates a partial candidate's success claim from the verifier's outcome. Both synthetic candidates claim success; one receipt passes and one fails. Neither candidate is eligible for full-trajectory scoring. The join rejects missing, duplicate or mismatched receipts and requires an independently obtained receipt-file digest. Hashes check integrity, not verifier trust.

## Architecture

![ATIF-evals | trace to calibrated benchmark](../diagrams/atif-evals.svg)

*Normalize once, annotate failures with evidence, and reuse the independently calibrated scorer across harnesses.* [Diagram spec](../diagrams/specs/atif-evals.json).

## Sources

- [Public project](https://github.com/dramdass/atif-evals)
- [Design](https://github.com/dramdass/atif-evals/blob/v0.1.12/docs/design.md)
- [Quickstart](https://github.com/dramdass/atif-evals/tree/v0.1.12/examples/quickstart)
- [Engineering notes](../engineering/atif-evals.md)
