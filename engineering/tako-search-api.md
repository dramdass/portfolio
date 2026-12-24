# Sub-second real-time natural-language search API — Engineering document

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; search API development and launch

Dennis’s confirmed historical search API work. Customer proxy had a hard timeout; 99.9% SLA and under-one-second latency supersede older résumé figures.

## System boundary and architecture

Conceptual flow:

1. Customer query / proxy deadline
2. API: request admission and budget
3. Optimized LLM calls + retrieval
4. Rank/assemble grounded result
5. Response before 1s deadline

## Design choices and trade-offs

- Work backward from the strict customer request deadline. Optimize LLM calls in the path and avoid expensive steps outside the available budget. The public narrative does not invent the exact parallelization, caching or model choices; those details can be supplied from approved code or logs.
- Structure errors and fallback behavior so customers are not left waiting for a response the proxy will discard. Measure the customer-facing outcome, not just engine latency.
- Treat uptime SLA, latency and relevance as joint constraints. A reliably fast invalid answer is not acceptable, and a correct answer after the timeout is operationally unsuccessful.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Latency | Customer proxy hard timeout | <1 second search latency (user-confirmed); clarify exact percentile before publishing percentile |
| Availability | External search API | 99.9% uptime SLA (user-confirmed), not a measured availability figure |
| Scale | Broader Tako product | Reported 10M+ peak queries from two customer integrations; period not specified |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Measure latency at the customer-visible boundary: p50/p90/p95/p99, hard-timeout rate, error codes and completion ratio; record LLM-call counts and time by stage.
- Measure SLA availability using the exact contract definition and window, while tracking upstream dependency and proxy failures separately. Verify the actual observed availability before making that claim.
- Replay representative head and tail queries, concurrency bursts and degraded dependencies. Validate search relevance in the same experiments and log what times out without revealing customer data.

## Limitations and failure modes

User-reported historical numbers, not an independent audit. The 10M+ query total belongs to the broader product; period and split cannot be inferred. No customer-specific architecture, code or logs are disclosed.

## Next experiment or documentation task

Collect a permitted latency trace and sanitized sequence diagram, define the exact measurement window/percentile, and document the most impactful LLM-call optimizations.

## Evidence and references

- [Tako product overview](https://github.com/dramdass/portfolio/blob/main/case-studies/tako.md)
- [Semantic knowledge graph](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-agent.md)
