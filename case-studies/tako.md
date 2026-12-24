# Tako: from fast search to proactive AI intelligence

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; search, applied AI, evaluation and product delivery

Built four successive capabilities: a real-time search API, semantic knowledge graph search agent, warehouse-grounded analyst and always-on proactive agent.

**10M+ queries** — reported peak product scale through two customers.

## Why Tako

Tako answered natural-language questions with structured, visual and reproducible information. The external integration required speed and reliability; internally we wanted the system to handle increasing levels of analytical autonomy without losing trust.

## Stage 1: real-time search API

I built the real-time natural-language search API with optimized LLM calls. The customer proxy had a hard timeout, so the design requirement was under one second of search latency and a 99.9% uptime SLA. This drove optimization of the actual customer-facing request path.

## Stage 2: semantic retrieval agent

I then built a search agent with a semantic knowledge graph in OpenSearch and classifier models to interpret and resolve queries, retrieve structured evidence and rank relevant results. The search work was evaluated with relevance and task-success measures, including nDCG and side-by-side comparisons.

## Stage 3: a business analyst that codes

Next came a business analyst agent that performed just-in-time analysis by generating and executing code aimed at a data warehouse, enabling new analyses instead of predefined dashboard views. Reproducibility, data lineage and grounded calculation were core concerns.

## Stage 4: proactive intelligence

The always-on proactive agent extended this from on-demand analysis to an ongoing analytical experience. I see a connection between these capabilities: first meet a strict service-level contract, then add semantic reasoning, tools and analysis, and finally decide when it is useful to act proactively.

## Scale and contribution

At peak, Tako served more than ten million queries through two customer integrations, as reported by me. The aggregation period is not specified, and this figure belongs to the product rather than a single component. I was a founding engineer and helped deliver the search API and the later agents; the broader product and customer outcomes were a team effort.

## Evidence & references

- [Real-time API](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-api.md)
- [Semantic search agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-agent.md)
- [Business analyst agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-business-analyst.md)
- [Always-on proactive agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-proactive-agent.md)
- [Career overview](/resume/)
