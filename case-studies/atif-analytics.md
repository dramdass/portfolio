# Measuring human–AI collaboration without publishing conversations

**Context:** independent open source · December 2026

**My role:** project design and engineering across the ATIF toolchain

AI collaboration logs capture the interaction between a person and an agent, but they do not share one schema and may omit actions entirely. I built a local-first analytics pipeline and a reusable visualization layer so that I could study what I work on, how I steer agents, and the sequence of observed work without uploading my conversations.

The [live atlas](https://dramdass.com/chat-analytics/) is an instance of two separately released projects: [ATIF Analytics v0.3.1](https://github.com/dramdass/atif-analytics/tree/v0.3.1) and [ATIF Visuals v0.1.2](https://github.com/dramdass/atif-visuals/tree/v0.1.2). Harness normalization and blind review share [ATIF-evals v0.1.3](https://github.com/dramdass/atif-evals/tree/v0.1.3).

## The unit of measurement

A human intervention is one retained input and its following observed response window. History-only inputs do not prove tool activity. A verification-like invocation is not proof of success. The analytics explicitly represent missing information instead of filling it in.

The Sankey charts count observed combinations of intent, capture coverage, next action and next human move. They never construct fictitious trajectories by joining independent totals. The renderer checks conservation of counts and validates the exact companion snapshot digest. Unknown labels or malformed snapshots fail closed.

## The publication boundary

Raw sessions and private labels stay local. Named projects are opt-in and only their authorized aggregate counts are published; small groups and rare paths are suppressed or pooled. Successive publication batches avoid exposing small changes through repository history, but this is not a formal differential-privacy guarantee. Project association describes observed conversations, not verified work outcomes or causal contribution.

## Verification

On December 25, 2026, the local regression suites passed 32 analytics and 12 visualization tests. The public synthetic fixtures exercise deduplication, missing capture, abstention, incomplete scans, count conservation and malformed aggregate rejection. These tests establish the mechanics, not classifier accuracy on my private corpus.

[Engineering notes and reproduction instructions](../engineering/atif-analytics.md) · [ATIF-evals calibration](atif-evals.md) · [Live atlas](https://dramdass.com/chat-analytics/)
