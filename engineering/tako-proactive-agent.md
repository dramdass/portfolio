# Always-on proactive intelligence agent — Engineering document

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; proactive agent development

Historical always-on proactive agent, confirmed by Dennis. No invented scheduler, event source, metrics or shipment claims.

## System boundary and architecture

Conceptual flow:

1. Ongoing data or context change
2. Relevance / novelty decision
3. Invoke search or analysis
4. Verify resulting evidence
5. Surface useful insight or remain silent

## Design choices and trade-offs

- Design for a different success criterion than reactive queries: the agent must decide when an event is important enough to warrant work or a notification. An unnecessary interruption is a failure even if the analysis is technically correct.
- Maintain state across repeated work, deduplicate unchanged findings, preserve the scope of authorized data and evaluate freshness at time of delivery. These are engineering requirements, not unsupported statements about the existing scheduler.
- Invoke the analysis agent only when the question is meaningful; validate outputs against data and expose evidence. Make silence a valid outcome when no change matters.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Product evolution | Always-on proactive agent | Movement beyond user-triggered request and analysis |
| Assessment unit | Potential recurring-workflow measure | Insight usefulness, correctness, timeliness, interruption cost — proposed metrics, not historical results |
| Scale context | Tako overall | Reported 10M+ queries through customer integrations; not attributable solely to proactive agent |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Replay a historical sequence with labeled high-value changes and non-events. Measure false alerts, missed insights, delivery latency, duplicate rates and correctness of generated analysis.
- Evaluate notification usefulness with human reviewers; track accepted insights vs interruptions and compute cost per actionable result.
- Test repeated events, stale context, delayed data, downstream errors and permission changes. Verify no external effects beyond authorized notification scope.

## Limitations and failure modes

No private implementation specifics, proactive-agent accuracy, costs or adoption figures established. This is a project overview and proposed evaluation framework.

## Next experiment or documentation task

Add a shareable event-to-insight example and acceptance test suite with a reliable negative/no-notification case.

## Evidence and references

- [Business analyst agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-business-analyst.md)
- [Tako product overview](https://github.com/dramdass/portfolio/blob/main/case-studies/tako.md)
