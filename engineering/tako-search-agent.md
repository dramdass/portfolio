# Search agent over a semantic knowledge graph (engineering notes)

**Context:** Tako · Jul 2024-Jan 2026 (employment)

**My role:** founding engineer, semantic search and agent development

[Case study and diagram](../case-studies/tako-search-agent.md) · [Diagram source](../diagrams/tako-search-agent.dot)

## Retrieval problem

The agent combines a semantic knowledge graph in OpenSearch and classifiers. The graph stores structured knowledge. Classification and an LLM help interpret the question. The exact index schema, model training objectives and ranking features are not disclosed.

Consider "revenue per employee for two software companies last fiscal year." A retrieval system needs correct company identities, a compatible definition of revenue and headcount, fiscal periods and data availability. A similar-looking revenue chart is not a correct answer. Resolve entities and locate coverage before computing derived metrics. This example explains the challenge. It is not a captured production trace.

## What to measure separately

| Stage | Failure mode | Evaluation |
|---|---|---|
| Query interpretation | Same text refers to a different entity or intent | Classification error analysis |
| Candidate generation | The right dataset never enters candidate set | Candidate recall |
| Ranked retrieval | The correct evidence appears too low | NDCG on judged results |
| Agent attempts | One attempt succeeds but another fails | pass@k, paired task comparisons |
| Answer grounding | Wrong quantity, units or provenance | Compare values and source with reference |

At Tako I built search and LLM evaluations using nDCG, pass@k, and side-by-side comparisons. Those benchmarks informed the selection of Cerebras. The labeled query set, cutoffs, and historical scores are not disclosed. Candidate recall and grounding checks above explain how to localize failures, not report historical eval scores.

Current public Data Graph documentation shows how a search query pins resolved IDs. That separates entity resolution from ranked retrieval. It does not establish which feature existed in every earlier release. A public benchmark table needs the labeled query set, cutoffs and baseline versions. That material is not available for this portfolio.

## Sources

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search API](tako-search-api.md)
- [Case study](../case-studies/tako-search-agent.md)
