# Evaluating the whole agent harness — Engineering document

**Context:** Independent · OutcomeRouter · 2026

**My role:** Founder, independent side project; evaluation design

Independent work on OutcomeRouter and Open Harness Bench; design notes distinguish principles from benchmark measurements.

## System boundary and architecture

Conceptual flow:

1. Task contract + starting environment
2. Worker harness (model/tools/context)
3. Execution and trace
4. Independent acceptance checks
5. Pass rate, cost, failure cases

## Design choices and trade-offs

- Define observable acceptance criteria before the run; the worker cannot grade its own success by assertion. Ensure tests discriminate meaningful correctness from trivial output.
- Freeze environment and tooling where possible, and record model/harness versions, trace, cumulative cost and retries so comparison is auditable.
- Use strong graders and adversarial cases; a final-state assertion can miss unsafe intermediate actions. Record and reuse surprising failures.
- Allocate work based on cost conditional on usable output. Preserve approval and attribution boundaries when an agent's decision changes state.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Primary unit | Passing result | Compare total cost and reliability, not just model price |
| Benchmark design | Shared task and checks | Hold task contract and starting state stable across configurations |
| Source | Open Harness Bench repository | Actual tasks, harness and current scope are in code; no invented leaderboard |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Run multiple seeds or trials, compare paired tasks, keep untouched evaluation cases, and independently inspect a sample of grader outcomes.
- Report pass@1, pass@k when applicable, wall-clock completion, total attempt cost and cost per pass with uncertainty; state when there were no passes.
- Test grader validity against human judgment and deliberately inject failures: stale approval, incorrect side effect, partial completion, or misleading success message.

## Limitations and failure modes

The repository defines current implementation coverage. This document does not report a numerical leaderboard or claim that automated checks can replace all human review.

## Next experiment or documentation task

Add a frozen held-out suite, replayable trace artifacts, grader audits, and a compact experiment report with a cost-versus-success frontier.

## Evidence and references

- [Open Harness Bench](https://github.com/OutcomeRouter/open/tree/main/benchmarks/open-harness-bench)
- [OutcomeRouter repository](https://github.com/OutcomeRouter/open)
- [Evaluation principles](/principles/)
