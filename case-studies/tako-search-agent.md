# Search agent over a semantic knowledge graph

**Context:** Tako · Jul 2024–Jan 2026 (employment; stage dates not specified)

**My role:** Founding engineer; semantic search and agent development

Natural-language search is not only similarity search. A single entity name can refer to different organizations; the metric might be defined differently at different sources; an apparently related result might not contain the requested observation.

I built Tako's semantic search agent using an OpenSearch-backed knowledge graph plus classifier models. This gave the agent structured relationships and a way to interpret recurring queries instead of relying exclusively on unconstrained LLM knowledge. The product returned structured answers and visualizations backed by data.

We evaluated retrieval with ranking metrics such as nDCG, pass@k for multiple attempts, and side-by-side judgments. The 2026 résumé records head-query nDCG above 0.8; the exact cutoff, labeled corpus and comparison conditions are not disclosed. Ranking relevance and multi-attempt answer success are different measures.

The public graph interface now provides a useful demonstration of the distinction between resolving nodes and obtaining the data they cover. I don't claim the current graph endpoints or graph statistics are the exact version I built.

## Resolve the objects before ranking the evidence

Embedding similarity by itself may place a chart that looks related above the correct data series. A semantic search agent has to resolve questions about organizations, periods, measures and quantities; the OpenSearch-backed graph supplies structured relationships, while classifier models help interpret recurring query types. A system that returns a nearby metric without identifying the correct entity can be fast and fluent but wrong.

Consider a hypothetical question about revenue per employee in two fiscal years: matching the company and locating both measures is separate from ranking relevant observations and checking units and periods. Candidate recall, ranking metrics and final answer grounding would catch different failure modes. This example motivates the architecture, not a captured historical trace. I worked with nDCG, pass@k and side-by-side tests; my historical head-query nDCG exceeded 0.8 but the judged corpus and cutoff are not public. The current product's graph ID interface helps explain the contract without claiming a particular historical schema.

## Architecture and evidence

![Semantic search | classification and graph retrieval](../diagrams/tako-search-agent.svg)

*Classifier models and OpenSearch are confirmed components; exact ranking algorithms and the detailed request path are not disclosed.* [Diagram source](../diagrams/tako-search-agent.dot).


## Sources and related work

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search API](tako-search-api.md)
- [Engineering deep dive](../engineering/tako-search-agent.md)
