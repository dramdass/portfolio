# Capacity testing a self-hosted coding model

Upbound · Oct 26, 2026 · Principal AI Engineer, serving evaluation and write-up

[Case study](../case-studies/serving-capacity.md) · [Diagram spec](../diagrams/specs/serving-capacity.json)

![Serving capacity replay and acceptance loop](../diagrams/serving-capacity.svg)

## Workload and acceptance contract

Two weeks of pilot traffic shaped the test workload. The baseline ran one multi-node vLLM deployment across 16 RTX PRO 6000 GPUs with prefix caching and multi-token prediction enabled. Pilot prompts had a 59K-token median and a 125K-token p90. For repeatable load, the harness replayed public AgentX coding traces across long-prompt and short-prompt cohorts mixed to mirror pilot traffic. AgentX runs closed loop, so slower serving setups receive fewer requests over a fixed window.

| Acceptance measure | Threshold |
|---|---:|
| P90 time to first token | ≤5.3 s |
| Stream interactivity at slow tail | ≥10 tokens/s |
| Request and abandoned-turn error rate | <2% |
| Target and stress concurrency | 15 / 20 sessions |

Each candidate ran preflight checks, correctness smoke tests, and stepped load sweeps inside a two-hour window. Modelplane mapped gateway and engine telemetry into a common comparison surface independent of any specific agent harness.

## Decision table

| Setup | GPUs | Held sessions on mixed replay | GPU $/session-hour |
|---|---:|---:|---:|
| vLLM baseline | 16 | ~10 | 2.88 |
| SGLang | 16 | ~11 | 2.72 |
| Two vLLM copies | 32 | ~14 (uncertain at 15) | 4.03 |
| Two SGLang copies + HiCache | 32 | ~19 | 3.00 |
| Two SGLang copies | 32 | ≥20 (highest tested) | ≤2.88 |

![Capacity at service targets](../diagrams/capacity-results.svg)

Nominal GPU pricing uses $28.80/hour for 16 GPUs and $57.60/hour for 32. The two-copy SGLang winner cost more per token than the baseline ($0.78 versus $0.63 per million including cached input), yet passed through the 20-session stress step (above the 15-session target) at or below baseline cost per passing session-hour. Among setups meeting the 15-session target, it offered the lowest GPU cost per passing session-hour.

## Incidents and measurement fixes

- Context truncation initially improved latency charts by dropping rejected turns from the distribution. Counting rejections as errors removed that reporting bias.
- Splitting prefill and decode over non-RDMA networking stalled KV cache transfers, so we abandoned that topology.
- Client cancellations sometimes failed to reach the engine, leaving unbounded generations burning GPU capacity after callers disconnected. We capped generation length and added live gateway request visibility in [#548](https://github.com/modelplaneai/modelplane/pull/548).
- Short-prompt workers spawned more concurrent subagent calls, showing prompt length alone could not forecast fleet load.

## Experimental limits

Each recipe ran one sweep, synthetic trace tokens alter speculative draft acceptance, and testing stopped at 20 concurrent sessions without probing the hard ceiling. Because the study also uncovered tool-call failures invisible to latency charts, the rollout plan paired a live canary with concurrent correctness checks under load.

## Production observability follow-through

[#548](https://github.com/modelplaneai/modelplane/pull/548) exposed active gateway requests to diagnose cancellation leaks and stuck generations. Later, [#638](https://github.com/modelplaneai/modelplane/pull/638) proposed an observe-only fleet gateway counter for tool-call schema failures where a parser turns malformed calls into empty arguments that otherwise look like successful requests. That PR needed upstream support and closed without merging, so it remains a diagnostic design.

Separately, [#613](https://github.com/modelplaneai/modelplane/pull/613) added DRA-aware GPU metric attribution through pod labels and collector mapping. That PR excluded managed GKE exporters and left real-GPU verification pending at merge.

## Sources

- [Serving-capacity experiment](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Modelplane API design, July 2026](https://modelplane.ai/blog/how-we-designed-modelplane)
- [Case study](../case-studies/serving-capacity.md)
