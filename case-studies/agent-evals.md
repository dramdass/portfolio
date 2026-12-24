# Evaluating the whole agent harness

**Context:** Independent · OutcomeRouter · 2026

**My role:** Founder, independent side project; evaluation design

Compare agent configurations on the same tasks, checks and budgets rather than rewarding a plausible-looking answer.

**Cost / pass** — the comparison unit.

## The problem

If two coding agents both claim they solved a task, how do we choose? A model ranking by itself omits tools, prompts, retries, execution environment and verification. A cheap attempt that repeatedly fails may be expensive per usable result.

## What I built

OutcomeRouter is a side project built around agreeing on the output and its acceptance checks before work starts. Open Harness Bench compares agent setups using shared tasks and checks. The idea is to treat the whole harness as the system under test and separate the grader from the worker.

## Method

Hold the task, starting state and acceptance checks fixed. Record pass rate, failure modes, total attempt costs, retries and operator effort where measured. Track the cost of a passing result, not just token spend or a successful anecdote. Keep a failed run as a regression case and test changes against cases not used for development.

## What I am exploring

Which parts of the workflow should be model-driven or deterministic? How should results, reviews and approvals be attributed? What should trigger escalation? These are ongoing design questions; the benchmark repository is the evidence for the implementation and its actual coverage.

## Evidence & references

- [Open Harness Bench](https://github.com/OutcomeRouter/open/tree/main/benchmarks/open-harness-bench)
- [OutcomeRouter repository](https://github.com/OutcomeRouter/open)
- [Evaluation principles](/principles/)
