# Real-time natural-language search API

Tako · Jul 2024 to Jan 2026 · Founding engineer, search API development and launch

[Case study](../case-studies/tako-search-api.md) · [Diagram spec](../diagrams/specs/tako-search-api.json)

![Real-time search request path under a hard deadline](../diagrams/tako-search-api.svg)

## Hard deadline and response contract

The synchronous natural-language search endpoint optimized LLM calls to meet a hard one-second customer proxy cutoff under a 99.9% contractual uptime SLA. Product-level query volume appears in the [Tako overview](tako.md).

The request budget had to fit every synchronous step inside that single-second ceiling (conceptual budget, without internal stage timings):

```text
client/proxy overhead + API work + critical-path LLM time
+ structured-data lookup + serialization + network return < 1 second
```

Raw model latency alone misses the operational metric. Users only saw whether a usable response cleared the proxy before cutoff. If an LLM call consumes nearly the whole budget, faster token streaming leaves queueing, round trips, retrieval, and proxy overhead untouched.

## Grounded response shape

Take an illustrative query like comparing inflation in Canada and the US over five years. A valid response binds the right entities and metric definition across an aligned time range with verifiable observations and provenance. Returning guessed numbers cannot substitute for handling a timeout cleanly. Tako's public Search API documents structured result cards and downloadable backing data, illustrating the product category while historical internal schemas remain private.

## Scope of the public record

My résumé documents under 1s p90 latency, the one-second customer proxy cutoff, and the 99.9% uptime SLA. Model selection details, call graphs, cache hit rates, stage timings, and uptime accounting windows remain unpublished.

## Sources

- [Public Tako Search API](https://docs.tako.com/api-reference/search-v3)
- [Product and structured data contract](https://tako.com/search/)
- [Product scale](tako.md)
- [Case study](../case-studies/tako-search-api.md)
