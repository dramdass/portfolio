# Always-on proactive intelligence agent

**Context:** Tako · Jul 2024–Jan 2026 (employment)

**My role:** Founding engineer, proactive agent development

After the analyst agent, I built an always-on agent to investigate changes without waiting for a prompt.

The new problem was deciding when to investigate and whether the result warranted notifying the user.

I have not published its runtime, event sources or alert-quality metrics.

## Allow the system to decide not to act

A change can reflect missing data, routine fluctuation or a consequential event. Correct analysis alone cannot establish whether the notification is useful.

I would replay material changes and benign fluctuations, then measure event recall, false and duplicate alerts, stale data and cost per useful result. This is a proposed evaluation.

## Architecture

![Proactive intelligence | act or remain quiet](../diagrams/tako-proactive-agent.svg)

*Only always-on proactive analysis is confirmed. Triggers, state, filtering and notification policies are illustrative engineering decisions, not asserted Tako internals.* [Diagram spec](../diagrams/specs/tako-proactive-agent.json).

## Sources

- [Analyst agent](tako-business-analyst.md)
- [Tako overview](tako.md)
- [Engineering notes](../engineering/tako-proactive-agent.md)
