# Always-on proactive intelligence agent

**Context:** Tako · Jul 2024–Jan 2026 (employment; stage dates not specified)

**My role:** Founding engineer; proactive agent development

The last Tako capability I built was an always-on agent. It moves the product from "answer this question" to "notice something worth investigating" and then perform the work.

The distinction is important. Correct analysis is necessary but not sufficient for a proactive agent. It needs to decide whether a changing situation merits analysis and whether the result is worth surfacing. A system that draws a correct chart every time a value changes may still be worse than one that stays quiet.

I built the agent after the warehouse analyst. The exact runtime, event sources and alert-quality metrics are not public. The engineering note explains the additional evaluation boundary that makes the system different from on-demand analysis.

## Allow the system to decide not to act

A change in a metric may reflect missing data, routine fluctuation or a consequential event. The proactive agent adds a decision about when to investigate. Correct conventional answers are not sufficient: a stream of correct but low-value notifications can still be a poor product.

An illustrative verification design would replay meaningful changes and benign variations and measure actionable-event recall, false alerts, duplicates, stale data and cost per useful result. An appropriate decision to remain quiet is not a failure. These are the additional constraints of a proactive interface, rather than a claim about Tako's private state machine, event feeds, scheduling or notification policies. A sanitized trace of an alert and a non-alert outcome would establish the specific implementation.

## Architecture and evidence

![Proactive intelligence | act or remain quiet](../diagrams/tako-proactive-agent.svg)

*Only always-on proactive analysis is confirmed. Triggers, state, filtering and notification policies are illustrative engineering decisions, not asserted Tako internals.* [Diagram source](../diagrams/tako-proactive-agent.dot).


## Sources and related work

- [Analyst agent](tako-business-analyst.md)
- [Tako overview](tako.md)
- [Engineering deep dive](../engineering/tako-proactive-agent.md)
