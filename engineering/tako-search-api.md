# Sub-second real-time natural-language search API (engineering notes)

**Context:** Tako · Jul 2024–Jan 2026 (employment)

**My role:** Founding engineer, search API development and launch

[Case study and diagram](../case-studies/tako-search-api.md) · [Diagram source](../diagrams/tako-search-api.dot)

## Hard deadline and response contract

The service was a real-time natural-language search endpoint with optimized LLM requests. The hard external deadline was one second. The uptime SLA was 99.9%. The product-level query count is described in [Tako overview](tako.md).

A request-path budget is constrained as follows (a design equation, not measured stage timings):

```
client/proxy overhead + API work + critical-path LLM time
+ structured-data lookup + serialization + network return < 1 second
```

It follows that inference latency alone is an inadequate performance measure. The customer-visible outcome is whether there is a usable response before the cutoff. If an LLM call takes nearly the entire available time, improving its token generation speed might not address queueing, round trips, retrieval or the proxy.

## Response example (illustrative)

A question such as "compare inflation in Canada and the US over the last five years" requires the matching entities, metric, time range, aligned observations and provenance. Returning fabricated figures is not recovery from timeout. The current public Search API documents data result cards and the underlying downloadable content. It provides an example of the product category, not confirmation of historical endpoint schemas.

## What the public record can support

The historical résumé records <1s p90 search latency and the customer proxy deadline, with a 99.9% uptime SLA. The model, call graph, cache hit rates, stage timings and uptime accounting window are unpublished.

## Sources

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Product and structured data contract](https://tako.com/search/)
- [Product scale](tako.md)
- [Case study](../case-studies/tako-search-api.md)
