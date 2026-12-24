# Search agent over a semantic knowledge graph

**Context:** Tako · Jul 2024–Jan 2026 (employment; stage dates not specified)

**My role:** Founding engineer; semantic search and agent development

Natural-language search is not only similarity search. A single entity name can refer to different organizations; the metric might be defined differently at different sources; an apparently related result might not contain the requested observation.

I built Tako's semantic search agent using an OpenSearch-backed knowledge graph plus classifier models. This gave the agent structured relationships and a way to interpret recurring queries instead of relying exclusively on unconstrained LLM knowledge. The product returned structured answers and visualizations backed by data.

We evaluated retrieval with ranking metrics such as nDCG, pass@k for multiple attempts, and side-by-side judgments. The 2026 résumé records head-query nDCG above 0.8; the exact cutoff, labeled corpus and comparison conditions are not disclosed. Ranking relevance and multi-attempt answer success are different measures.

The public graph interface now provides a useful demonstration of the distinction between resolving nodes and obtaining the data they cover. I don't claim the current graph endpoints or graph statistics are the exact version I built.

## Architecture and evidence

![Semantic search | classification and graph retrieval](../diagrams/tako-search-agent.svg)

*Classifier models and OpenSearch are confirmed components; exact ranking algorithms and the detailed request path are not disclosed.* [Diagram source](../diagrams/tako-search-agent.dot).


## Sources and related work

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search API](tako-search-api.md)
- [Engineering deep dive](../engineering/tako-search-agent.md)
