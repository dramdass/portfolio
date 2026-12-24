# Sub-second real-time natural-language search API

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; search API development and launch

Designed and built a real-time query API around optimized LLM calls, with a customer-edge deadline instead of a generic model benchmark.

**<1 second** — search latency under customer proxy hard-timeout.

## The product constraint

Tako’s upstream customers made real-time natural-language search requests through a proxy that imposed a hard timeout at one second. A slow answer was not merely a poor experience; it could fail the integration. That meant optimizing model-call placement and execution, not only choosing a capable LLM.

## What I built

I built the search endpoint and optimized the LLM calls to return grounded results at sub-second latency. The API was designed for external customer integration and supported natural-language queries over structured data. I later developed richer agentic search on the semantic knowledge graph.

## Outcome

The search API targeted a 99.9% uptime SLA and under-one-second latency. At peak Tako served more than 10 million queries through integrations with two customers (reported by me; measurement period and split not specified here). This is product-level scale, not a claim that a single component served all of it alone.

## Design lessons

Start with the client-visible deadline, budget latency across the full path, and measure at the boundary that the customer experiences. A model with stronger standalone quality is not necessarily useful if it cannot fit the request budget. Optimize the calls and keep relevance, failure behavior and uptime visible.

## Evidence & references

- [Tako product overview](https://github.com/dramdass/portfolio/blob/main/case-studies/tako.md)
- [Semantic knowledge graph](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-agent.md)
