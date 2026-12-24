# A business analyst agent that writes code against data — Engineering document

**Context:** Tako · Jul 2024–Jan 2026 (employment; stage dates not specified)

**My role:** Founding engineer; business analyst agent development

## Architecture diagram

![Analyst agent | just-in-time analysis](../diagrams/tako-business-analyst.svg)

*The confirmed components are a semantic data layer, generated code, warehouse data and sandbox execution. Exact tools and safeguards are not released.* [Diagram source](../diagrams/tako-business-analyst.dot).

## Data-to-result boundary

The core historical work was a code-execution analyst backed by warehouse data and semantic context. Instead of instructing an LLM to invent a derived answer, the agent created an executable computation against source data. The output could include analysis code and source artifacts.


The diagram illustrates the established functional relationships, not proprietary service deployment or security topology.

## Illustrated analytical test

Suppose a business wants month-over-month revenue growth by region, comparing comparable periods and showing the driver of change. One acceptable computation would retrieve aligned region/month rows; exclude incomplete periods; aggregate revenue in the same currency; calculate relative growth with zero-baseline handling; and return both the table and its chart. The visual discrepancy from incomplete or duplicated rows is a deterministic error regardless of whether a model writes polished prose.

A useful benchmark would persist source rows, generated code, result and testable expected responses. That is proposed evaluation methodology, not a claim that a particular benchmark had that form in the historical product. The historical résumé establishes JIT code-based analysis and reproducible outputs, and records <5s p90 response latency on the analyst/visualization agent. It does not give the timing distribution, workload mix or task-success rate. This preserves the boundary between the real capability and how I would verify it today.

## Sources and related work

- [Tako Connect analytics product](https://tako.com/tako-connect/)
- [Current public Tako Agent API](https://developer.tako.com/agent/)
- [Semantic search agent](tako-search-agent.md)
- [Case study](../case-studies/tako-business-analyst.md)
