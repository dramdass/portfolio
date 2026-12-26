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
local working directory and captures the outcome. The
scorer is logically separate from the worker, but there is no security sandbox:
trusted local workers retain user permissions. Do not run untrusted workers or
code. Withheld checks stay out of the prompt but remain readable in the public checkout.

[Runner](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/orbench_eval.py) ·
[Task types](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/orbench/core.py) ·
[Comparison](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/tools/compare.py)

### Corpus

The original committed audit covers 164 HumanEval, 200 MBPP, 85 ClassEval, and 90
synthetic tasks, for 539. The audit regenerates and checks the 90 synthetic references. It checks
imported tasks for failing starting files only, since that checkout lacks
their reference solutions. See the later reference-qualification pass below for
current evidence. The FizzBuzz demo is
an additional task.

[Audit report](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/corpus-audit.json) ·
[Selection experiment](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/selection-ablation.json)

## December 2026 reproducibility hardening (experimental)

The [pinned follow-up commit at 16c0cd7](https://github.com/OutcomeRouter/open/tree/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench) improves the evaluation apparatus rather than model performance. That work was later integrated into `main` and hardened at [d35f378](https://github.com/OutcomeRouter/open/tree/d35f3784a9debe60a327e75627e35940bbb7a4be/benchmarks/open-harness-bench) on December 26, 2026.

| Boundary | Verified evidence |
|---|---|
| Corpus identity | 539 task IDs, 529 exact-specification groups, five duplicate groups with ten redundant aliases. Group digest is based on normalized task text and Python starter AST; different examples are not independent. This is not semantic-family deduplication or contamination removal. |
| Frozen public regression split | 311 development, 115 validation, 113 test task IDs. Each group stays in one split. Public tasks and checks are available to workers; test is not a private holdout. |
| First-pass audit | 539 IDs checked; 90 synthetic tasks reference-checked and 449 imported tasks starting-file-only at that revision. The later qualification pass below extends this evidence. |
| Comparison | Paired reports require matching task sets, epochs, fixture digests and regression manifests; incomplete split coverage is rejected. Group-weighted estimate averages per-task pass rates within each exact group, then across groups. Group-level paired bootstrap avoids weighting duplicate task aliases as independent observations; no interval for a single group. |
| Fixture checks | Source fixture digest checked around execution/scoring; symlinks refused. These detect accidental drift, not adversarial tampering. |
| Regression evidence | Clean tracked archive: 228 tests passed (224 previously verified plus four new). Actual mock Inspect smoke exercised four paired attempts across two distinct IDs, one group; this validates the runner and comparison boundary, not model capability. Saved prefix and upgrade CPU replays remained unchanged. |

Reproduce the manifest check and grouped mock smoke from the pinned branch, inside
`benchmarks/open-harness-bench`:

```sh
uv run --python 3.13 python tools/corpus_manifest.py --check results/corpus-manifest.json
uv run --python 3.13 --with-requirements requirements.txt bash tools/smoke_grouped.sh
```

The manifest is tied to Python 3.13 AST normalization. No model or GPU runs were
performed for this hardening. Trusted local workers retain user permissions and
can read public oracles; the runner has no security isolation. A capability
benchmark would need fresh evaluator-private cases, semantic-family grouping,
frozen baselines, isolated workers and verifiers, and new paired inference trials.

[Public corpus manifest](https://github.com/OutcomeRouter/open/blob/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench/results/corpus-manifest.json) · [Corpus audit](https://github.com/OutcomeRouter/open/blob/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench/results/corpus-audit.json) · [Grouped comparison implementation](https://github.com/OutcomeRouter/open/blob/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench/tools/compare.py) · [Mock Inspect smoke](https://github.com/OutcomeRouter/open/blob/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench/tools/smoke_grouped.sh)

### Second hardening pass: qualify canonical references

The [experimental follow-up at 7efc213](https://github.com/OutcomeRouter/open/tree/7efc21338c77453f89f85b850a8158dfc8aa1bcc/benchmarks/open-harness-bench) executes each visible and withheld check independently against the starter and the original canonical reference from pinned cached public dataset snapshots (or regenerated reference for synthetic tasks). It qualifies 515/539 task IDs without modifying benchmark fixtures or oracles.

| Collection | Reference-qualified | Total |
|---|---:|---:|
| HumanEval | 164 | 164 |
| MBPP | 176 | 200 |
| ClassEval | 85 | 85 |
| Synthetic | 90 | 90 |
| **Total** | **515** | **539** |

All 24 unqualified IDs belong to MBPP and remain quarantined: 11 TypeError, 10 AssertionError, 2 NameError, 1 IndexError on canonical references. These identify reference/check incompatibilities, not agent failures. The [pinned qualification report](https://github.com/OutcomeRouter/open/blob/7efc21338c77453f89f85b850a8158dfc8aa1bcc/benchmarks/open-harness-bench/results/reference-qualification.json) preserves task-level outcomes, fixture/reference digests and public dataset provenance without publishing raw reference solutions or checker output.

| Frozen public split | Qualified IDs / original IDs | Qualified exact groups |
|---|---:|---:|
| Development | 297 / 311 | 289 |
| Validation | 113 / 115 | 111 |
| Test | 105 / 113 | 105 |

The qualified-reference gate is opt-in and both experiment arms must use the
same manifest, qualification report and complete selected split. Do not
silently change the denominator. The clean tracked archive passed all 230
regression tests (224 original and six new), and actual grouped and qualified
mock Inspect smoke tests passed.

The [reproduction instructions](https://github.com/OutcomeRouter/open/blob/7efc21338c77453f89f85b850a8158dfc8aa1bcc/benchmarks/open-harness-bench/README.md#canonical-reference-qualification-experimental) specify the required cached Arrow inputs and expected qualification failure status (24 quarantined references). They also document the opt-in [local evaluator reference-bundle interface](https://github.com/OutcomeRouter/open/blob/7efc21338c77453f89f85b850a8158dfc8aa1bcc/benchmarks/open-harness-bench/tools/qualify_corpus.py): an evaluator-owned external bundle and restrictive-permission aggregate report, exercised by synthetic tests only. This is not yet an actual private holdout, model-training decontamination or security sandbox. It does not make untrusted execution safe. No new model trials or GPU spend; the work remains experimental; the December 26 main integration preserves those study boundaries.

## Experiments integrated from the public research branch

The experiments were recorded at commit
[`b1554fa`](https://github.com/OutcomeRouter/open/commit/b1554fa24dac5964b68f812680cdeff428e57ba2)
on a public experimental branch and integrated into `main` at
[`d35f378`](https://github.com/OutcomeRouter/open/tree/d35f3784a9debe60a327e75627e35940bbb7a4be/benchmarks/open-harness-bench)
on December 26, 2026. They extend the benchmark, not the paid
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

## Receipt consistency hardening

The experimental work, integrated into `main` and hardened at [d35f378](https://github.com/OutcomeRouter/open/tree/d35f3784a9debe60a327e75627e35940bbb7a4be/benchmarks/open-harness-bench) records the ordered check plan and matches each receipt to the Inspect score. A real two-epoch mock log exposed the previous defect: changing a successful score's metadata to a contradictory failure was accepted. The new comparison rejects that contradiction and a passing claim missing its final withheld check; it also rejects fabricated failure or timeout claims. The original two passes still compare correctly.

The [hash-locked CPU environments](https://github.com/OutcomeRouter/open/blob/d35f3784a9debe60a327e75627e35940bbb7a4be/benchmarks/open-harness-bench/locks/README.md) pin transitive dependencies and Python versions. The current runner passed 273 tests and grouped/qualified mock Inspect smoke checks. Earlier logs lacking a check plan need a fresh run. Recorded model results are unchanged and reference qualification was verified against the hardened runner. This is structural consistency, not authenticated execution or a security sandbox; no new model/GPU runs. The December 26 fast-forward and hardening pass integrated the tested code into main; no production or leaderboard claim follows.

## Reproduce recorded results

Run from an isolated checkout of `main` (at `d35f378` or the pinned research commit) in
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
isolated archive of this commit. The corpus audit checked 539 task IDs and reported zero failures: 90 synthetic references and 449 imported starting files only. The five JSON comparisons matched byte for byte. The
routing comparator accepted all 150 recorded outcomes across the tested
availability states. It tests simulated unavailability before dispatch, not
faults in a running fleet.

Replay checks the scorer and reported outcome against saved actions. It does
not rerun inference, establish model generalization, or verify a live cluster.

Additional offline checks passed at the same commit:

- [1.7B interaction replay](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/prefix-interaction-probe-deployed.json) matched the recorded JSON byte for byte.
- [Tool-description study](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/acme-wording.json): reducing owner interruptions to zero also produced six unsupported approval proposals.
- [SQLite crash/retry experiment](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/experiments/acme/crash_retry.py) reproduced the before-commit and after-commit cases. In each case, the eight writers produced one enqueue and seven replays.
