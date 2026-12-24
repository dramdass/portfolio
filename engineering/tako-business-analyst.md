# A business analyst agent that writes code against data (engineering notes)

**Context:** Tako · Jul 2024–Jan 2026 (employment)

**My role:** Founding engineer, business analyst agent development

[Case study and diagram](../case-studies/tako-business-analyst.md) · [Diagram source](../diagrams/tako-business-analyst.dot)

## Data-to-result boundary

The core historical work was a code-execution analyst backed by warehouse data and semantic context. Instead of instructing an LLM to invent a derived answer, the agent created an executable computation against source data. The output could include analysis code and source artifacts.

The diagram illustrates the established functional relationships, not proprietary service deployment or security topology.

## Illustrated analytical test

Suppose a business wants month-over-month revenue growth by region, comparing comparable periods and showing the driver of change. One acceptable computation would retrieve aligned region/month rows; exclude incomplete periods; aggregate revenue in the same currency; calculate relative growth with zero-baseline handling; and return both the table and its chart. The visual discrepancy from incomplete or duplicated rows is a deterministic error regardless of whether a model writes polished prose.

A proposed benchmark would preserve source rows, code, results and expected responses. The historical résumé records JIT code-based analysis, reproducible outputs and <5s p90 response latency for the analyst/visualization agent. The workload mix and task-success rate are unpublished.

## Sources

- [Tako Connect analytics product](https://tako.com/tako-connect/)
- [Current public Tako Agent API](https://developer.tako.com/agent/)
- [Semantic search agent](tako-search-agent.md)
- [Case study](../case-studies/tako-business-analyst.md)
