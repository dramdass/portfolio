# Capacity testing a self-hosted coding model

**Context:** Upbound · Project Champagne Part 5 · Oct 26, 2026 (publication)

**My role:** Principal AI Engineer; serving evaluation and publication

**The decision:** could ten engineering pilot users become a team of fifteen without worsening the responsiveness of their coding agents?

This was an inference capacity exercise, not a model accuracy leaderboard. Our engineers used GLM-5.3 through Claude Code, OpenCode and pi. The existing configuration was vLLM spanning two eight-GPU nodes, with 512K context. Actual usage averaged around 4,800 requests on a typical day; conversation histories were tens of thousands of tokens.

I designed and wrote up a comparison that used public AgentX traces as a proxy for our sparse real traffic, not a replay of private production logs. Each candidate had an off-peak GPU window and had to meet a predefined service bar. The 128K context recipe superficially improved latency by refusing long prompts. Separating prefill/decode over TCP proved impractical. SGLang was the most useful engine change; HiCache produced no measurable additional benefit because the cache was not full.

Two SGLang copies on four nodes (32 RTX PRO 6000 GPUs) passed through twenty simultaneous replay sessions. That supported trying the configuration for fifteen engineers at roughly the current GPU cost per session-hour. It does **not** establish that twenty people were onboarded or that production capacity maxed out at twenty.

[Full experiment and raw decision criteria below](../engineering/serving-capacity.md).

## The workload determines the operating point

Closed-loop replay is not fixed QPS: a session waiting for a response cannot immediately issue another turn. The pilot's median prompt was 59K tokens and p90 was 125K. Shorter subagent calls could create higher concurrency than that average suggests. I used public AgentX traces to construct repeatable cohorts rather than expose production conversations, and applied the same acceptance thresholds while changing engine, context, topology and copies. Rejected turns had to be counted: a context cap that refuses difficult inputs can otherwise make latency look artificially better.

The split prefill/decode experiment stalled over non-RDMA KV transfer. SGLang was the useful change; HiCache did not add measurable capacity in that trial because the cache had room. An abandoned client could also leave generation consuming resources. The [request telemetry change #548](https://github.com/modelplaneai/modelplane/pull/548) made it possible to see live gateway requests.

## Cost per useful session

The baseline was $28.80/hour for about ten passing sessions; the candidate was $57.60/hour for at least twenty. This gives roughly $2.88 per sustained passing session-hour in both cases, despite doubled GPU allocation. The candidate cost more per million tokens. That is not a contradiction; a lower token unit cost need not yield a lower cost for a responsive engineering session.

Malformed tool outputs also occurred while serving metrics looked healthy. A subsequent observe-only schema-mismatch metric was proposed ([#638](https://github.com/modelplaneai/modelplane/pull/638)); it was not merged at the time of this review. The measured candidate supported a canary with correctness testing under live load, not a claim that twenty people had already been onboarded. [Full recipe table and experiment contract](../engineering/serving-capacity.md).

## Architecture and evidence

![Serving capacity | replay and acceptance](../diagrams/serving-capacity.svg)

*A replay client drives the application-shaped load; telemetry determines the acceptance boundary. Twenty sessions was the last tested stress step, not a maximum-capacity claim.* [Diagram source](../diagrams/serving-capacity.dot).


## Measured results

![Observed passing session counts and GPU cost per passing session-hour across the tested serving recipes.](../diagrams/capacity-results.svg)

*Observed passing session counts and GPU cost per passing session-hour across the tested serving recipes.*

## Sources and related work

- [Project Champagne Part 5: original experiment](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Modelplane API design, July 2026](https://modelplane.ai/blog/how-we-designed-modelplane)
- [Engineering deep dive](../engineering/serving-capacity.md)
