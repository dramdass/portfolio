# Search agent over a semantic knowledge graph

**Context:** Tako · Jul 2024-Jan 2026 (employment)

**My role:** founding engineer, semantic search and agent development

An entity name may refer to multiple organizations. Sources can define the same metric differently. A semantically similar result may lack the requested observation.

I built Tako's semantic search agent using an OpenSearch-backed knowledge graph plus classifier models. This gave the agent structured relationships and a way to interpret recurring queries instead of relying exclusively on unconstrained LLM knowledge. The product returned structured answers and visualizations backed by data.

We evaluated retrieval and model choices using nDCG, pass@k across multiple attempts, and side-by-side judgments. Those benchmarks informed the selection of Cerebras. The labeled query corpus, cutoffs, and historical scores are not disclosed. Ranking relevance and multi-attempt answer success are different measures.

The public graph interface now provides a useful demonstration of the distinction between resolving nodes and obtaining the data they cover. I don't claim the current graph endpoints or graph statistics are the exact version I built.

## Resolve the objects before ranking the evidence

The agent used the OpenSearch-backed graph to resolve entities, measures and periods. Classifiers interpreted recurring query types. Embedding similarity alone could rank the wrong series above the intended one.

For a question about revenue per employee across two years, check company identity, measure availability, units and periods separately from ranking. Candidate recall, nDCG and grounded-answer checks would isolate these failures. Public graph documentation describes the current interface.

## Architecture

![Semantic search | classification and graph retrieval](../diagrams/tako-search-agent.svg)

*Classifier models and OpenSearch were part of the stack. Exact ranking algorithms and the detailed request path remain undisclosed.* [Diagram spec](../diagrams/specs/tako-search-agent.json).

## Sources

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search API](tako-search-api.md)
- [Engineering notes](../engineering/tako-search-agent.md)
