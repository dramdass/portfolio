# Search agent over a semantic knowledge graph — Engineering document

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; semantic search and agent development

Historical semantic search agent, built on OpenSearch knowledge graph and classifier models. The architecture is intentionally high-level; the exact index schema and private models are not disclosed.

## System boundary and architecture

Conceptual flow:

1. Natural-language query
2. Intent / entity classifiers + LLM
3. Semantic graph in OpenSearch
4. Candidate retrieval and ranking
5. Grounded result or clarify

## Design choices and trade-offs

- Separate entity grounding, query classification, candidate generation and ranking rather than expecting a generation model to invent relevant data. A knowledge graph supplies relationships and constraints the agent can retrieve.
- Use classifier models for recurrent decisions and LLMs for complex intent/interpretation; evaluate the combination against simpler retrieval and LLM-only baselines.
- Make entity ambiguity and unavailable data visible rather than silently selecting an unrelated entity. Preserve identifiers and evidence across retrieval and answer construction.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Data organization | Semantic knowledge graph in OpenSearch | Structured entity/semantic retrieval |
| Query understanding | Classifier models + LLMs | Agent determines query meaning and uses graph evidence |
| Relevance | Historical head-query benchmark | 0.8+ nDCG from résumé; exact set/definition needs confirmation |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Create labeled head/tail query sets for intent, entity disambiguation and relevance. Measure classifier precision/recall, entity accuracy, recall@k and nDCG for ranked candidates.
- Ablate the graph, classifiers and LLM components under fixed task data. Inspect failure cases involving similar entities, aliases, time ranges and unsupported metrics.
- Measure latency and customer deadline success along with relevance. Verify data freshness and traceability, and keep enterprise permissions attached to retrieved records.

## Limitations and failure modes

No proprietary graph schema, classifier weights, training data or exact evaluation set disclosed. Résumé figures are historical product context; confirm before external use.

## Next experiment or documentation task

Create a sanitized query-to-graph-to-result walkthrough and publish an ablation plan or approved benchmark table.

## Evidence and references

- [Search API](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-api.md)
- [Business analyst agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-business-analyst.md)
- [Tako overview](https://github.com/dramdass/portfolio/blob/main/case-studies/tako.md)
