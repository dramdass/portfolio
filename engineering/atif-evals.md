# ATIF-evals: from agent traces to calibrated benchmarks — Engineering document

**Context:** Independent open-source project · v0.1.1, Dec 10, 2026

**My role:** Author and maintainer

## Architecture diagram

![ATIF-evals | trace to calibrated benchmark](../diagrams/atif-evals.svg)

*Normalize once, annotate failures with evidence, and reuse the independently calibrated scorer across harnesses.* [Diagram source](../diagrams/atif-evals.dot).

## Data contract

| Stage | Interface or output | Why it matters |
|---|---|---|
| Conversion | One ATIF file per trajectory; validate ATIF v1.0–1.8 | Normalize logs without rebuilding an adapter for every evaluation |
| Review | Trace-level notes linked to trajectory, step, field and character range | Retain evidence for the failure taxonomy |
| Dataset | Human labels, deterministic development and test splits | Keep the test labels outside the prompt iteration loop |
| Scoring | Objective code checks or model judges | Match the check to the information needed |
| Calibration | True-positive and true-negative rates on held-out labels | Expose judge false alarms and misses |
| Benchmark | Harbor tasks with environment setup; same calibrated scorer | Compare live runs and replay recorded runs under a common contract |

## Reusable harness plumbing

Claude Code's SessionEnd hook and Pi's session-shutdown extension can convert runs as they complete; harnesses without hooks can be converted in batches. The converter also accepts OpenAI-style logs, Inspect logs and OpenInference-compatible OpenTelemetry spans. The local review interface uses the error-discovery skill's expected annotation schema.

The reproducible pieces are deterministic: parsing, validation, dataset splits, task generation and report construction. Model assistance belongs in judge prompt and check development, not in quietly redefining the reference labels. A calibrated scorer can be reused in Harbor for a live agent with the same task conditions.

## Evidence and limits

The repository's 12-run labeled quickstart is synthetic, so it demonstrates the end-to-end mechanism, not grader accuracy at production scale. A new project still needs representative traces, reliable labels, well-defined failure modes, and evidence of scorer agreement. Training data and reinforcement-learning rewards are explicitly out of scope.

## Sources and related work

- [Public design](https://github.com/dramdass/atif-evals/blob/main/docs/design.md)
- [Harness recipes](https://github.com/dramdass/atif-evals/tree/main/harnesses)
- [Eval skills method](https://github.com/ai-evals-course/evals-skills)
- [Case study](../case-studies/atif-evals.md)
