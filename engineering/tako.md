# Tako: from fast search to proactive AI intelligence — Engineering document

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; search, applied AI, evaluation and product delivery

Tako product progression as a founding engineer, confirmed by Dennis. Product-level figures are reported historical context, not externally audited.

## System boundary and architecture

Conceptual flow:

1. Real-time natural-language API
2. OpenSearch semantic graph search agent
3. JIT warehouse analyst
4. Always-on proactive agent
5. External customer integrations

## Design choices and trade-offs

- Architect the capabilities as a progression rather than starting with a general autonomy claim. First satisfy a hard service contract for immediate customer requests, then add semantic retrieval and reasoning.
- Treat retrieval, structured knowledge, classification and code execution as distinct parts of the system with distinct checks. Preserve evidence across the boundaries so later analysis can be reproduced.
- Grow toward an always-on experience only when the reactive system has trustworthy analysis. A proactive agent must evaluate when to surface an insight as well as correctness of the underlying result.
- Publish product-level scale with scope and measurement caveats. The customer relationships and product outcomes are joint work; do not equate scale or an SLA with a measured availability result.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Search API | Optimized LLM calls; customer proxy hard-timeout | <1 second latency; 99.9% uptime SLA |
| Scale | Two customer integrations | Reported 10M+ peak queries, period not specified |
| Search agent | OpenSearch semantic knowledge graph + classifiers | Relevance measured via nDCG, pass@k and side-by-side comparisons |
| Analyst agent | Code-based JIT analysis using warehouse data | Reproducibility and data lineage |
| Proactive agent | Always-on intelligence | User-confirmed product stage; no agent-specific performance number stated |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Latency and availability: define exact proxy deadline, request-level latency percentiles, error/timeout rates and SLA window. Use customer-visible observations, not internal model timing.
- Search: evaluate query interpretation, entity resolution, ranking relevance and evidence grounding on head/tail and held-out queries.
- Analyst: compare generated computation with reference warehouse results, numeric correctness, lineage and reproducibility; evaluate permission boundaries.
- Proactive: test repeated events, meaningful change, false alerts, notification relevance and cost per usable insight. Document which checks were historically run versus the proposed future evaluation.

## Limitations and failure modes

Dennis reported the scale of 10M+ queries and customer integrations; period/split and permission to publish externally are not established. The search constraint is <1s and SLA 99.9%, not older résumé figures. No proprietary customer data or model internals included.

## Next experiment or documentation task

Deepen each of the four linked engineering documents with approved examples, architecture diagrams, benchmark evidence and precise measurement windows.

## Evidence and references

- [Real-time API](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-api.md)
- [Semantic search agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-agent.md)
- [Business analyst agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-business-analyst.md)
- [Always-on proactive agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-proactive-agent.md)
- [Career overview](/resume/)
