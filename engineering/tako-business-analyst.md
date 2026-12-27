# Business analyst agent with warehouse code execution

Tako · Jul 2024 to Jan 2026 · Founding engineer, business analyst agent

[Case study](../case-studies/tako-business-analyst.md) · [Diagram spec](../diagrams/specs/tako-business-analyst.json)

![Analyst agent just-in-time computation against warehouse data](../diagrams/tako-business-analyst.svg)

## Data-to-result boundary

The analyst agent paired warehouse data and a semantic data layer with sandboxed code execution. Instead of asking an LLM to synthesize derived statistics in prose, the agent generated executable analysis code against source tables and returned both computed results and reproducible artifacts.

The diagram captures those functional boundaries while omitting proprietary deployment and sandboxing internals.

## Analytical failure modes

Take an illustrative question asking for month-over-month revenue growth by region with comparable periods and change drivers. A sound computation pulls aligned region and month rows while dropping incomplete trailing periods. It aggregates revenue in one currency while guarding zero baselines, then emits both the data table and chart. Duplicate joins or partial months produce deterministic errors regardless of how clean the prose looks.

My résumé records just-in-time code-based analysis, reproducible outputs, and under 5s p90 latency for the analyst and visualization agent. Evaluating this class of agent requires saving source rows, generated code, execution output, and reference answers together. Internal workload mixes and historical task-success rates remain unpublished.

## Sources

- [Tako Connect analytics product](https://tako.com/tako-connect/)
- [Public Tako Agent API](https://developer.tako.com/agent/)
- [Semantic search agent](tako-search-agent.md)
- [Case study](../case-studies/tako-business-analyst.md)
