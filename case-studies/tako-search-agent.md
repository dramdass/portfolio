# Search agent over a semantic knowledge graph

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; semantic search and agent development

Combined an OpenSearch-backed semantic knowledge graph, classifier models, and LLM-powered query understanding to resolve and retrieve the right data.

**0.8+ nDCG** — reported head-query relevance benchmark.

## The problem

Natural-language queries often hide entity ambiguity and retrieval intent. Similar words can refer to different products, companies, metrics, people or time series; a generated answer can be wrong even when its surface text is convincing.

## What I built

I built a search agent around a semantic knowledge graph in OpenSearch, using classifier models alongside LLMs. The graph supported entity and semantic resolution, and the classifiers helped determine how to interpret a query and find the appropriate evidence. The system turned a question into a structured retrieval problem rather than treating text generation as retrieval.

## Evaluation

The search work used metrics including normalized discounted cumulative gain for ranked results, pass@k and side-by-side comparisons. My résumé reports head-query nDCG above 0.8. It is a historical product benchmark; the exact labeled set and measurement definition should be confirmed before external publication.

## Next layer

Retrieval was the foundation for an analytical agent that could reason across data rather than simply returning a search result. The engineering challenge became maintaining lineage and reproducibility while increasing the scope of tasks the system could handle.

## Evidence & references

- [Search API](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-api.md)
- [Business analyst agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-business-analyst.md)
- [Tako overview](https://github.com/dramdass/portfolio/blob/main/case-studies/tako.md)
