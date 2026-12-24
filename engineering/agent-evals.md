# Evaluating the whole agent harness — Engineering document

**Context:** Independent · OutcomeRouter · 2026

**My role:** Founder, independent side project; evaluation design

## Architecture diagram

![OutcomeRouter | independent acceptance boundary](../diagrams/agent-evals.svg)

*Open Harness Bench supplies 539 validated tasks; the formal model checks settlement invariants. The diagram is not a claim that private commercial routing is public or production deployed.* [Diagram source](../diagrams/agent-evals.dot).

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

## Sources and related work

- [OutcomeRouter/open](https://github.com/OutcomeRouter/open)
- [Case study](../case-studies/agent-evals.md)
