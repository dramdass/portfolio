# Always-on proactive intelligence agent — Engineering document

**Context:** Tako · Jul 2024–Jan 2026 (employment; stage dates not specified)

**My role:** Founding engineer; proactive agent development

## Architecture diagram

![Proactive intelligence | act or remain quiet](../diagrams/tako-proactive-agent.svg)

*Only always-on proactive analysis is confirmed. Triggers, state, filtering and notification policies are illustrative engineering decisions, not asserted Tako internals.* [Diagram source](../diagrams/tako-proactive-agent.dot).

## What is confirmed

I built an always-on proactive agent following the warehouse analyst work. That is the historical implementation claim. It is not a claim about the exact scheduler, source feeds, interval, delivery mechanism, or measured usage. The overall Tako query figure should not be attributed to the proactive agent.

## Why the problem is technically distinct

Illustrative workflow: an ongoing monitor notices an unexpected deviation in a financial measure, obtains source data, generates the relevant comparison, and determines if it warrants a notification. A robust system would avoid notifying again when nothing materially changed and recheck data freshness before surfacing it. Returning a correct result for a user-requested query is a different objective from deciding whether to run and interrupt.

A meaningful evaluation would replay meaningful changes and routine fluctuations, with failures for missed actionable events, stale/incorrect facts and repeated low-value alerts. A correct computed result without useful timing is insufficient. This example and evaluation are conceptual; they are not a recovered internal design.

## Evidence needed for a full retrospective

A redacted trigger→analysis→notification trace, including a non-alert case, the state lifetime and a measured cost/latency/utility outcome would let me describe the actual implementation instead of inventing it. Until then this is a concise career note rather than a full architecture report.

## Sources and related work

- [Analyst agent](tako-business-analyst.md)
- [Tako overview](tako.md)
- [Case study](../case-studies/tako-proactive-agent.md)
