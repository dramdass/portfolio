# Capacity testing a self-hosted coding model

**Context:** Upbound · Project Champagne Part 5 · Oct 26, 2026 (publication)

**My role:** Principal AI Engineer; serving evaluation and publication

**The decision:** could ten engineering pilot users become a team of fifteen without worsening the responsiveness of their coding agents?

This was an inference capacity exercise, not a model accuracy leaderboard. Our engineers used GLM-5.3 through Claude Code, OpenCode and pi. The existing configuration was vLLM spanning two eight-GPU nodes, with 512K context. Actual usage averaged around 4,800 requests on a typical day; conversation histories were tens of thousands of tokens.

I designed and wrote up a comparison that used public AgentX traces as a proxy for our sparse real traffic, not a replay of private production logs. Each candidate had an off-peak GPU window and had to meet a predefined service bar. The 128K context recipe superficially improved latency by refusing long prompts. Separating prefill/decode over TCP proved impractical. SGLang was the most useful engine change; HiCache produced no measurable additional benefit because the cache was not full.

Two SGLang copies on four nodes (32 RTX PRO 6000 GPUs) passed through twenty simultaneous replay sessions. That supported trying the configuration for fifteen engineers at roughly the current GPU cost per session-hour. It does **not** establish that twenty people were onboarded or that production capacity maxed out at twenty.

[Full experiment and raw decision criteria below](../engineering/serving-capacity.md).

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
