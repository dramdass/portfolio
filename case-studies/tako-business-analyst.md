# A business analyst agent that writes code against data

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; business analyst agent development

Built a just-in-time analysis agent that used coding and data warehouse access to answer new analytical questions, rather than relying on a fixed set of dashboards.

**JIT analysis** — code-based, warehouse-grounded analysis.

## The problem

Search can retrieve the right facts, but a business question often requires combining data, transforming it and calculating something that was not materialized ahead of time. The user needs a trustworthy analytical result, not just a fluent summary.

## What I built

I developed an analyst agent that did just-in-time analysis using coding directed at a data warehouse. The product supported natural-language questions, model-generated analysis code and visual answers, grounded in real data. The earlier résumé describes a sandboxed coding agent and semantic layer with reproducible analysis, source files, source code and reasoning.

## The engineering challenge

Ensure that an analytical answer is traceable: which data was used, what transformation was applied, what units and date range were selected, and whether the calculation can be reproduced. Keep data access within the intended scope. Distinguish incomplete data from genuine zeroes, and make computation an inspectable artifact.

## What followed

Once the analyst can perform work on demand, the next question is when it should run without prompting. The proactive agent extended the product from reactive search and analysis toward ongoing intelligence.

## Evidence & references

- [Semantic search agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-search-agent.md)
- [Proactive agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-proactive-agent.md)
- [Tako overview](https://github.com/dramdass/portfolio/blob/main/case-studies/tako.md)
