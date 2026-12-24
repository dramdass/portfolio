# Day-zero serving and comparative benchmarks — Engineering document

**Context:** Upbound · Modelplane · 2026

**My role:** Principal AI Engineer; deployment, benchmark and published analysis

Published Ergo and Muse Spark Open day-zero serving comparison, December 2026.

## System boundary and architecture

Conceptual flow:

1. Existing EKS / Spot B300 nodes
2. Modelplane placement
3. SGLang four GPUs / vLLM eight GPUs
4. Shared gateway
5. AgentX trace benchmark

## Design choices and trade-offs

- Use bring-your-own cluster support instead of waiting for first-class Spot provisioning. Verify device plugin and DRA driver ownership before enabling the serving stack.
- Use engine-appropriate quantization, tensor/expert parallelism, speculative decoding and cache settings as documented. Preserve exact versions rather than claiming untuned equivalence.
- Publish practical setup gaps: weight download and root disk behavior, provider constraints, and manually managed prerequisites. Do not hide operational work because a demo serves successfully.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Muse | 4 B300s; SGLang | Published comparison within a few percent of InferenceX on matching settings |
| Ergo | 8 B300s; vLLM | Deployed the day after model release |
| Benchmark distinction | Short-prompt ticker vs. AgentX | Long cached context changes per-GPU output rates; compare matching settings only |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Compare exact engine/model revisions, GPU configuration, context and completion distribution, concurrency, benchmark settings and measurement denominator. Retain raw exports.
- Monitor first-token time, p90 interactivity and throughput separately. Record total vs output tokens and distinguish measured numbers from chart-extracted comparison points.
- Verify interruption/restart behavior on Spot workloads and measure time and cost to rehydrate weights. Reproduce using the public recipe and benchmark client.

## Limitations and failure modes

Results are conditional on specific engines, hardware, workloads and tests. The matched Muse comparison does not establish universal performance for Ergo or other models; the short-prompt ticker is not the long-context benchmark.

## Next experiment or documentation task

Automate preflight checks for bring-your-own infrastructure, cache-friendly weight staging, multi-run benchmarking and Spot recovery validation.

## Evidence and references

- [Published methodology and benchmark results](https://modelplane.ai/blog/muse-and-ergo-on-spot-b300)
