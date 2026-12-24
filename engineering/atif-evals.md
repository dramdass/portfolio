# ATIF-evals: from agent traces to calibrated benchmarks (engineering notes)

**Context**: independent open-source project · December 2026

**My role**: author and maintainer

[Case study and diagram](../case-studies/atif-evals.md) · [Diagram source](../diagrams/atif-evals.dot)

## Data contract

| Stage | Interface or output | Why it matters |
|---|---|---|
| Conversion | One ATIF file per trajectory (ATIF v1.0 to v1.8) | Normalize logs without rebuilding an adapter for every evaluation |
| Review | Trace-level notes linked to trajectory, step, field and character range | Retain evidence for the failure taxonomy |
| Dataset | Human labels, deterministic development and test splits | Keep the test labels outside the prompt iteration loop |
| Scoring | Objective code checks or model judges | Match the check to the information needed |
| Calibration | True-positive and true-negative rates on held-out labels | Expose judge false alarms and misses |
| Benchmark | Harbor tasks with environment setup and the same calibrated scorer | Compare live runs and replay recorded runs under a common contract |

## Reusable harness plumbing

Claude Code's SessionEnd hook and Pi's session-shutdown extension can convert runs as they complete. Other harnesses support batch conversion. The converter also accepts OpenAI-style logs, Inspect logs and OpenInference-compatible OpenTelemetry spans. The local review interface uses the error-discovery skill's expected annotation schema.

The reproducible pieces are deterministic: parsing, validation, dataset splits, task generation and report construction. Model assistance belongs in judge prompt and check development, not in quietly redefining the reference labels. A calibrated scorer can be reused in Harbor for a live agent with the same task conditions.

## Shared collaboration window

The [interaction API](https://github.com/dramdass/atif-evals/blob/v0.1.2/src/atif_evals/interaction.py)
returns one window per selected human input, with an exclusive action label
and capture coverage. A user-only history or message projection cannot show
tool activity. Blind review uses session-grouped splits with separate
representative and diagnostic cohorts. Coverage and accuracy among accepted
labels describe the classifier, not the value of a human idea.

The release reads ATIF v1 snapshots using Harbor 0.28.0. It reports v2-only
captures as unsupported rather than converting them silently. Mixed version
trials retain the v1 snapshot once.

## Evidence and limits

The repository's 12-run labeled quickstart is synthetic, so it demonstrates the end-to-end mechanism, not grader accuracy at production scale. A new project still needs representative traces, reliable labels, well-defined failure modes, and evidence of scorer agreement. Training data and reinforcement-learning rewards are explicitly out of scope.

## Reproduction artifacts

The API-free quickstart converts 12 synthetic Claude traces into development and test splits. It builds Inspect tasks and scores the objective check, then produces Harbor tasks. Its recorded TPR/TNR for the unnecessary-search check are 1.00/0.67. The false positive identifies an improvement to the check, not model failure. The optional GRADER setting enables provider calls for the subjective judge. Harbor's live verifier reads the trajectory from /logs/agent/trajectory.json. The examples are local/synthetic and not a privacy or production performance claim. [Quickstart inputs, annotations and check](https://github.com/dramdass/atif-evals/tree/main/examples/quickstart).

## Sources

- [Public design](https://github.com/dramdass/atif-evals/blob/v0.1.2/docs/design.md)
- [Harness recipes](https://github.com/dramdass/atif-evals/tree/main/harnesses)
- [Eval skills method](https://github.com/ai-evals-course/evals-skills)
- [Case study](../case-studies/atif-evals.md)
