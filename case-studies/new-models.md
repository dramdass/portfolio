# Day-zero serving and comparative benchmarks

**Context:** Upbound · Modelplane · 2026

**My role:** Principal AI Engineer; deployment, benchmark and published analysis

Deployed two new large open-weight models across different engines and benchmarked realistic agentic traffic.

**1 day** — from Ergo release to serving.

## The problem

Open-weight model releases move quickly, and infrastructure abstractions are only useful if engineers can run new engines and models without waiting on a platform rewrite. We wanted to test deployment friction and serving performance with a realistic coding-agent workload.

## What we built

Using a bring-your-own EKS cluster of Spot B300 GPUs, we deployed Amazon Ergo on vLLM across eight GPUs and Meta Muse Spark Open on SGLang across four. Both used one OpenAI-compatible gateway. The work included hardware and storage setup, weight distribution, and engine-specific runtime configuration.

## What we measured

We served Ergo the day after its release and ran SemiAnalysis's AgentX benchmark against both deployments. Muse matched the published InferenceX B300 result within a few percent with the same benchmark settings. The short-prompt demo ticker is distinct from the agentic benchmark with long contexts; output and total-token rates are not interchangeable.

## What it showed

Fast model adoption depends on making infrastructure choices explicit, not hiding them. Publish the engine settings, benchmark client, raw exports and operational fixes so others can reproduce or challenge a result. Performance comparisons depend on the actual workload, concurrency, quantization and engine versions.

## Evidence & references

- [Published methodology and benchmark results](https://modelplane.ai/blog/muse-and-ergo-on-spot-b300)
