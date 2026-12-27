# Semantic search agent over a knowledge graph

Tako · Jul 2024 to Jan 2026 · Founding engineer, semantic search and agent development

[Case study](../case-studies/tako-search-agent.md) · [Diagram spec](../diagrams/specs/tako-search-agent.json)

![Semantic search classification and graph retrieval](../diagrams/tako-search-agent.svg)

## Retrieval problem

The agent paired an OpenSearch semantic knowledge graph with classifiers and LLM query interpretation. OpenSearch stored structured knowledge while classifiers and models mapped natural language onto candidate records. Index schemas, training objectives, and ranking features remain proprietary.

As an illustrative example, consider asking for revenue per employee across two software companies in the last fiscal year. Answering accurately requires resolving company identities and aligning revenue and headcount definitions across matching fiscal periods, then verifying coverage before computing ratios. Returning a visually plausible revenue chart fails the user's question.

## Separating evaluation by stage

| Stage | Failure mode | Metric or check |
|---|---|---|
| Query interpretation | Ambiguous text maps to the wrong entity or intent | Classification error analysis |
| Candidate generation | Relevant dataset never enters the candidate pool | Candidate recall |
| Ranked retrieval | Correct evidence ranks too low | nDCG on judged results |
| Agent attempts | Behavior varies across repeated runs | pass@k and paired task comparisons |
| Answer grounding | Wrong quantity, unit, or provenance | Value and source match against reference |

At Tako, I built search and LLM evaluation suites using nDCG, pass@k, and side-by-side comparisons, which informed adopting Cerebras for serving. The labeled query sets, cutoffs, and historical score tables remain proprietary. The breakdown above outlines how to localize failures across retrieval and generation stages.

Tako's public Data Graph documentation shows queries pinning resolved IDs, separating entity resolution from ranked retrieval. That public documentation reflects the current product interface while earlier internal versions and benchmark datasets stay unpublished.

## Sources

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Public Tako Data Graph documentation](https://docs.tako.com/documentation/integrating-tako/data-graph/overview)
- [Search API](tako-search-api.md)
- [Case study](../case-studies/tako-search-agent.md)
