# Day-zero serving and comparative benchmarks — Engineering document

**Context:** Upbound · Modelplane · Dec 2–4, 2026

**My role:** Principal AI Engineer; deployment, benchmark and published analysis

[Architecture diagram and case study](../case-studies/new-models.md) · [Editable diagram](../diagrams/new-models.dot)

## Deployment boundary

| Model | Engine | Checkpoint | GPUs | Benchmark sessions |
|---|---|---|---:|---:|
| Muse Spark Open (816B, 42B active) | SGLang | NVFP4 | 4 B300 | 38 |
| Ergo (1.1T, 55B active) | vLLM nightly | MXFP4 | 8 B300 | 41 |

Modelplane build between v0.6 and v0.7; EKS Spot nodes, BYO cluster because native Spot provisioning was unavailable. ModelService brought both behind the gateway for functional demos. Automated load ran in-cluster directly against each engine for comparable AgentX methodology.

## Measurements and comparability

| Run | Total tokens/s/GPU | Output tokens/s/GPU | P90 interactivity | P90 TTFT |
|---|---:|---:|---:|---:|
| InferenceX Muse simulated | 47,916 | 325 | 108 | 5.4s |
| Our Muse simulated | 49,097 | 331 | 109 | 5.4s |
| Our Muse real | 44,806 | 305 | 80 | 7.9s |
| Our Ergo real | 30,838 | 206 | 72 | 0.5s |

One run per row. Muse simulated acceptance length 4.05 versus ~3.4 actual; simulation can keep incorrect draft tokens and is for performance comparison only. ~97% cached prompt tokens for Muse explains why total tokens are so much greater than generated tokens. Demo throughput (2K-token synthetic input) cannot be interchanged with long-context AgentX.

## Bugs and fixes

BYO setup required removing the old GPU device plugin in favor of DRA. Weight staging consumed 1.5 TB root disks; enabling parallel Hugging Face transfer improved the observed download rate. Resizing Muse from an eight-GPU to four-GPU replica exposed a stale ResourceClaimTemplate ([#710](https://github.com/modelplaneai/modelplane/issues/710)); v0.8 fixes the rollout. Full recipes, benchmark client and raw exports are linked in the original article. It is a useful reproduction, not a randomized engine competition between equivalent models.

## Code and manifest evidence

[#711](https://github.com/modelplaneai/modelplane/pull/711) merged working Muse/Ergo recipes on BYO EKS Spot B300s Dec 3; [#712](https://github.com/modelplaneai/modelplane/pull/712) backported them to release 0.7. The PR describes serving, streaming and tool calls via InferenceGateway, 38 Muse and 41 Ergo benchmark sessions, and a successful 190-manifest validation run. It explicitly excludes internal labels, requires sufficient disk space for weights and distinguishes a digest-pinned prerelease image from a stable release.

The immutable four-vs-eight-GPU resize issue was addressed in [#717](https://github.com/modelplaneai/modelplane/pull/717), with a new hash-keyed claim template and rollout tests. It is separate from the benchmark numbers above.

## Sources and related work

- [Muse and Ergo experiment, including manifests and raw exports](https://modelplane.ai/blog/muse-and-ergo-on-spot-b300)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Case study](../case-studies/new-models.md)
