# Evaluating the whole agent harness

**Context:** Independent · OutcomeRouter · 2026

**My role:** Founder, independent side project; evaluation design

My independent project OutcomeRouter treats a task as work with an agreed check and settlement criteria, rather than a conversation whose completion is determined by the worker. Open Harness Bench, its open evaluation component, gives agent setups the same tasks and acceptance checks.

The public repository lists **539 validated tasks**, checks, and an Inspect evaluation. The project also publishes a TLA+ settlement model, checking invariants such as payment only after acceptance, approval binding to the correct contract version and no double settlement. The routing and commercial system are not open source.

I care about the cost per accepted result rather than only cost per attempt. A low-cost model that repeatedly fails can be more expensive than a reliable model. A versioned, independent grader plus an auditable execution record is the measurement boundary that permits that analysis. The benchmark repository provides the task fixtures, not a universal claim that it measures all software engineering.

## Architecture and evidence

![OutcomeRouter | independent acceptance boundary](../diagrams/agent-evals.svg)

*Open Harness Bench supplies 539 validated tasks; the formal model checks settlement invariants. The diagram is not a claim that private commercial routing is public or production deployed.* [Diagram source](../diagrams/agent-evals.dot).


## Sources and related work

- [ATIF-evals: trajectory-based failure discovery and calibrated scorers](atif-evals.md)

- [OutcomeRouter/open](https://github.com/OutcomeRouter/open)
- [Engineering deep dive](../engineering/agent-evals.md)
