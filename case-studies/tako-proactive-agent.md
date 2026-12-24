# Always-on proactive intelligence agent

**Context:** Tako · Jul 2024–Jan 2026 (employment; stage dates not specified)

**My role:** Founding engineer; proactive agent development

The last Tako capability I built was an always-on agent. It moves the product from "answer this question" to "notice something worth investigating" and then perform the work.

The distinction is important. Correct analysis is necessary but not sufficient for a proactive agent. It needs to decide whether a changing situation merits analysis and whether the result is worth surfacing. A system that draws a correct chart every time a value changes may still be worse than one that stays quiet.

I built the agent after the warehouse analyst. The exact runtime, event sources and alert-quality metrics are not public. The engineering note explains the additional evaluation boundary that makes the system different from on-demand analysis.

## Architecture and evidence

![Proactive intelligence | act or remain quiet](../diagrams/tako-proactive-agent.svg)

*Only always-on proactive analysis is confirmed. Triggers, state, filtering and notification policies are illustrative engineering decisions, not asserted Tako internals.* [Diagram source](../diagrams/tako-proactive-agent.dot).


## Sources and related work

- [Analyst agent](tako-business-analyst.md)
- [Tako overview](tako.md)
- [Engineering deep dive](../engineering/tako-proactive-agent.md)
