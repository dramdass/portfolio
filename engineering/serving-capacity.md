# Capacity testing a self-hosted coding model — Engineering document

**Context:** Upbound · Project Champagne Part 5 · Oct 26, 2026 (publication)

**My role:** Principal AI Engineer; serving evaluation and publication

[Architecture diagram and case study](../case-studies/serving-capacity.md) · [Editable diagram](../diagrams/serving-capacity.dot)

## Workload and acceptance contract

Two weeks of pilot observation informed the workload profile. The baseline was 16 RTX PRO 6000 GPUs, one multi-node vLLM deployment, prefix caching and multi-token prediction. Median prompt length was 59K tokens; p90 was 125K. For repeated load, the test used public AgentX coding traces, with long- and short-prompt cohorts and a mix approximating pilot traffic. AgentX is closed loop: a slower configuration gets fewer requests.

| Acceptance measure | Threshold |
|---|---:|
| P90 time to first token | ≤5.3 s |
| Stream interactivity at the slow end | ≥10 tokens/s |
| Request/abandoned-turn error rate | <2% |
| Target / stress concurrency | 15 / 20 sessions |

The rig ran preflight, correctness smoke tests and stepped load sweeps, keeping each candidate within a two-hour experimental window. It compared common gateway and engine metrics mapped through Modelplane, rather than depending on a particular agent harness.

## What changed the decision

| Setup | GPUs | Held sessions, mixed replay | GPU $/session-hour |
|---|---:|---:|---:|
| vLLM baseline | 16 | ~10 | 2.88 |
| SGLang | 16 | ~11 | 2.72 |
| two vLLM copies | 32 | ~14 (uncertain at 15) | 4.03 |
| two SGLang copies + HiCache | 32 | ~19 | 3.00 |
| two SGLang copies | 32 | ≥20 (highest tested) | ≤2.88 |

The nominal capacity cost uses $28.80/hour for 16 GPUs and $57.60/hour for 32. The winner had *higher* token cost than baseline ($0.78 vs $0.63 per million including cached input). The appropriate unit for onboarding engineers was cost at the session SLO, not lowest cost per token.

## Incidents and measurement fixes

- Context truncation looked good because rejected turns vanished from the latency distribution. Rejections were included in errors.
- The split-engine experiment transferred KV cache over non-RDMA networking and stalled. It was abandoned.
- Client cancellations did not always propagate to the engine. Unbounded generations occupied capacity after callers left. We bounded generation length and added visibility into live gateway requests ([#548](https://github.com/modelplaneai/modelplane/pull/548)).
- Workers with short prompts generated more concurrent subagent requests; prompt length alone was insufficient to forecast fleet load.

## Limits

One sweep per recipe; synthetic trace tokens alter draft acceptance. The upper ceiling was not measured. The proposed rollout was a live canary with correctness tests running concurrently under load. This distinction matters because the study found tool-call errors that latency metrics did not expose.

[Measured results figure](../diagrams/capacity-results.svg). Observed passing session counts and GPU cost per passing session-hour across the tested serving recipes..

## Production-observability follow through

[#548](https://github.com/modelplaneai/modelplane/pull/548) was the active-request visibility change associated with client cancellation and stuck generations. [#638](https://github.com/modelplaneai/modelplane/pull/638) subsequently proposed observing tool-call schema failures at the fleet gateway. The gateway sees the input tool declarations and returned tool call; parser-converted empty arguments may otherwise look like a successful request. The proposed counter and mapping were observe-only and required upstream support; the PR is closed without merge, so this is evidence of a diagnosis and design, not an installed metric.

[#613](https://github.com/modelplaneai/modelplane/pull/613) adds DRA-aware GPU metric attribution via pod labels and the collector. Its PR explicitly excludes managed GKE exporter and notes real GPU verification still pending at the time. GPU attribution, serving correctness and throughput have separate evidence boundaries.

## Sources and related work

- [Project Champagne Part 5: original experiment](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Modelplane API design, July 2026](https://modelplane.ai/blog/how-we-designed-modelplane)
- [Case study](../case-studies/serving-capacity.md)
