# ATIF Analytics and Visuals

Independent open source · December 2026 · Author and maintainer

[Case study](../case-studies/atif-analytics.md) · [Diagram spec](../diagrams/specs/atif-analytics.json) · [Live atlas](https://dramdass.com/labs/chat-analytics/)

## Data and authority boundaries

![ATIF Analytics local-to-public data and authority boundary](../diagrams/atif-analytics.svg)

| Boundary | Mechanism | Failure behavior |
|---|---|---|
| Source capture | Deduplicate indexed sessions with full transcripts superseding history-only records | Incomplete records keep their capture type and excluded records drop before observation |
| Labeling | Fixed taxonomy, rule and embedding cues, plus an optional residual adjudicator with permuted choices | Abstain on thin evidence or permuted disagreement. Blind human review separates coverage from accuracy |
| Flow | Count complete observed windows with exclusive action, next move, and capture coverage | Never synthesize transitions across independent marginals. Privacy pooling conserves total count mass |
| Named projects | Opt-in ID allowlist, at least five distinct retained sessions per disclosed nonempty partition, rare-bin suppression, and batched updates | Unmatched or ambiguous project references abstain. Incomplete refreshes keep the previous published snapshot |
| Consumer | Strict snapshot schema, count conservation, and matching semantic, flow, and project digests | Invalid payloads show an unavailable state and suppress legacy v1 nested project details. Digests check snapshot integrity and do not prove authorship |

Published snapshots contain only aggregate counts, dates, and closed class labels. Raw source text, tool arguments, session IDs, and workspace paths remain on the local machine. Both the local collector and the static renderer work independently, so rendering charts never requires access to raw trajectories.

## Apply the tools to your own work

1. Choose local log sources you have permission to scan and start in local-only mode with the [example configuration](https://github.com/dramdass/atif-analytics/blob/v0.4.0/examples/config.example.json). Direct ATIF directories run standalone, while named harness adapters use ATIF-evals v0.1.12.
2. Inspect capture coverage alongside topic and intervention counts to pick concrete questions, such as where coding windows lack verification-like tool calls or which sessions merit manual review.
3. Export a private session-grouped review bundle with separate representative and diagnostic cohorts. Label blind and check test-split coverage and accuracy, gathering fresh labels whenever the taxonomy changes.
4. Keep publication off by default. Before publishing a static chart, inspect the complete aggregate payload and restrict named projects to an explicit allowlist. Consumers check semantic, flow, and `projects-v2` digest parity before revealing nested counts.

Clone the pinned release repositories and keep both the config and review corpus outside Git. Run `refresh` and `review-bundle` from the analytics checkout and both `classify-*` commands from the [ATIF-evals checkout](https://github.com/dramdass/atif-evals/tree/v0.1.12):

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

The review bundle holds raw conversation excerpts for local human labeling, so never publish it. These commands come from the released CLI documentation and did not run against private conversations for this portfolio.

## Reproduce on synthetic data

Both test suites run locally on synthetic fixtures with zero user history, API credentials, or model calls:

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

To run the cross-repository contract tests, activate the pinned ATIF-evals environment and point `ATIF_VISUALS_JS` at the released Visuals JavaScript file with Node on `PATH`. On December 25, 2026, the v0.3.2 analytics suite (40 tests) and the v0.1.3 Visuals suite (12 tests) passed with zero skips, and later releases (`v0.4.0`, `v0.1.9`, and `atif-evals v0.1.12`) extend that same contract. Cross-repository checks verify normalized human boundaries and aggregate digest validation, including rejecting an altered privacy policy marker. Real-corpus accuracy still requires fresh session-grouped human labels.

## Sources

- [Analytics release and semantic/privacy contract](https://github.com/dramdass/atif-analytics/tree/v0.4.0)
- [Visuals release and rendering API](https://github.com/dramdass/atif-visuals/tree/v0.1.9)
- [ATIF-evals release](https://github.com/dramdass/atif-evals/tree/v0.1.12)
- [Case study](../case-studies/atif-analytics.md)
