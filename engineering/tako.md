# Tako: from fast search to proactive AI intelligence — Engineering document

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; search, applied AI, evaluation and product delivery

## Four layers, four evaluation boundaries

```mermaid
flowchart LR
  Q[Natural-language query] --> A[Real-time API]
  A --> B[Semantic retrieval agent]
  B --> C[Warehouse-grounded analyst]
  C --> D[Proactive intelligence]
```

This is a product evolution, not a deployment topology. A particular request need not traverse all four systems.

| Capability | Concrete work | Evidence boundary |
|---|---|---|
| Search | Optimized LLM calls in the synchronous API | <1s latency; 99.9% contractual uptime SLA |
| Search agent | OpenSearch semantic knowledge graph + classifiers | nDCG, pass@k and side-by-side evaluation |
| Analysis | Generated code run against warehouse data | Reproducible analysis artifacts, not a reported accuracy rate |
| Proactive | Always-on intelligence | Capability, not a measured agent retention or alert-quality claim |

The product served more than 10 million queries through two integrations during its peak period. It is a historical figure; exact aggregation period and attribution are unspecified.

## Why separate them?

A customer-facing deadline prevents a synchronous path from doing arbitrary long reasoning. Entity/metric ambiguity is a retrieval problem before it is a generation problem. Novel analytical questions need actual computation and data lineage. Proactive agents add a decision about whether to spend computation and interrupt a user. Combining those distinct contracts into one generic LLM benchmark would obscure what each one is for.

Current Tako product documents illustrate the public-facing structured-data and graph interfaces; they are not evidence that a particular version of the current implementation is identical to my historical work. The following linked deep dives identify what I built versus what would need additional cleared artifacts for a more precise historical reconstruction.

## Sources and related work

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search service](tako-search-api.md)
- [Semantic retrieval](tako-search-agent.md)
- [Analysis](tako-business-analyst.md)
- [Proactive agent](tako-proactive-agent.md)
- [Case study](../case-studies/tako.md)
