# Tako: real-time search and data agents (engineering notes)

**Context:** Tako · Jul 2024–Jan 2026

**My role:** Founding engineer, search, applied AI, evaluation and product delivery

[Case study and diagram](../case-studies/tako.md) · [Diagram source](../diagrams/tako.dot)

## Four layers, four evaluation boundaries

The systems were built in succession.

| Capability | Concrete work | Evidence boundary |
|---|---|---|
| Search | Optimized LLM calls in the synchronous API | <1s p90 latency; 99.9% contractual uptime SLA |
| Search agent | OpenSearch semantic knowledge graph + classifiers | nDCG, pass@k and side-by-side evaluation |
| Analysis | Generated code run against warehouse data | Reproducible analysis artifacts, not a reported accuracy rate |
| Proactive | Always-on intelligence | Capability, not a measured agent retention or alert-quality claim |

The product served more than 10 million queries through two integrations during its peak period. It is a historical figure; exact aggregation period and attribution are unspecified.

## Why separate them?

The search API has a fixed deadline. Retrieval must resolve entities and metrics before generation. Analysis requires computation and data lineage. The proactive agent must decide when to spend resources and interrupt users.

The linked public documentation describes current interfaces. The individual case studies distinguish historical work from proposed evaluation methods.

## Sources

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search service](tako-search-api.md)
- [Semantic retrieval](tako-search-agent.md)
- [Analysis](tako-business-analyst.md)
- [Proactive agent](tako-proactive-agent.md)
- [Case study](../case-studies/tako.md)
