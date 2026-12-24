# Sub-second real-time natural-language search API — Engineering document

**Context:** Tako · Jul 2024–Jan 2026 (employment; stage dates not specified)

**My role:** Founding engineer; search API development and launch

## Architecture diagram

![Real-time search | request path under a hard deadline](../diagrams/tako-search-api.svg)

*The direction represents a simplified logical path, not verified internal call order. Sub-second p90 and the uptime SLA are separate historical metrics.* [Diagram source](../diagrams/tako-search-api.dot).

## Hard deadline and response contract

The service was a real-time natural-language search endpoint with optimized LLM requests. The hard external deadline was one second; the uptime SLA was 99.9%. The product-level query count is described in [Tako overview](tako.md).

A request-path budget is constrained as follows (a design equation, not measured stage timings):

```
client/proxy overhead + API work + critical-path LLM time
+ structured-data lookup + serialization + network return < 1 second
```

It follows that inference latency alone is an inadequate performance measure. The customer-visible outcome is whether there is a usable response before the cutoff. If an LLM call takes nearly the entire available time, improving its token generation speed might not address queueing, round trips, retrieval or the proxy.

## Response example (illustrative)

A question such as "compare inflation in Canada and the US over the last five years" requires the matching entities, metric, time range, aligned observations and provenance. Returning fabricated figures is not recovery from timeout. The current public Search API documents data result cards and the underlying downloadable content; it provides an example of the product category, not confirmation of historical endpoint schemas.

## What the public record can support

The historical résumé records search latency below one second at p90, with the customer-visible proxy constraint, with the stated uptime SLA. The exact historical model, call graph, cache hit rates, stage-level timings, full percentile distribution and uptime accounting window are not included in the available historical evidence. I would use a real sanitized trace to show which call optimization moved the critical path, rather than claim a particular caching/parallelization technique without it.

## Sources and related work

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Product and structured data contract](https://tako.com/search/)
- [Product scale](tako.md)
- [Case study](../case-studies/tako-search-api.md)
