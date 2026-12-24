# ATIF-evals: from agent traces to calibrated benchmarks

**Context:** Independent open-source project · v0.1.1, Dec 10, 2026

**My role:** Author and maintainer

Agent evaluation has a plumbing problem: logs from Claude Code, Codex, Pi, Inspect, and other harnesses differ, even when the underlying failure modes are the same. If each project invents its own trace schema and grading pipeline, results are hard to reproduce or compare.

I built atif-evals to bring agent trajectories into Harbor's Agent Trajectory Interchange Format (ATIF), make them reviewable, and turn annotated failures into calibrated Inspect evals and Harbor benchmarks. The approach follows Hamel Husain and Shreya Shankar's evals skills; my contribution is the reusable mechanical pipeline between those activities.

Instead of treating a model-generated grade as truth, the pipeline measures agreement with held-out human labels. Deterministic code should grade an objective failure; a model judge is for failures requiring interpretation. The public quickstart supplies 12 synthetic labeled runs and a local code-check example. It is a workflow demonstration, not a comparative leaderboard or evidence of performance on production customer traces.

## Use error analysis to test the evaluator

The synthetic quickstart deliberately shows where an evaluator is wrong. Each example asks the agent to modify a named YAML recipe and report that it parses. Human labels distinguish a needless search for the named file from a claim of validity without a parse check. The former has an objective command-pattern check, whereas the latter needs interpretation.

The initial check flags commands starting with common search tools. On its held-out labels, it detects three positives and misses none, but incorrectly labels one negative: TPR 1.00, TNR 0.67. That false positive searched within the named recipe, which the reviewer considered reasonable. The example explains how to refine the check; validation on the same held-out examples after refinement is not an independent new test.

The deterministic workflow produces normalized trajectories, review evidence, splits, an Inspect task and Harbor tasks. Live agents supply their trajectory for the calibrated verifier at the task boundary. The [quickstart](https://github.com/dramdass/atif-evals/tree/main/examples/quickstart) includes code, labels and an API-free demo, rather than claim production-scale grader quality.

## Architecture and evidence

![ATIF-evals | trace to calibrated benchmark](../diagrams/atif-evals.svg)

*Normalize once, annotate failures with evidence, and reuse the independently calibrated scorer across harnesses.* [Diagram source](../diagrams/atif-evals.dot).


## Sources and related work

- [Public project](https://github.com/dramdass/atif-evals)
- [Design](https://github.com/dramdass/atif-evals/blob/main/docs/design.md)
- [Quickstart](https://github.com/dramdass/atif-evals/tree/main/examples/quickstart)
- [Engineering deep dive](../engineering/atif-evals.md)
