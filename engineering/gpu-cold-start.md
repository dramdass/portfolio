# Reducing GPU inference cold-start time

Upbound · NVIDIA Run:ai workshop · Dec 16, 2026 · Modelplane maintainer with Nic Cope and upstream contributors

[Case study](../case-studies/gpu-cold-start.md) · [Diagram spec](../diagrams/specs/gpu-cold-start.json)

![GPU checkpoint and restore readiness flow](../diagrams/gpu-cold-start.svg)

## Single-GPU measurement

We ran Qwen3-8B on vLLM 0.35 on one L4 GPU in EKS with EFS storing model weights and checkpoints, clearing filesystem caches between trials. Timers tracked elapsed wall clock from pod creation to Ready, covering container setup, the API server, and engine startup. vLLM sleep-mode checkpoint and resume endpoints allowed Snapshot to capture the initialized GPU process.

| Measurement | Seconds |
|---|---:|
| Cold total | 110 |
| Weight load portion | 16 |
| Compile, CUDA graphs, and KV-cache setup | 43 |
| Remaining pod and API initialization | 51 |
| Restored runs | 21 / 21 / 22 |
| Checkpoint capture (20 GB) | 163 |

![Cold launch versus checkpoint restoration](../diagrams/cold-start-results.svg)

In a separate vLLM 0.31 loader trial, Model Streamer and the default loader both became Ready in 149 seconds, showing that weight loading is not always the bottleneck.

## Upstream contributions

- Model Streamer [#520](https://github.com/dsx-ai-factory/model-streamer/pull/520) (open) proposes shared S3 transfer scheduling across objects. Median load time across three runs dropped from 0.54s to 0.29s for eight files and from 37.5s to 34.5s for a 16.4 GB model.
- Snapshot [#1544](https://github.com/ai-dynamo/snapshot/issues/1544) and [#1547](https://github.com/ai-dynamo/snapshot/pull/1547) (open) propose moving compatibility fingerprinting into Snapshot itself, so that restores are attempted only where engine images, commands, hardware, and drivers match.
- KAI Scheduler GPU-sharing contributions came from Nic Cope's separate work stream.

## Break-even arithmetic

Mean restored readiness across the three trials reached 21.3 seconds, saving 88.7 seconds per launch (about 5.2× faster readiness) against the 110-second cold run. Every restored instance answered an API request on unmodified vLLM.

If checkpoint capture sits on the critical path and takes 163 seconds of the same GPU resource, recovering that capture cost requires at least two compatible restores (`2 × 88.7s > 163s`). That break-even figure is directional arithmetic on one workload. Fleet economics also depend on off-critical-path capture scheduling, storage overhead, transfer bandwidth, compatible-node density, failure rates, and repeated cold baselines.

## Modelplane integration design and formal verification

[PR #747](https://github.com/modelplaneai/modelplane/pull/747) (open as of Dec 24, 2026) proposes integrating checkpoint restore into Modelplane. `InferenceCluster` declares supported checkpoint methods while the engine spec supplies its prepare, prepared, and resume hooks, keeping model definitions engine-focused while cluster software governs mechanics. Captures bind to a deployment and compatible node fingerprint. Any restore failure marks that key failed and falls back to cold startup instead of looping on recaptures.

The PR includes a TLA+ lifecycle specification checked with TLC across 2.6 million states. Its bounded invariants verify that only compatible checkpoints restore, failed keys do not recapture in a loop, and pods eventually become Ready through restore or cold start. Fleet rollout and multi-node testing remain future validation steps beyond the bounded model.

## Sources

- [NVIDIA workshop results and PRs](https://modelplane.ai/blog/run-ai-workshop)
- [Case study](../case-studies/gpu-cold-start.md)
