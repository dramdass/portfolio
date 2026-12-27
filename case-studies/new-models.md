# Day-zero serving and comparative benchmarks

**Context:** Upbound · Modelplane · Dec 2–4, 2026

**My role:** Principal AI Engineer, deployment, benchmark and published analysis

The practical test of an engine-neutral control plane came when Amazon released Ergo and Meta's Muse Spark Open was already available. We served Ergo the following day and ran both models on existing EKS Spot B300 nodes.

We staged Muse on SGLang with four GPUs and Ergo on vLLM with eight. Modelplane supplied deployment placement and a common endpoint, but real setup exposed gaps: DRA/device-plugin conflicts, root disk limits, model download settings and manual credentials. I documented them rather than present the result as effortless.

The rigorous comparison was the Muse recipe at the InferenceX benchmark point. Matching the published simulated speculative-decoding acceptance setting produced 49,097 total tok/s/GPU against a reference 47,916. With real decoding, it dropped to 44,806 and p90 interactivity to 80 tok/s. Benchmark simulation is not a customer-serving mode.

The measurements were made directly against the engines, unlike the short-prompt demo through the gateway. That distinction, and counting output separately from cached input, makes the comparison useful.

## From benchmark recipe to deployable configuration

Muse used four B300 GPUs with SGLang and DFlash; Ergo used eight with a digest-pinned vLLM nightly and DSpark. The BYO EKS nodes needed DRA rather than the old GPU plugin and sufficiently large weight staging disks. In [#711](https://github.com/modelplaneai/modelplane/pull/711) I published the working manifests with internal labels removed and the prerequisites documented. The manifest validator learned to accept digest-pinned prerelease vLLM builds. Validation also exposed the GPU-claim resize problem that later became [#717](https://github.com/modelplaneai/modelplane/pull/717).

The common gateway demo tested serving, streaming and tool calls. The separate benchmark bypassed the gateway for comparability and used long-conversation AgentX replay. By measuring actual decoded outputs separately from simulated speculative acceptance, I avoided treating a performance reproduction as a task-quality result. The published [recipe and raw exports](https://modelplane.ai/blog/muse-and-ergo-on-spot-b300) let readers inspect what ran; the [engineering note](../engineering/new-models.md) lists the configurations and observations.

## Architecture

![Day-zero inference | comparable measurement paths](../diagrams/new-models.svg)

*The dashboard and benchmark use distinct data paths. Simulated accepted-draft throughput must not be conflated with actual generated-token throughput.* [Diagram spec](../diagrams/specs/new-models.json).

## Measured results

![Muse Spark Open and Ergo throughput per GPU versus p90 interactivity](../diagrams/muse-pareto-results.svg)

*AgentX Pareto comparison separating simulated speculative decoding (4.05 accepted) from real decoding (~3.4 accepted) on Spot B300s.* [Chart spec](../diagrams/specs/muse-pareto-results.json).

## Sources

- [Muse and Ergo experiment, including manifests and raw exports](https://modelplane.ai/blog/muse-and-ergo-on-spot-b300)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Engineering notes](../engineering/new-models.md)
