# Always-on proactive intelligence agent (engineering notes)

**Context:** Tako · Jul 2024–Jan 2026 (employment)

**My role:** Founding engineer, proactive agent development

[Case study and diagram](../case-studies/tako-proactive-agent.md) · [Diagram source](../diagrams/tako-proactive-agent.dot)

## Historical scope

I built this agent after the warehouse analyst. Its scheduler, feeds, delivery mechanism and usage metrics are unpublished.

## Evaluation design

A monitoring agent could detect a deviation in a metric, retrieve source data, calculate a comparison and decide whether to notify. Repeated alerts require deduplication, and results need freshness checks. This is an illustrative workflow.

An evaluation could replay meaningful and routine changes, measuring missed events, stale facts and repeated low-value alerts.

## Evidence needed for a full retrospective

A sanitized alert and non-alert trace, state lifetime, and measured cost, latency and usefulness would support a retrospective.

## Sources

- [Analyst agent](tako-business-analyst.md)
- [Tako overview](tako.md)
- [Case study](../case-studies/tako-proactive-agent.md)
