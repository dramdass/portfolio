# ATIF Analytics and Visuals (engineering notes)

[Case study](../case-studies/atif-analytics.md) · [Live atlas](https://dramdass.com/labs/chat-analytics/)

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
| Named projects | Explicit opt-in ID allowlist, at least five distinct retained sessions per disclosed nonempty partition, rare-bin suppression and batched changes. | Unmatched and ambiguous explicit references abstain; incomplete refreshes retain prior published snapshot. |
| Consumer | Strict snapshot schema, count conservation, semantic/flow/project digest matching. | Invalid data displays an unavailable state; legacy v1 nested project details are withheld. The digest checks integrity, not authorship. |

The public snapshots contain counts, dates and fixed class labels, not source text, tool arguments, session IDs or workspace paths. The local collector and renderer are independently reusable. No raw trajectory is required to render the public charts.

## Apply the tools to your own work

1. Establish a set of local sources you have permission to process. Start without publication, using the [example configuration](https://github.com/dramdass/atif-analytics/blob/v0.4.0/examples/config.example.json). A direct ATIF directory needs no additional dependency; named harness adapters use ATIF-evals v0.1.12.
2. Review capture coverage and topic or intervention counts. Ask a concrete question: for example, do captured implementation windows contain verification-like tool activity? Where should you sample sessions to inspect failures?
3. Generate a private, session-grouped review bundle with a representative cohort and a separate diagnostic cohort. Label blind, then inspect test-split coverage and accuracy. If the taxonomy or checks change, use independent labels for a new estimate.
4. Publish nothing by default. If releasing a public chart, review the complete aggregate and use only permitted named-project IDs. A consumer validates the semantic, flow and projects-v2 digest pairing before showing nested counts.

The following is the documented command sequence. Clone the respective
release repositories first and keep the config and review corpus outside Git.
The refresh and review commands run from the analytics checkout; the two
classify commands run from the [ATIF-evals checkout](https://github.com/dramdass/atif-evals/tree/v0.1.12).

```sh
# From the analytics checkout; uses an existing local config.
uv run --no-project --isolated --python 3.12 --with 'atif-evals @ git+https://github.com/dramdass/atif-evals@v0.1.12' \
  python -m atif_analytics refresh --config ~/.config/atif-analytics/config.json
python -m atif_analytics review-bundle --config ~/.config/atif-analytics/config.json \
  --out ~/.local/state/atif-analytics/topic-review --representative 40 --diagnostic 20
# From the evals checkout.
uv run atif-evals classify-review ~/.local/state/atif-analytics/topic-review
uv run atif-evals classify-score ~/.local/state/atif-analytics/topic-review --split test
```

The review bundle contains excerpts for human labeling; never publish it.
These commands were read from the released documentation, not executed on
private conversations for the portfolio.

## Reproduce on synthetic data

Use the pinned release tags. No user history, API credentials or external model calls are required for these regression suites.

```sh
git clone --branch v0.4.0 https://github.com/dramdass/atif-analytics
cd atif-analytics
python -m unittest discover -s tests -v
cd ..
git clone --branch v0.1.9 https://github.com/dramdass/atif-visuals
cd atif-visuals
npm test
npm run demo
```

For the cross-repository tests, use the pinned ATIF-evals environment and set `ATIF_VISUALS_JS` to the path of the released Visuals JavaScript file on a PATH containing Node. On December 25, 2026, the v0.3.2 analytics suite (40 tests) and the v0.1.3 Visuals runner (12 tests) passed with no skips; subsequent releases (`v0.4.0`, `v0.1.9`, and `atif-evals v0.1.12`) extend the same contract. The source tests use synthetic data only. The two cross-repository tests check normalized human boundaries and aggregate digest/policy validation, including a deliberately invalid privacy policy marker. Independent accuracy estimates require new human labels, grouped by session, not agreement with the existing rules or a favorable-looking chart.

- [Analytics release and semantic/privacy contract](https://github.com/dramdass/atif-analytics/tree/v0.4.0)
- [Visuals release and rendering API](https://github.com/dramdass/atif-visuals/tree/v0.1.9)
- [ATIF-evals release](https://github.com/dramdass/atif-evals/tree/v0.1.12)
