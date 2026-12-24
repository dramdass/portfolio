# Open Harness Bench (engineering notes)

**Context:** independent · OutcomeRouter · November 2026

[Case study](../case-studies/open-harness-bench.md) ·
[Architecture](../diagrams/open-harness-bench.svg)

## Keep the comparison fixed

| Boundary | Mechanism |
|---|---|
| Task | Versioned spec, starting files, checks, deadline |
| Execution | Fresh working directory, configured worker command, visible examples |
| Scoring | Restore protected files; run checks in order; all must pass |
| Comparison | Pair by task and epoch; reject fixture, runner, sandbox, and timeout mismatches |
| Reporting | Count passes and failures; record per-task changes, actual spend, and unscored errors separately |

The public runner uses Inspect. It passes a prompt file to the worker in a
local sandbox and captures the outcome. The
scorer is separate from the worker. The local sandbox runs with the user's
permissions. Don't run untrusted tasks in it. Withheld
checks stay out of the prompt but remain readable in the public checkout.

[Runner](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/orbench_eval.py) ·
[Task types](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/orbench/core.py) ·
[Comparison](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/tools/compare.py)

### Corpus

The committed audit covers 164 HumanEval, 200 MBPP, 85 ClassEval, and 90
synthetic tasks, for 539. The audit regenerates and checks the 90 synthetic references. It checks
imported tasks for failing starting files only, since the checkout lacks
their reference solutions. The FizzBuzz demo is
an additional task.

[Audit report](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/corpus-audit.json) ·
[Selection experiment](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/selection-ablation.json)

## Experiments in the public research branch

The experiments use commit
[`b1554fa`](https://github.com/OutcomeRouter/open/commit/b1554fa24dac5964b68f812680cdeff428e57ba2)
on a public experimental branch. They extend the benchmark, not the paid
service.

### Resolve layers before running

The branch has a manifest resolver for artifacts such as instructions and
LoRA weights. It rejects malformed input, ambiguous bindings, artifacts
outside the manifest directory, digest mismatches, and LoRA bases that differ
from the actor's immutable model revision. Resolution returns in-memory
artifacts without deploying them.

[Layer resolver](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/orbench/harness_layers.py)

### Separate context and action constraints

The exchange simulator begins with a revoked approval and records each worker
action and final verdict. Testing all four combinations of history and an
action filter exposes the interaction between the two changes. Compare the
fixed case and sampling-seed pairs, not independent sample rates.

The held-out upgrade replay compares rollback, unchanged upgrade, a
state-aware repair, and the GEPA skill-text search. The frozen repair yields
18/18 verified outcomes, unchanged upgrade and GEPA each 6/18, and rollback
18/18. The result applies to these finite synthetic cases.

[Interaction probe and replay](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/experiments/exchange_rl/prefix_interaction_probe.py) ·
[Upgrade study](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/upgrade-repair-handoff.json)

### Score the decision and replay the effect

The workflow handoff study verifies the command type, request identity and
amount. A separate ledger simulation applies the recorded decisions under
scope, approval and at-most-once constraints. Self-review completes six of
eight eligible attempts. Handoff completes none. The simulator
blocks unsafe applies (four from self-review and two from handoff). It is
important to count the missed work as well as blocked actions.

For comparison across tasks, the branch averages pass rates within each task,
then weights each task equally. Its paired interval resamples task-level
differences with replacement, treating multiple seeds as one task.

[Decisions](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/workflow-handoff.json) ·
[Ledger replay](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/workflow-handoff-ledger.json) ·
[Comparison code](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/tools/compare.py)

## Reproduce recorded results

Run from an isolated checkout of the experimental commit in
`benchmarks/open-harness-bench`, with Python and PyYAML installed.
The commands replay recorded actions without model requests.

```sh
python tools/selection_ablation.py --out /tmp/selection.json
diff results/selection-ablation.json /tmp/selection.json

python experiments/exchange_rl/prefix_interaction_probe.py \
  --replay results/prefix-interaction-probe.json --out /tmp/prefix.json
diff results/prefix-interaction-probe.json /tmp/prefix.json

python experiments/exchange_rl/upgrade_repair.py \
  --replay results/upgrade-repair-handoff.json --out /tmp/upgrade.json
diff results/upgrade-repair-handoff.json /tmp/upgrade.json

python experiments/workflow-handoff/verify.py \
  results/workflow-handoff-raw.json --out /tmp/handoff.json
diff results/workflow-handoff.json /tmp/handoff.json

python experiments/workflow-handoff/replay_ledger.py \
  results/workflow-handoff-raw.json --out /tmp/ledger.json
diff results/workflow-handoff-ledger.json /tmp/ledger.json

python experiments/exchange_rl/live_swarm_routing.py \
  --live-report results/swarm-default-outage-live.json \
  --check results/swarm-default-outage-offline.json --out /tmp/routing.json
```

On 24 December 2026, all 224 regression tests and the six commands passed in an
isolated archive of this commit. The full corpus audit found 539 valid tasks
and zero failures. The five JSON comparisons matched byte for byte. The
routing comparator accepted all 150 recorded outcomes across the tested
availability states. It tests simulated unavailability before dispatch, not
faults in a running fleet.

Replay checks the scorer and reported outcome against saved actions. It does
not rerun inference, establish model generalization, or verify a live cluster.

Additional offline checks passed at the same commit:

- [1.7B interaction replay](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/prefix-interaction-probe-deployed.json) matched the recorded JSON byte for byte.
- [Tool-description study](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/acme-wording.json): reducing owner interruptions to zero also produced six unsupported approval proposals.
- [SQLite crash/retry experiment](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/experiments/acme/crash_retry.py) reproduced the before-commit and after-commit cases. In each case, the eight writers produced one enqueue and seven replays.
