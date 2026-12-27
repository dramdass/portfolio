# Day-zero serving on Spot B300s

Upbound · Modelplane · Dec 2 to 4, 2026 · Principal AI Engineer, deployment, benchmarks, and write-up

[Case study](../case-studies/new-models.md) · [Diagram spec](../diagrams/specs/new-models.json)

![Day-zero inference measurement paths](../diagrams/new-models.svg)

## Deployment boundary

| Model | Engine | Checkpoint | GPUs | Benchmark sessions |
|---|---|---|---:|---:|
| Muse Spark Open (816B, 42B active) | SGLang | NVFP4 | 4 B300 | 38 |
| Ergo (1.1T, 55B active) | vLLM nightly | MXFP4 | 8 B300 | 41 |

We ran a Modelplane build between v0.6 and v0.7 on BYO EKS Spot nodes while native Spot provisioning remained unavailable. `ModelService` exposed both models behind `InferenceGateway` for functional streaming and tool-call demos. Automated AgentX load ran in-cluster directly against each engine to keep benchmark methodology comparable.

## Measurements and comparability

| Run | Total tokens/s/GPU | Output tokens/s/GPU | P90 interactivity | P90 TTFT |
|---|---:|---:|---:|---:|
| InferenceX Muse simulated | 47,916 | 325 | 108 | 5.4s |
| Our Muse simulated | 49,097 | 331 | 109 | 5.4s |
| Our Muse real | 44,806 | 305 | 80 | 7.9s |
| Our Ergo real | 30,838 | 206 | 72 | 0.5s |

![Muse Spark Open and Ergo throughput per GPU versus p90 interactivity](../diagrams/muse-pareto-results.svg)

Each row reflects one run. Muse simulated speculative decoding reached an acceptance length of 4.05 compared with ~3.4 on real decoding because simulation keeps incorrect draft tokens for throughput comparison only. Roughly 97% cached prompt tokens on Muse explain the large gap between total tokens and generated tokens. Short 2K-token synthetic demo prompts produce very different throughput than long-context AgentX sessions and belong outside the benchmark table.

## Bugs uncovered during bring-up

BYO EKS bring-up required removing the legacy GPU device plugin so DRA could allocate devices cleanly. Staging the 816B and 1.1T checkpoints saturated 1.5 TB root disks until we expanded storage and enabled parallel Hugging Face transfers to raise download rates. Resizing Muse from an eight-GPU replica to four GPUs also exposed an immutable `ResourceClaimTemplate` bug ([issue #710](https://github.com/modelplaneai/modelplane/issues/710)) that v0.8 later resolved.

The published write-up links full manifests, the benchmark client, and raw exports. These trials reproduce public serving recipes on Spot hardware and omit a controlled head-to-head engine comparison.

## Merged manifests and fixes

[#711](https://github.com/modelplaneai/modelplane/pull/711) merged working Muse and Ergo recipes on BYO EKS Spot B300s on Dec 3, and [#712](https://github.com/modelplaneai/modelplane/pull/712) backported them to release 0.7. That PR verifies serving, streaming, and tool calls through `InferenceGateway` while passing a 190-manifest validation suite. It documents 38 Muse and 41 Ergo benchmark sessions and excludes internal labels. It also notes root-disk requirements alongside digest-pinned prerelease images.

Separately, [#717](https://github.com/modelplaneai/modelplane/pull/717) fixed the four-versus-eight-GPU resize defect with hash-keyed claim templates and rollout tests.

## Sources

- [Muse and Ergo experiment, manifests, and raw exports](https://modelplane.ai/blog/muse-and-ergo-on-spot-b300)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Case study](../case-studies/new-models.md)
