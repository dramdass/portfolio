# Reducing inference cold-start time (engineering notes)

**Context:** Upbound · NVIDIA Run:ai workshop · Dec 16, 2026

**My role:** Modelplane maintainer; worked with Nic Cope and upstream contributors

[Case study and diagram](../case-studies/gpu-cold-start.md) · [Diagram source](../diagrams/gpu-cold-start.dot)

## Experiment

Qwen3-8B, vLLM 0.35, one L4, EKS, EFS for weights/checkpoint; filesystem cache cleared between runs. Measured elapsed pod creation to Ready, including container setup, API process and engine startup. vLLM sleep-mode checkpoint/resume routes let Snapshot preserve the initialized GPU workload.

| Measurement | Seconds |
|---|---:|
| Cold total | 110 |
| Weights portion | 16 |
| Compile, CUDA graphs, KV-cache setup | 43 |
| Remaining pod/API initialization | 51 |
| Restores | 21 / 21 / 22 |
| Capture (20 GB) | 163 |

In a distinct vLLM 0.31 loader experiment, Model Streamer and default both reached Ready in 149s. The loader is not necessarily the bottleneck.

## Upstream work

- Model Streamer [#520](https://github.com/dsx-ai-factory/model-streamer/pull/520) uses shared S3 transfer scheduling across objects. Eight-file median fell from 0.54 to 0.29s; full 16.4GB model from 37.5 to 34.5s (three runs each).
- Snapshot [#1544](https://github.com/ai-dynamo/snapshot/issues/1544) and [#1547](https://github.com/ai-dynamo/snapshot/pull/1547): move compatibility fingerprint into the project that understands capture constraints. Keeping engine command/image and hardware/software match is essential to avoid an invalid restore.
- KAI Scheduler contributions were Nic's GPU-sharing work, not my cold-start implementation.

## Decision

Each restore saved ~89s in the test. Capture overhead is separate; storage, transfer bandwidth, compatible-node availability and expected replacement frequency determine the economics. Treat one cold measurement as directional until repeated on representative workloads. The key and normal-start fallback are orchestration design requirements, not established production results.

[Measured results figure](../diagrams/cold-start-results.svg). Measured cold readiness and three separate checkpoint restore runs.

### A deployment decision, not a universal speedup

For the measured workload, mean restored readiness was 21.3s. The observed difference from the single cold measurement was 88.7s, or approximately 5.2× faster readiness. If a capture is entirely incremental and costs 163s of the same critical-path resource, it would take at least two successful compatible restores (2 × 88.7s > 163s) to recover that time. This is an illustrative arithmetic threshold, not measured fleet economics: capture may run off the critical path; storage cost, transfer, failures, compatibility and repeated cold observations are not included.

## Modelplane integration design and formal verification

[PR #747](https://github.com/modelplaneai/modelplane/pull/747) is the proposed integration, open on Dec 24, 2026. It places checkpoint method on InferenceCluster while the engine declares its prepare/prepared/resume requests. This lets a model deployment remain engine-oriented while cluster software determines supported methods. A capture is keyed to the deployment and compatible node environment. A restore failure marks that key failed and falls back to normal startup; it is not recaptured indefinitely.

The PR describes a TLA+ lifecycle model checked with TLC over 2.6 million states. Its stated properties include compatible restores only, no looping on a failed key and eventual service restored or cold. These are bounded design-level guarantees, not proof of all failures in a running system. The three restores with unmodified vLLM each answered an API request. Actual integration rollout and representative fleet tests are not asserted.

## Sources

- [NVIDIA workshop results and PRs](https://modelplane.ai/blog/run-ai-workshop)
- [Case study](../case-studies/gpu-cold-start.md)
