# Reducing inference cold-start time

**Context:** Upbound · NVIDIA Run:ai workshop · Dec 16, 2026

**My role:** Modelplane maintainer; worked with Nic Cope and upstream contributors

At NVIDIA's Run:ai OSS workshop I investigated cold-start latency for inference engines. Nic Cope tackled GPU sharing. My question was whether weight-loading changes were worth pursuing when engines still spend time initializing kernels and memory.

On an EKS node, one L4 running Qwen3-8B was ready in 110 seconds from a cold start. Weight loading accounted for 16 seconds, compilation/cache setup for 43, and remaining pod/API startup for 51. Restoring from NVIDIA Snapshot took 21, 21 and 22 seconds. Capturing the checkpoint took 163 seconds and occupied about 20 GB. A separate loader comparison found no end-to-end readiness gain.

I also worked on upstream changes to parallel S3 downloads and a snapshot compatibility key. That key is important: an orchestrator must select a compatible node *before* creating a restore pod, since the snapshot implementation did not fall back to a cold start on incompatibility.

The outcome was a useful distinction between loading model files and restoring initialized execution state, with a design direction for Modelplane. The numbers are workshop observations, not a fleet-wide latency claim.

## The bottleneck is initialized state

Measure pod creation to Ready, not just object download. Weight loading occupied only 16 of the measured 110 seconds. A faster loader does not remove kernel compilation, graph capture or API initialization. Restoring initialized state can. Capture is a separate cost (163 seconds and about 20 GB) and a restore must be compatible with the node's hardware and software. A nominal optimization can otherwise become a failed rollout.

My [Modelplane snapshot design #747](https://github.com/modelplaneai/modelplane/pull/747) proposes a cluster-selected checkpoint method with three engine-supplied requests: prepare, check prepared and resume. It was tested on one L4 on EKS with unmodified vLLM 0.35 and Snapshot v0.3.2. The three recovered pods answered API requests. One checkpoint is proposed per deployment/node key, with a failed key reverting to cold starts rather than looping. The PR contains a bounded TLA+ model, checked over 2.6 million states, of compatibility, failure-loop prevention and eventual service in the model. This was an open design PR on Dec 24, not a released Modelplane capability or a proof of the running service. [Measured experiment and upstream changes](../engineering/gpu-cold-start.md).

## Architecture

![Inference readiness | checkpoint and restore](../diagrams/gpu-cold-start.svg)

*The measured cold-start components sum to 110 seconds; snapshot creation is a separate one-time cost. The three restored readiness measurements are individual runs.* [Diagram spec](../diagrams/specs/gpu-cold-start.json).

## Measured results

![Measured cold readiness and three separate checkpoint restore runs.](../diagrams/cold-start-results.svg)

*Measured cold readiness and three separate checkpoint restore runs.*

See [formal verification across systems](formal-verification.md).

## Sources

- [NVIDIA workshop results and PRs](https://modelplane.ai/blog/run-ai-workshop)
- [Engineering notes](../engineering/gpu-cold-start.md)
