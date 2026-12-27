# Open Harness Bench

Independent · OutcomeRouter · November 2026 · Founder, benchmark design and engineering

[Case study](../case-studies/open-harness-bench.md) · [Diagram spec](../diagrams/specs/open-harness-bench.json)

![Open Harness Bench fixed-case comparison flow](../diagrams/open-harness-bench.svg)

## Keeping comparisons fixed

| Boundary | Mechanism |
|---|---|
| Task | Versioned spec, starter files, ordered checks, and deadline |
| Execution | Fresh working directory, configured worker command, and visible examples |
| Scoring | Restore protected files, run checks in order, and require every check to pass |
| Comparison | Pair by task and epoch while rejecting fixture, runner, sandbox, or timeout mismatches |
| Reporting | Separate pass counts, failure counts, per-task deltas, actual spend, and unscored errors |

The public Inspect runner passes a prompt file to the worker in a local directory and captures the result. Logical separation between worker and scorer does not create OS security isolation, so run only trusted local workers. Withheld checks stay out of the prompt while remaining readable in the public checkout.

[Runner](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/orbench_eval.py) · [Task types](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/orbench/core.py) · [Comparison](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/tools/compare.py)

### Corpus

The initial committed audit covers 539 task IDs across HumanEval (164), MBPP (200), ClassEval (85), and synthetic tasks (90), plus a separate FizzBuzz demonstration task. That first audit regenerated and verified the 90 synthetic references and verified failing starter files on the 449 imported tasks whose reference solutions are outside the repo. The qualification pass below adds canonical reference checks across all 539 IDs.

[Audit report](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/corpus-audit.json) · [Selection experiment](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/selection-ablation.json)

## December 2026 reproducibility hardening (experimental)

The [follow-up commit 16c0cd7](https://github.com/OutcomeRouter/open/tree/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench) hardened corpus identity, fixture verification, and paired statistics without collecting new model runs. On December 26, 2026, I integrated that research branch into `main` and added receipt checks at [3af74e1](https://github.com/OutcomeRouter/open/tree/3af74e1fe44359b8704d9b939f7120b425d4e346/benchmarks/open-harness-bench).

| Boundary | Verified evidence |
|---|---|
| Corpus identity | 539 task IDs collapse into 529 exact-specification groups, with five duplicate groups accounting for ten redundant aliases. Group digests hash normalized task text and Python 3.13 starter ASTs. Semantic deduplication and decontamination stay out of scope |
| Frozen public regression split | 311 development, 115 validation, and 113 test task IDs with every exact group confined to one split. Because tasks and checks are public, the test split provides public regression coverage while private holdouts belong in a separate suite |
| First-pass audit | Verified all 539 IDs: 90 synthetic reference checks and 449 imported starter-failure checks at that revision |
| Comparison | Paired reports require matching task sets, epochs, fixture digests, and regression manifests, rejecting incomplete split coverage. Group-weighted averages prevent duplicate aliases from inflating effective sample size, and group-level paired bootstrap omits intervals when only one group exists |
| Fixture integrity | Checks source fixture digests around execution and scoring and refuses symlinks to catch accidental drift while leaving adversarial tampering out of scope |
| Regression suite | Clean tracked archive passed 228 tests (224 baseline plus four new). A mock Inspect smoke test ran four paired attempts across two IDs in one group to exercise runner and comparison boundaries |

Run the manifest check and grouped mock smoke from `benchmarks/open-harness-bench` on the pinned branch:

```sh
uv run --python 3.13 python tools/corpus_manifest.py --check results/corpus-manifest.json
uv run --python 3.13 --with-requirements requirements.txt bash tools/smoke_grouped.sh
```

The manifest depends on Python 3.13 AST normalization, and this hardening pass ran on CPU with zero model or GPU calls. Turning this harness into a true capability benchmark would require evaluator-private tasks, semantic-family grouping, frozen baselines, OS-isolated workers and verifiers, and fresh paired model runs.

[Public corpus manifest](https://github.com/OutcomeRouter/open/blob/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench/results/corpus-manifest.json) · [Corpus audit](https://github.com/OutcomeRouter/open/blob/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench/results/corpus-audit.json) · [Grouped comparison code](https://github.com/OutcomeRouter/open/blob/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench/tools/compare.py) · [Mock Inspect smoke](https://github.com/OutcomeRouter/open/blob/16c0cd7f68508dd3df9c24fed8c9893934ad2d3c/benchmarks/open-harness-bench/tools/smoke_grouped.sh)

### Second hardening pass: qualify canonical references

Commit [7efc213](https://github.com/OutcomeRouter/open/tree/7efc21338c77453f89f85b850a8158dfc8aa1bcc/benchmarks/open-harness-bench) runs every visible and withheld check against both the starter file and the canonical reference solution from pinned cached public dataset snapshots (or regenerated synthetic references). It qualifies 515 of 539 task IDs without editing any benchmark fixture or oracle.

| Collection | Reference-qualified | Total |
|---|---:|---:|
| HumanEval | 164 | 164 |
| MBPP | 176 | 200 |
| ClassEval | 85 | 85 |
| Synthetic | 90 | 90 |
| **Total** | **515** | **539** |

All 24 unqualified IDs come from MBPP and stay quarantined because their canonical references fail existing checks (11 `TypeError`, 10 `AssertionError`, 2 `NameError`, and 1 `IndexError`). The [qualification report](https://github.com/OutcomeRouter/open/blob/7efc21338c77453f89f85b850a8158dfc8aa1bcc/benchmarks/open-harness-bench/results/reference-qualification.json) records per-task outcomes, fixture and reference digests, and public dataset provenance without publishing raw reference solutions or checker output.

| Frozen public split | Qualified IDs / original IDs | Qualified exact groups |
|---|---:|---:|
| Development | 297 / 311 | 289 |
| Validation | 113 / 115 | 111 |
| Test | 105 / 113 | 105 |

Both comparison arms must opt into the same manifest and qualification report across the complete split so denominators do not shift. A clean tracked archive passed all 230 regression tests (224 baseline plus six new) alongside grouped and qualified mock Inspect smoke runs.

The [reproduction guide](https://github.com/OutcomeRouter/open/blob/7efc21338c77453f89f85b850a8158dfc8aa1bcc/benchmarks/open-harness-bench/README.md#canonical-reference-qualification-experimental) lists the cached Arrow inputs and expected 24 quarantined cases. It also documents an opt-in [local reference-bundle interface](https://github.com/OutcomeRouter/open/blob/7efc21338c77453f89f85b850a8158dfc8aa1bcc/benchmarks/open-harness-bench/tools/qualify_corpus.py) tested on synthetic inputs with restrictive report permissions. This pass ran without model trials or GPUs and leaves private holdouts, training decontamination, and OS sandboxing for separate work.

## Experiments integrated from the research branch

The experiments below ran on the experimental branch at [`b1554fa`](https://github.com/OutcomeRouter/open/commit/b1554fa24dac5964b68f812680cdeff428e57ba2) and entered `main` at [`3af74e1`](https://github.com/OutcomeRouter/open/tree/3af74e1fe44359b8704d9b939f7120b425d4e346/benchmarks/open-harness-bench) on December 26, 2026. They belong to the open benchmark research suite.

### Resolve layers before running

The branch includes an in-memory manifest resolver for harness artifacts like instructions and LoRA weights. It rejects malformed input and ambiguous bindings, along with paths escaping the manifest directory, digest mismatches, and LoRA base-model mismatches.

[Layer resolver](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/orbench/harness_layers.py)

### Separate context and action constraints

The exchange simulator starts from a revoked approval and logs every worker action alongside the final verdict. Sweeping all four combinations of prior history and state-aware action filtering isolates their interaction on identical case and seed pairs.

In the held-out 18-episode upgrade replay, both rollback and the frozen state-aware repair passed 18/18 cases, while unchanged upgrade and GEPA skill-text search each passed 6/18. All numbers apply strictly to those finite synthetic episodes.

![Open Harness Bench 2x2 interaction probe and 18-episode upgrade study](../diagrams/harness-interaction-results.svg)

[Interaction probe and replay](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/experiments/exchange_rl/prefix_interaction_probe.py) · [Upgrade study](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/upgrade-repair-handoff.json)

### Score the decision and replay the effect

The handoff study checks command type, request identity, and amount, then replays recorded decisions through a ledger enforcing scope, approval, and at-most-once rules. Self-review completed six of eight eligible attempts while handoff completed zero. The ledger blocked unsafe applies (four from self-review and two from handoff), showing why evaluators must track missed valid work alongside blocked unsafe actions.

Across multi-seed runs, the comparator averages pass rates within each task and weights every task equally. Paired bootstrap intervals resample task-level differences with replacement so extra seeds on one task cannot inflate statistical weight.

[Decisions](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/workflow-handoff.json) · [Ledger replay](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/workflow-handoff-ledger.json) · [Comparison code](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/tools/compare.py)

## Receipt consistency hardening

The hardened `main` revision at [3af74e1](https://github.com/OutcomeRouter/open/tree/3af74e1fe44359b8704d9b939f7120b425d4e346/benchmarks/open-harness-bench) records the ordered check plan and reconciles every checker receipt against the Inspect score. A two-epoch mock log revealed that mutating a passing score's metadata to a contradictory failure previously bypassed comparison checks. The updated comparator rejects contradictory metadata, passing claims missing their final withheld check, and fabricated failure or timeout receipts while preserving valid comparison on consistent runs.

[Hash-locked CPU environments](https://github.com/OutcomeRouter/open/blob/3af74e1fe44359b8704d9b939f7120b425d4e346/benchmarks/open-harness-bench/locks/README.md) pin Python versions and transitive dependencies. The same revision also adds a Wave 4 hardened Docker container sandbox ([orbench/sandbox.py](https://github.com/OutcomeRouter/open/blob/3af74e1fe44359b8704d9b939f7120b425d4e346/benchmarks/open-harness-bench/orbench/sandbox.py), [sandbox/Dockerfile.hardened](https://github.com/OutcomeRouter/open/blob/3af74e1fe44359b8704d9b939f7120b425d4e346/benchmarks/open-harness-bench/sandbox/Dockerfile.hardened), and [sandbox/compose.hardened.yaml](https://github.com/OutcomeRouter/open/blob/3af74e1fe44359b8704d9b939f7120b425d4e346/benchmarks/open-harness-bench/sandbox/compose.hardened.yaml)), selected with `-T sandbox=hardened-docker` and validated fail-closed for non-root `65532:65532`, read-only rootfs, dropped capabilities, `no-new-privileges`, `network_mode: none`, and resource-capped `tmpfs` mounts while keeping default `local` mode restricted to trusted local workers (and recording `sandbox_compose_sha256` in paired comparison metadata). The runner passed 288 unit and hardening tests plus grouped and qualified mock Inspect smoke runs, and re-verified reference qualification against the hardened code. Earlier logs lacking an ordered check plan need a fresh run. Recorded model results did not change, and structural receipt checking runs on CPU without cryptographic attestation, fresh GPU trials, or production leaderboard claims.

## Reproduce recorded results

From an isolated checkout of `main` at `3af74e1` (or the pinned research commit) inside `benchmarks/open-harness-bench` with Python and PyYAML installed, run these offline replay checks with zero model requests:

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

On December 24, 2026, an isolated archive passed all 224 baseline tests and every command above. The corpus audit passed all 539 task IDs (90 synthetic references and 449 imported starter checks), all five JSON replays matched byte for byte, and the routing comparator accepted all 150 recorded outcomes across simulated pre-dispatch availability states. Replay validates scoring logic against saved action logs without rerunning inference or live clusters.

Additional offline checks verified at the same commit:

- [1.7B interaction replay](https://github.com/OutcomeRouter/open/blob/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench/results/prefix-interaction-probe-deployed.json) matched recorded JSON byte for byte.
- [Tool-description study](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/results/acme-wording.json) showed that cutting owner interruptions to zero also introduced six unsupported approval proposals.
- [SQLite crash/retry test](https://github.com/OutcomeRouter/open/blob/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench/experiments/acme/crash_retry.py) reproduced both before-commit and after-commit crashes, with eight concurrent writers producing one enqueue and seven replays in each case.
