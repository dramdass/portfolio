# Day-zero serving and comparative benchmarks

**Context:** Upbound · Modelplane · Dec 2–4, 2026

**My role:** Principal AI Engineer; deployment, benchmark and published analysis

The practical test of an engine-neutral control plane came when Amazon released Ergo and Meta's Muse Spark Open was already available. We served Ergo the following day and ran both models on existing EKS Spot B300 nodes.

We staged Muse on SGLang with four GPUs and Ergo on vLLM with eight. Modelplane supplied deployment placement and a common endpoint, but real setup exposed gaps: DRA/device-plugin conflicts, root disk limits, model download settings and manual credentials. I documented them rather than present the result as effortless.

The rigorous comparison was the Muse recipe at the InferenceX benchmark point. Matching the published simulated speculative-decoding acceptance setting produced 49,097 total tok/s/GPU against a reference 47,916. With real decoding, it dropped to 44,806 and p90 interactivity to 80 tok/s. Benchmark simulation is not a customer-serving mode.

The measurements were made directly against the engines, unlike the short-prompt demo through the gateway. That distinction, and counting output separately from cached input, makes the comparison useful.

## Architecture and evidence

![Day-zero inference | comparable measurement paths](../diagrams/new-models.svg)

*The dashboard and benchmark use distinct data paths. Simulated accepted-draft throughput must not be conflated with actual generated-token throughput.* [Diagram source](../diagrams/new-models.dot).


## Sources and related work

- [Muse and Ergo experiment, including manifests and raw exports](https://modelplane.ai/blog/muse-and-ergo-on-spot-b300)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Engineering deep dive](../engineering/new-models.md)
