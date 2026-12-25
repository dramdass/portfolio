# ATIF Analytics and Visuals (engineering notes)

[Case study](../case-studies/atif-analytics.md) · [Live atlas](https://dramdass.com/chat-analytics/)

## Data and authority boundaries

```mermaid
flowchart TB
  L["Local harness logs"] --> E["ATIF-evals adapters"]
  A["ATIF records"] --> C["Local analytics"]
  E --> C
  C --> R["Private review windows"]
  R --> V["Blind calibration"]
  V --> C
  C --> P["Closed labels, counts, suppression and publication allowlist"]
  P --> S["Paired public aggregate snapshots"]
  S --> D["ATIF Visuals: schema, digest, totals"]
  D --> H["Static host / public atlas"]
```

| Boundary | Mechanism | Failure behavior |
|---|---|---|
| Source capture | Deduplicate indexed sessions; full transcripts take precedence over history. | Incomplete records explicitly retain their capture type; excluded records do not become observations. |
| Labeling | Fixed taxonomy, rule/embedding cues, optional residual adjudicator with permuted choices. | Abstain when evidence is insufficient or choices disagree; blind human review evaluates coverage and accuracy separately. |
| Flow | Count complete observed windows; record exclusive action, next move and captured trajectory. | No inferred joins; privacy pooling preserves overall mass. |
| Named projects | Explicit opt-in ID allowlist, at least five distinct retained sessions, rare-bin suppression and batched changes. | Unmatched and ambiguous explicit references abstain; incomplete refreshes retain prior published snapshot. |
| Consumer | Strict snapshot schema, count conservation, semantic/flow/project digest matching. | Invalid data displays an unavailable state; the digest checks integrity, not authorship. |

The public snapshots contain counts, dates and fixed class labels, not source text, tool arguments, session IDs or workspace paths. The local collector and renderer are independently reusable. No raw trajectory is required to render the public charts.

## Reproduce on synthetic data

Use the pinned release tags. No user history, API credentials or external model calls are required for these regression suites.

```sh
git clone --branch v0.3.1 https://github.com/dramdass/atif-analytics
cd atif-analytics
python -m unittest discover -s tests -v
cd ..
git clone --branch v0.1.2 https://github.com/dramdass/atif-visuals
cd atif-visuals
npm test
npm run demo
```

On December 25, 2026 the analytics suite ran with the ATIF-evals virtual environment and the visuals Node test runner: 32 and 12 tests passed respectively. Independent accuracy estimates require new human labels, grouped by session, not agreement with the existing rules or a favorable-looking chart.

- [Analytics release and semantic/privacy contract](https://github.com/dramdass/atif-analytics/tree/v0.3.1)
- [Visuals release and rendering API](https://github.com/dramdass/atif-visuals/tree/v0.1.2)
- [ATIF-evals release](https://github.com/dramdass/atif-evals/tree/v0.1.3)
