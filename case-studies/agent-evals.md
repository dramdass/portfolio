# Evaluating the whole agent harness

**Context:** Independent · OutcomeRouter · 2026

**My role:** Founder, independent side project; evaluation design

OutcomeRouter settles tasks against agreed checks. Open Harness Bench compares different agent setups on the same tasks using the same checks.

The public repository lists 539 task IDs (515 reference-qualified in the integrated reference-qualification audit), checks, and an Inspect evaluation. The project also publishes a TLA+ settlement model, checking invariants such as payment only after acceptance, approval binding to the correct contract version and no double settlement. The routing and commercial system are not open source.

Compare the full spend per accepted result, including failed attempts. Versioned independent checks and execution records make this comparison possible.

## Controlled selection experiment

The public benchmark's FizzBuzz demo uses two scripted workers: both pass visible examples, only one passes the independent larger-input check. It runs locally without a model account. The subsequent public selection ablation uses 90 synthetic tasks and two fixed proposals per task. Choosing the first candidate to pass the visible examples yielded 46 final passes. Giving the selector one additional independently generated input and known answer yielded 89. Repeating the same visible example at equal evaluation count remained at 46. The missed case's fresh test asked about an empty ledger, which both implementations handled.

Each final check used 400 generated inputs. The controlled comparison isolates selection when a correct proposal exists and a trusted oracle supplies a useful test. It is not a model accuracy benchmark, proof of production performance or estimate that one extra test will always suffice. Inspect [the paired results, experiment code and missed task](https://github.com/OutcomeRouter/open/tree/main/benchmarks/open-harness-bench).

## Version-bound acceptance

The [bounded settlement model](https://github.com/OutcomeRouter/open/tree/main/formal) checks the contract boundary. Removing the version guard allows a concrete counterexample: approve version one, edit to version two, settle on the old approval. With the guard, TLC checks no settlement without all checks passing, current-version approval and at most one settlement. Disputes, budget and priority races are explicitly outside the model. This is a design proof over bounded states, not a proof about a running commercial service.

## Architecture

![OutcomeRouter | independent acceptance boundary](../diagrams/agent-evals.svg)

*Open Harness Bench supplies 539 task IDs (515 reference-qualified in the integrated reference-qualification audit); the formal model checks settlement invariants. The diagram is not a claim that private commercial routing is public or production deployed.* [Diagram spec](../diagrams/specs/agent-evals.json).

See [Open Harness Bench](open-harness-bench.md) for controlled harness-layer experiments and [formal verification across systems](formal-verification.md).

## Sources

- [ATIF-evals: trajectory-based failure discovery and calibrated scorers](atif-evals.md)

- [OutcomeRouter/open](https://github.com/OutcomeRouter/open)
- [Engineering notes](../engineering/agent-evals.md)

[Recorded AI collaboration evidence](https://dramdass.com/labs/chat-analytics/#project-outcomerouter) (aggregate associations, not individual private traces or proof of outcomes).
