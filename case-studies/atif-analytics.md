# Measuring human–AI collaboration without publishing conversations

**Context:** independent open source · December 2026

**My role:** project design and engineering across the ATIF toolchain

AI collaboration logs capture the interaction between a person and an agent, but they do not share one schema and may omit actions entirely. I built a local-first analytics pipeline and a reusable visualization layer so that I could study what I work on, how I steer agents, and the sequence of observed work without uploading my conversations.

The [live atlas](https://dramdass.com/labs/chat-analytics/) consumes versioned aggregate snapshots and uses [ATIF Visuals v0.1.9](https://github.com/dramdass/atif-visuals/tree/v0.1.9). The public tools are separately released: [ATIF Analytics v0.4.0](https://github.com/dramdass/atif-analytics/tree/v0.4.0), [ATIF Visuals v0.1.9](https://github.com/dramdass/atif-visuals/tree/v0.1.9), and [ATIF-evals v0.1.12](https://github.com/dramdass/atif-evals/tree/v0.1.12). The historical reproduction instructions below retain their original pins; the public release version is not evidence that the live collector has migrated.

## The unit of measurement

A human intervention is one retained input and its following observed response window. History-only inputs do not prove tool activity. A verification-like invocation is not proof of success. The analytics explicitly represent missing information instead of filling it in.

The Sankey charts count observed combinations of intent, capture coverage, next action and next human move. They never construct fictitious trajectories by joining independent totals. The renderer checks conservation of counts and validates the exact companion snapshot digest. Unknown labels or malformed snapshots fail closed.

## What this can help you decide

- **Where to inspect agent friction:** compare topic or intervention coverage, then review a local sample of the associated sessions. Repeated correction may indicate a weak prompt, tool contract or model, but the chart cannot attribute the cause.
- **Where a verification rule is worth adding:** find recorded implementation windows that appear not to contain a verification-like invocation, inspect the evidence and build a failure-mode check if appropriate. Missing capture must remain separate from an absence of checks.
- **Whether a label taxonomy is useful:** blind-label representative sessions and separately stress-test ambiguous examples. Report abstention, coverage and held-out accuracy before relying on the classifier.

These are review and evaluation decisions; no intervention count alone measures the value of an idea or agent success. [Apply the workflow locally](../engineering/atif-analytics.md#apply-the-tools-to-your-own-work).

## The publication boundary

![ATIF Analytics local-to-public data and authority boundary](../diagrams/atif-analytics.svg)

*Raw conversations stay local. Published aggregate snapshots pass through distinct-session floors, opt-in allowlists, and fail-closed digest checks.* [Diagram spec](../diagrams/specs/atif-analytics.json).

Raw sessions and private labels stay local. Named projects are opt-in and only their authorized aggregate counts are published; small groups and rare paths are suppressed or pooled. The latest published privacy contract requires distinct-session support for each disclosed nonempty project partition, so repeated activity from one long session cannot satisfy the floor. Consumers verify the versioned companion and hide unsupported legacy nested details. Successive publication batches reduce small-change disclosure through repository history, but this is not a formal differential-privacy guarantee. Project association describes observed conversations, not verified work outcomes or causal contribution.

## Verification

On December 25, 2026, the local regression suites passed 40 analytics tests (including two pinned cross-repository contract checks) and 12 visualization tests. The Python-to-JavaScript fixture verifies a complete aggregate pair and rejects a changed privacy marker. The public synthetic fixtures exercise deduplication, missing capture, abstention, incomplete scans, count conservation and malformed aggregate rejection. These tests establish the mechanics, not classifier accuracy on my private corpus.

[Engineering notes and reproduction instructions](../engineering/atif-analytics.md) · [ATIF-evals calibration](atif-evals.md) · [Live atlas](https://dramdass.com/labs/chat-analytics/)
