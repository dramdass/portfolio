# A business analyst agent that writes code against data

**Context:** Tako · Jul 2024–Jan 2026 (employment; stage dates not specified)

**My role:** Founding engineer; business analyst agent development

A search system can find facts, but it cannot always answer new quantitative questions with already materialized results. A business analyst must combine observations, calculate something novel, and explain the answer.

I built a Tako agent that performed just-in-time analysis by generating and executing code against warehouse data. The project used a semantic data layer and sandboxed execution, with artifacts including sources and the analysis code. The analytic product could return reproducible analytical and visual results.

The conceptual change was from selecting a preexisting result to creating an inspectable computation. For instance, a request to compare growth rates and identify the biggest contributor requires aligning periods, calculating differences, defining aggregation and ranking contributors. The code and data should make those decisions recoverable.

I have not disclosed warehouse credentials, customer datasets, execution policy internals or historical task-success statistics. My earlier résumé reports <5 seconds p90 on the analyst and visualization agent; the complete measurement conditions are not disclosed. Public product documentation describes current structured analytics capabilities, while this write-up covers the historical work.

## Make computation part of the answer

The data layer supplies the meaning of warehouse measures and the agent generates and executes code in a sandbox. A calculation is inspectable as an artifact; it is not a quantity improvised as language. The code may run without producing the right answer if the underlying inputs are incorrectly aligned. For a hypothetical month-over-month comparison, incomplete months, duplicate rows, incompatible currencies and zero baselines all affect the result.

A useful test would preserve the source rows, code, computed table and chart so execution, arithmetic and grounding can be checked independently. This is illustrative methodology. The historical résumé reports below five seconds p90 for the analyst/visualization agent, not accuracy, cost, or exact warehouse and sandbox implementation. It also establishes JIT code analysis with reproducible artifacts. No private execution trace or vendor-specific implementation is asserted.

## Architecture and evidence

![Analyst agent | just-in-time analysis](../diagrams/tako-business-analyst.svg)

*The confirmed components are a semantic data layer, generated code, warehouse data and sandbox execution. Exact tools and safeguards are not released.* [Diagram source](../diagrams/tako-business-analyst.dot).


## Sources and related work

- [Tako Connect analytics product](https://tako.com/tako-connect/)
- [Current public Tako Agent API](https://developer.tako.com/agent/)
- [Semantic search agent](tako-search-agent.md)
- [Engineering deep dive](../engineering/tako-business-analyst.md)
