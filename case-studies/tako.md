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

## Different stages, different product contracts

A partner can integrate a search result only if it arrives before the partner's proxy deadline. The semantic search agent needs correct entity and metric resolution before its result can be grounded. The warehouse-backed analyst needs correct execution, not just plausible generated prose. An always-on proactive agent must also decide when to investigate or interrupt, without waiting for a new prompt.

I built these capabilities in succession, not as a single end-to-end pipeline that every request traverses. Shared product expertise included evaluating search quality, model choices and user-facing latency. The contractual uptime SLA, API p90 latency and peak query count should be reported at their actual boundaries, not attributed to the later agents. The linked systems explain the separate technical constraints; exact stage dates and proprietary implementation traces are not published.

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
