# Evaluating the whole agent harness — Engineering document

**Context:** Independent · OutcomeRouter · 2026

**My role:** Founder, independent side project; evaluation design

[Architecture diagram and case study](../case-studies/agent-evals.md) · [Editable diagram](../diagrams/agent-evals.dot)

## Open components

| Artifact | What it establishes |
|---|---|
| [Open Harness Bench](https://github.com/OutcomeRouter/open/tree/main/benchmarks/open-harness-bench) | 539 validated tasks, check format and Inspect eval |
| [Formal model](https://github.com/OutcomeRouter/open/tree/main/formal) | TLC-checked settlement properties |
| [Interface](https://github.com/OutcomeRouter/open/tree/main/interface) | Agent and contract interface examples |
| Routing, pricing, accounts | Not publicly implemented in this repo |

A task and its acceptable state are distinct from the agent's execution. A deterministic check verifies whether the state matches the task; the result and associated spend can be compared across configurations. The TLA+ model addresses settlement logic: approval refers to a specific contract version; settlement must follow passing checks; it cannot happen twice.

## Cost metric

For a fixed workload with independent trials, use total spend (including failures/retries) divided by the number of passing results. Report the pass rate alongside it. If there are no passing results, the cost per pass is undefined. A leaderboard should not quietly drop expensive failed runs or count partial success as a complete passing task.

This is an independent side project and the open artifacts are evidence of implementation and formal checking, not evidence of production market adoption or a published comparative leaderboard.

## Reproduce the public experiment

The benchmark README exposes the synthetic selection ablation: use Python 3.11+, run the checked-in selection script and compare its output with the checked-in results. The report includes the paired outcomes, one missed case and the fixture/check digests. For model-driven evaluation, hold the task suite, attempt budget, fixture/scorer revision and per-attempt limit fixed; the local runner cannot enforce an external worker's actual model-call budget. Withheld checks are omitted from the prompt but readable in the public checkout, so they are not a security boundary. Record spend including unscored attempts.

The TLA+ model includes both guard and no-guard configurations and exposes the counterexample when guards are omitted. [Settlement model and results](https://github.com/OutcomeRouter/open/tree/main/formal).

## Sources and related work

- [OutcomeRouter/open](https://github.com/OutcomeRouter/open)
- [Case study](../case-studies/agent-evals.md)
