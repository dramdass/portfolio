# A business analyst agent that writes code against data — Engineering document

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; business analyst agent development

Historical Tako data analyst agent, as described by Dennis and his résumé: JIT analysis using coding directed at a data warehouse.

## System boundary and architecture

Conceptual flow:

1. Natural-language analytic question
2. Semantic retrieval + warehouse metadata
3. Generate analysis code
4. Sandbox / governed data access
5. Validated calculation and visual output

## Design choices and trade-offs

- Translate the business question into an observable computation. Select relevant dataset, dimensions, time range and units, then use code to transform the data; don't equate text synthesis with analysis.
- Keep the execution environment constrained: only authorized data and permissions, bounded compute, explicit output artifacts, and traceability. This describes design considerations; the exact customer configuration is not disclosed.
- Make the result reproducible. A reviewer should be able to inspect the selected source, algorithm and calculation; flag discrepancies or unavailable data rather than inventing results.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Execution | Code-based just-in-time analysis | No fixed precomputed dashboard required for every question |
| Data | Warehouse-backed inputs / semantic layer | Analysis grounded in actual data with lineage |
| Reproducibility | Historical product description | Source files, code, and reasoning preserved; no additional latency or accuracy claims |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Build a suite of warehouse-grounded analytical questions with known reference queries/results. Check numerical answers, units, filters, time range, join semantics and reproducibility.
- Inspect generated code and source provenance. Test nulls, missing data, duplicate rows, aggregation pitfalls and ambiguous user requests; add cases where a chart looks plausible but is false.
- Test security boundaries and data-scope enforcement without exposing customer datasets. Measure execution time, resource consumption and cost per usable analytical result.

## Limitations and failure modes

Historical internal product, without disclosed warehouse vendor configuration, source code, datasets or independently verified analyst performance. Proposed checks are not claims of the original implementation.

## Next experiment or documentation task

Publish a redacted example with synthetic warehouse data, generated analysis code, reference answer, chart and evaluation outcome.

## Evidence and references

- [Semantic search agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-agent.md)
- [Proactive agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-proactive-agent.md)
- [Tako overview](https://github.com/dramdass/portfolio/blob/main/case-studies/tako.md)
