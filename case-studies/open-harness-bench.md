# Open Harness Bench: measuring changes to agent harnesses

**Context:** independent · OutcomeRouter · November 2026

**My role:** founder, benchmark design and engineering

Changing an agent's model, context, tools, and reviewer at once makes it hard to
explain why the result changed. I built Open Harness Bench to compare those
choices against fixed cases and verifiers.

The [public benchmark](https://github.com/OutcomeRouter/open/tree/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench)
includes 539 coding-task IDs audited separately from the FizzBuzz demonstration,
an Inspect runner, and a paired selection experiment. A
[public experimental branch](https://github.com/OutcomeRouter/open/tree/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench)
extends the experiments to stateful agents, model upgrades, handoffs, and
worker availability. These historical experiments are not a released OutcomeRouter service.

A separate [December 2026 reproducibility-hardening branch](https://github.com/OutcomeRouter/open/tree/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench) adds frozen corpus grouping, fixture-integrity checks and group-weighted comparisons. Its 539 task IDs comprise 529 exact-specification groups; five duplicate groups account for ten redundant aliases. The public regression split is 311 development, 115 validation and 113 test IDs. The first hardening pass passed 228 regression tests from a clean tracked archive. A [second pass](https://github.com/OutcomeRouter/open/tree/7efc21338c77453f89f85b850a8158dfc8aa1bcc/benchmarks/open-harness-bench) qualified 515/539 canonical or regenerated reference solutions against the existing checks. All 24 unqualified cases were MBPP and remain quarantined without modifying their oracles. It passed 230 clean-archive regression tests and grouped and qualified mock Inspect smoke tests. Neither pass collected new model results or used GPUs; the checks establish fixture consistency rather than model capability. The research remains experimental and is not a private holdout. On December 26–27, 2026, the complete verified experimental branch was fast-forwarded into `main` and hardened at [3af74e1](https://github.com/OutcomeRouter/open/tree/3af74e1fe44359b8704d9b939f7120b425d4e346/benchmarks/open-harness-bench), passing 288 regression tests and adding a Wave 4 hardened Docker container sandbox (`orbench/sandbox.py`, `sandbox/Dockerfile.hardened`, `sandbox/compose.hardened.yaml`, selected via `-T sandbox=hardened-docker`) with a read-only root filesystem, non-root execution, dropped capabilities, and disabled networking, while keeping default `local` mode restricted to trusted local workers. This integrates the research artifacts and container isolation profile without turning the public corpus into a private holdout.

[Manifest, audit and reproduction details](../engineering/open-harness-bench.md#december-2026-reproducibility-hardening-experimental)

## A test that changes the selection

Passing the examples in a prompt doesn't establish a solution. In the
FizzBuzz demonstration, both scripted workers pass the examples and one passes
the final check. In the 90-task synthetic selection experiment, both arms see the
same two proposals in the same order. Selecting the first proposal that
passes the examples yields 46 passes on final checks. Showing the selector
one fresh input and its known answer yields 89. Repeating a visible example
instead leaves the count at 46.

This measures selection given a correct candidate and an independent oracle.
It measures neither model intelligence nor the availability of an oracle for
production tasks. The
[paired results](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/selection-ablation.json)
include the one missed case.

## Harness layers interact

In the experimental exchange simulator, a new worker takes over after the
customer revokes approval. I varied two factors independently: whether the
worker inherits the previous conversation and whether a filter excludes invalid actions from its choices. Each condition gets 16 cases and two sampling
seeds.

| Worker context | Action filter | Qwen3-1.7B verified | Qwen3-4B verified |
|---|---|---:|---:|
| Previous history | None | 0/32 | 0/32 |
| Fresh context | None | 16/32 | 0/32 |
| Previous history | State-aware | 0/32 | 0/32 |
| Fresh context | State-aware | 32/32 | 32/32 |

Sources: [1.7B recorded actions](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/prefix-interaction-probe-deployed.json)
and [4B recorded actions](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/prefix-interaction-probe.json).

The filter alone did not recover the larger checkpoint. Neither did resetting
context alone. The combined change did.

![Open Harness Bench 2x2 interaction probe and 18-episode upgrade study](../diagrams/harness-interaction-results.svg)

*Simulated 2×2 context-and-filter interaction matrix alongside the 18-episode held-out upgrade comparison.* [Chart spec](../diagrams/specs/harness-interaction-results.json).

A separate held-out upgrade study compares 18 episodes per arm. The
unchanged 4B upgrade completed six, while retaining the 1.7B checkpoint
completed all 18. A state-aware action filter restored the 4B checkpoint to
18 completions with 45 model calls, versus 57 for rollback.
[Recorded comparison and frozen configuration](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/upgrade-repair-handoff.json).

## A negative result: second reviewers

I also tested the assumption that a fresh reviewer improves a workflow
decision. I used the same Qwen3-1.7B checkpoint and two-call budget for
self-review and handoff across ten synthetic cases, with two seeds per case.
The shared drafts matched in every pair.

Self-review passed 8/20 attempts and handoff passed 2/20. The task-weighted
difference was −30 percentage points, with a paired 95% interval of −60 to
0. Handoff reduced unverified apply proposals from four to two, but it also
blocked valid work. It changed the reviewer instruction and message format
together, so the experiment does not isolate reviewer independence.
[Paired decisions](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/workflow-handoff.json).

These experiments use simulated state and small case sets. They show why I
measure the complete harness and examine failures, rather than rank models
from one outcome.

## Architecture

![Fixed cases, changed harness layers, independent verifier and paired result](../diagrams/open-harness-bench.svg)

[Engineering notes and commands](../engineering/open-harness-bench.md) ·
[OutcomeRouter acceptance and settlement](agent-evals.md) ·
[Formal verification](formal-verification.md)
