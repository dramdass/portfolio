# Tako: real-time search and data agents

Tako · Jul 2024 to Jan 2026 · Founding engineer across search, applied AI, evaluation, and product delivery

[Case study](../case-studies/tako.md) · [Diagram spec](../diagrams/specs/tako.json)

![Tako four successive product capabilities](../diagrams/tako.svg)

## Four layers, four evaluation boundaries

We built these four product layers in sequence.

| Capability | Built system | Historical record |
|---|---|---|
| Search API | Optimized LLM calls inside a synchronous search endpoint | Under 1s p90 latency and 99.9% contractual uptime SLA |
| Search agent | OpenSearch semantic knowledge graph with classifiers | Evaluated with nDCG, pass@k, and side-by-side comparisons |
| Business analyst | Just-in-time code generation run against warehouse data | Reproducible code and data outputs at under 5s p90 latency, with task accuracy rates unpublished |
| Proactive agent | Always-on monitoring and intelligence agent | Built capability with internal usage metrics unpublished |

At peak across two customer integrations, the product served more than 10 million queries. The original aggregation window, per-capability attribution, and trace logs remain private.

## Separate contracts per layer

Each layer enforced a different system constraint. The synchronous search API operated under a hard one-second deadline. Semantic retrieval had to resolve entities and metric definitions before generating charts or prose. The analyst agent needed deterministic computation and data lineage against warehouse tables. The always-on agent had to weigh compute spend and user interruption before acting.

Linked documentation below reflects Tako's public interfaces, while each note separates confirmed historical work from illustrative design patterns.

## Sources

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search service](tako-search-api.md)
- [Semantic retrieval](tako-search-agent.md)
- [Analysis](tako-business-analyst.md)
- [Proactive agent](tako-proactive-agent.md)
- [Case study](../case-studies/tako.md)
