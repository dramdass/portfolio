# Search agent over a semantic knowledge graph — Engineering document

**Context:** Tako · Jul 2024–Jan 2026 (employment; stage dates not specified)

**My role:** Founding engineer; semantic search and agent development

## Architecture diagram

![Semantic search | classification and graph retrieval](../diagrams/tako-search-agent.svg)

*Classifier models and OpenSearch are confirmed components; exact ranking algorithms and the detailed request path are not disclosed.* [Diagram source](../diagrams/tako-search-agent.dot).

## Retrieval problem

The agent combines a semantic knowledge graph in OpenSearch and classifiers. The graph is the locus of structured knowledge; classification and an LLM help interpret the question. The exact index schema, model training objectives and ranking features are not disclosed.

For example, consider "revenue per employee for two software companies last fiscal year." A retrieval system needs correct company identities, a compatible definition of revenue and headcount, fiscal periods and data availability. A similar-looking revenue chart is not a correct answer. Resolve entities and locate coverage before computing derived metrics. This example explains the challenge; it is not a captured production trace.

## What to measure separately

| Stage | Failure worth inspecting | Evaluation |
|---|---|---|
| Query interpretation | Same text refers to a different entity or intent | Classification error analysis |
| Candidate generation | The right dataset never enters candidate set | Candidate recall |
| Ranked retrieval | The correct evidence appears too low | NDCG on judged results |
| Agent attempts | One attempt succeeds but another fails | pass@k, paired task comparisons |
| Answer grounding | Wrong quantity, units or provenance | Compare values and source with reference |

At Tako I worked on nDCG, pass@k and side-by-side comparisons. My 2026 résumé reports head-query nDCG >0.8; this is a historical metric with no disclosed cutoff or judged corpus. Candidate recall and grounding checks above explain how to localize failures; they are not additional claimed historical eval scores.

Current public Data Graph documentation shows resolved IDs can be pinned into a search, making the difference between entity resolution and ranked retrieval tangible. It does not establish which feature existed in every earlier release. A public benchmark table needs the labeled query set, cutoffs and baseline versions; that material is not available for this portfolio.

## Sources and related work

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search API](tako-search-api.md)
- [Case study](../case-studies/tako-search-agent.md)
