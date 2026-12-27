# Always-on intelligence agent

Tako · Jul 2024 to Jan 2026 · Founding engineer, always-on monitoring agent

[Case study](../case-studies/tako-proactive-agent.md) · [Diagram spec](../diagrams/specs/tako-proactive-agent.json)

![Always-on intelligence act-or-withhold decision flow](../diagrams/tako-proactive-agent.svg)

## Historical scope

I built Tako's always-on intelligence agent after the warehouse analyst agent. Its scheduler, data feeds, delivery channels, and production usage metrics remain unpublished.

## Illustrative decision and evaluation design

An always-on monitoring loop checks for metric deviations and pulls backing data, then compares against alert thresholds before notifying the user or withholding output. Duplicate suppression and freshness checks prevent repeated alerts on stale data.

An offline replay suite can mix real metric shifts with routine noise, tracking missed events alongside stale facts and repeat alerts. A full historical retrospective would require sanitized alert and non-alert traces with state retention windows, plus compute spend and alert latency with user utility data.

## Sources

- [Analyst agent](tako-business-analyst.md)
- [Tako overview](tako.md)
- [Case study](../case-studies/tako-proactive-agent.md)
