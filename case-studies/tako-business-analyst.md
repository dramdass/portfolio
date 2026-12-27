# A business analyst agent that writes code against data

**Context:** Tako · Jul 2024–Jan 2026 (employment)

**My role:** Founding engineer, business analyst agent development

A search system can find facts, but it cannot always answer new quantitative questions with already materialized results. A business analyst must combine observations, calculate something novel, and explain the answer.

I built a Tako agent that performed just-in-time analysis by generating and executing code against warehouse data. The project used a semantic data layer and sandboxed execution, with artifacts including sources and the analysis code. The analytic product could return reproducible analytical and visual results.

The conceptual change was from selecting a preexisting result to creating an inspectable computation. For instance, a request to compare growth rates and identify the biggest contributor requires aligning periods, calculating differences, defining aggregation and ranking contributors. The code and data should make those decisions recoverable.

I have not disclosed warehouse credentials, customer datasets, execution policy internals or historical task-success statistics. My earlier résumé reports <5 seconds p90 on the analyst and visualization agent. The complete measurement conditions are not disclosed. Public product documentation describes current structured analytics capabilities, while this write-up covers the historical work.

## Make computation part of the answer

The data layer supplies the meaning of warehouse measures and the agent generates and executes code in a sandbox. A calculation is inspectable as an artifact. It is not a quantity improvised as language. The code may run without producing the right answer if the underlying inputs are incorrectly aligned. For a hypothetical month-over-month comparison, incomplete months, duplicate rows, incompatible currencies and zero baselines all affect the result.

A proposed evaluation would preserve source rows, generated code, computed tables and charts. Grade execution, arithmetic and grounding independently. My historical résumé reports sub-five-second p90 latency for the analyst and visualization agent. Task-success and cost figures are unpublished.

## Architecture

![Analyst agent | just-in-time analysis](../diagrams/tako-business-analyst.svg)

*The confirmed components are a semantic data layer, generated code, warehouse data and sandbox execution. Exact tools and safeguards are not released.* [Diagram spec](../diagrams/specs/tako-business-analyst.json).

## Sources

- [Tako Connect analytics product](https://tako.com/tako-connect/)
- [Current public Tako Agent API](https://developer.tako.com/agent/)
- [Semantic search agent](tako-search-agent.md)
- [Engineering notes](../engineering/tako-business-analyst.md)
