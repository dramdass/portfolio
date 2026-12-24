# Evaluating the whole agent harness

**Context:** Independent · OutcomeRouter · 2026

**My role:** Founder, independent side project; evaluation design

My independent project OutcomeRouter treats a task as work with an agreed check and settlement criteria, rather than a conversation whose completion is determined by the worker. Open Harness Bench, its open evaluation component, gives agent setups the same tasks and acceptance checks.

The public repository lists **539 validated tasks**, checks, and an Inspect evaluation. The project also publishes a TLA+ settlement model, checking invariants such as payment only after acceptance, approval binding to the correct contract version and no double settlement. The routing and commercial system are not open source.

I care about the cost per accepted result rather than only cost per attempt. A low-cost model that repeatedly fails can be more expensive than a reliable model. A versioned, independent grader plus an auditable execution record is the measurement boundary that permits that analysis. The benchmark repository provides the task fixtures, not a universal claim that it measures all software engineering.

## Controlled selection experiment

The public benchmark's FizzBuzz demo uses two scripted workers: both pass visible examples, only one passes the independent larger-input check. It runs locally without a model account. The subsequent public selection ablation uses 90 synthetic tasks and two fixed proposals per task. Choosing the first candidate to pass the visible examples yielded 46 final passes. Giving the selector one additional independently generated input and known answer yielded 89. Repeating the same visible example at equal evaluation count remained at 46. The missed case's fresh test asked about an empty ledger, which both implementations handled.

Each final check used 400 generated inputs. The controlled comparison isolates selection when a correct proposal exists and a trusted oracle supplies a useful test. It is not a model accuracy benchmark, proof of production performance or estimate that one extra test will always suffice. Inspect [the paired results, experiment code and missed task](https://github.com/OutcomeRouter/open/tree/main/benchmarks/open-harness-bench).

## Version-bound acceptance

The [bounded settlement model](https://github.com/OutcomeRouter/open/tree/main/formal) checks the contract boundary. Removing the version guard allows a concrete counterexample: approve version one, edit to version two, settle on the old approval. With the guard, TLC checks no settlement without all checks passing, current-version approval and at most one settlement. Disputes, budget and priority races are explicitly outside the model. This is a design proof over bounded states, not a proof about a running commercial service.

## Architecture and evidence

![OutcomeRouter | independent acceptance boundary](../diagrams/agent-evals.svg)

*Open Harness Bench supplies 539 validated tasks; the formal model checks settlement invariants. The diagram is not a claim that private commercial routing is public or production deployed.* [Diagram source](../diagrams/agent-evals.dot).


## Sources and related work

- [ATIF-evals: trajectory-based failure discovery and calibrated scorers](atif-evals.md)

- [OutcomeRouter/open](https://github.com/OutcomeRouter/open)
- [Engineering deep dive](../engineering/agent-evals.md)
