# Tako: from fast search to proactive AI intelligence

**Context:** Tako · Jul 2024–Jan 2026

**My role:** Founding engineer; search, applied AI, evaluation and product delivery

I joined Tako as a founding engineer and built four successive capabilities around structured data. The central idea was to make intelligence useful to an application, not merely generate plausible prose.

1. **[Search API](tako-search-api.md):** optimize the LLM request path so a real-time integration met a sub-second p90 latency target, with a 99.9% uptime SLA. A customer's proxy deadline made the latency budget non-negotiable.
2. **[Semantic search agent](tako-search-agent.md):** use a semantic knowledge graph in OpenSearch and classifier models to translate ambiguous questions into retrieval and ranking over structured evidence.
3. **[Business analyst agent](tako-business-analyst.md):** generate and run code against warehouse data for analysis that did not already exist as a card or dashboard.
4. **[Always-on proactive agent](tako-proactive-agent.md):** extend analytical capability from on-demand questions to ongoing work.

At peak the Tako product served 10M+ queries through two customer integrations. The figure is product-wide, not the throughput of one agent; the measurement interval is not specified.

The progression matters for consulting and new products: the first system optimizes the critical path, the second manages semantic ambiguity, the third needs trustworthy computation, and the last introduces the additional judgment of *when* to act. Each deserves different evidence and a different model budget.

## Architecture and evidence

![Tako | four successive product capabilities](../diagrams/tako.svg)

*The four stages are a product evolution, not a claim that each replaced or called the previous implementation. Customer identities and internal wiring are omitted.* [Diagram source](../diagrams/tako.dot).


## Sources and related work

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search service](tako-search-api.md)
- [Semantic retrieval](tako-search-agent.md)
- [Analysis](tako-business-analyst.md)
- [Proactive agent](tako-proactive-agent.md)
- [Engineering deep dive](../engineering/tako.md)
