# Tako: real-time search and data agents

**Context:** Tako · Jul 2024–Jan 2026

**My role:** Founding engineer, search, applied AI, evaluation and product delivery

At Tako I built four successive systems for searching and analyzing structured data.

1. **[Search API](tako-search-api.md):** optimize the LLM request path so a real-time integration met a sub-second p90 latency target, with a 99.9% uptime SLA. A customer's proxy deadline made the latency budget non-negotiable.
2. **[Semantic search agent](tako-search-agent.md):** use a semantic knowledge graph in OpenSearch and classifier models to translate ambiguous questions into retrieval and ranking over structured evidence.
3. **[Business analyst agent](tako-business-analyst.md):** generate and run code against warehouse data for analysis that did not already exist as a card or dashboard.
4. **[Always-on proactive agent](tako-proactive-agent.md):** extend analytical capability from on-demand questions to ongoing work.

At peak the Tako product served 10M+ queries through two customer integrations. The figure is product-wide, not the throughput of one agent. The measurement interval is not specified.

## Different stages, different product contracts

The API had to answer before the customer proxy timed out. Semantic retrieval required correct entity and metric resolution. Warehouse analysis required correct execution. The final agent also had to decide when to run.

These were successive systems. The search latency and uptime SLA apply to the API; the query count is product-wide. I have not published proprietary traces or exact stage dates.

## Architecture

![Tako | four successive product capabilities](../diagrams/tako.svg)

*Product evolution; customer identities and internal wiring omitted.* [Diagram spec](../diagrams/specs/tako.json).

## Sources

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search service](tako-search-api.md)
- [Semantic retrieval](tako-search-agent.md)
- [Analysis](tako-business-analyst.md)
- [Proactive agent](tako-proactive-agent.md)
- [Engineering notes](../engineering/tako.md)
