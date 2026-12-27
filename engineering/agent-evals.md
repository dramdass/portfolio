# OutcomeRouter: independent acceptance and settlement

Independent side project · OutcomeRouter · 2026 · Founder, evaluation and contract design

[Case study](../case-studies/agent-evals.md) · [Diagram spec](../diagrams/specs/agent-evals.json)

![OutcomeRouter independent acceptance and settlement boundary](../diagrams/agent-evals.svg)

## Public repository boundaries

| Artifact | Verified scope |
|---|---|
| [Open Harness Bench](https://github.com/OutcomeRouter/open/tree/main/benchmarks/open-harness-bench) | 539 task IDs (515 reference-qualified in the integrated audit), check format, and Inspect evaluation runner |
| [Formal model](https://github.com/OutcomeRouter/open/tree/main/formal) | TLC-checked settlement invariants and counterexample configs |
| [Interface](https://github.com/OutcomeRouter/open/tree/main/interface) | Agent and task-contract interface examples |
| Routing, pricing, accounts | Excluded from the public repository |

OutcomeRouter separates task definition and acceptance checks from agent execution. Deterministic verifiers decide whether the final workspace satisfies the task contract, allowing direct comparison of pass rate and spend across harnesses. The TLA+ model checks that buyer approval binds to a specific contract version and payout requires passing checks. Each accepted task settles at most once.

## Cost per passing result

Across fixed workloads with independent trials, divide total spend (including failed attempts and retries) by passing results, and always report raw pass rate alongside cost. When zero attempts pass, report cost per pass as undefined. Dropping expensive failed runs or counting partial credit distorts harness comparisons.

## Reproducing the public experiments

Follow the benchmark README with Python 3.11+ to run the synthetic selection ablation script and diff its output against the committed JSON report, which logs paired outcomes, the one missed case, and fixture and check digests.

For live model comparisons, hold the task suite, attempt budget, fixture and scorer revisions, and per-attempt limits fixed, recording spend across unscored errors as well. The local runner cannot cap an external worker's private API calls, and withheld checks remain readable inside the public checkout.

The [TLA+ settlement model](https://github.com/OutcomeRouter/open/tree/main/formal) includes both guarded and unguarded configurations so TLC reproduces the counterexample whenever guards drop.

## Sources

- [OutcomeRouter/open repository](https://github.com/OutcomeRouter/open)
- [Open Harness Bench engineering notes](open-harness-bench.md)
- [Case study](../case-studies/agent-evals.md)
