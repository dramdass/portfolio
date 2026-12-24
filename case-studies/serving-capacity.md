# Capacity testing a self-hosted coding model

**Context:** Upbound · Modelplane · 2026

**My role:** Principal AI Engineer; serving evaluation and publication

From real coding-agent usage to a repeatable serving benchmark and a capacity decision.

**20 sessions** — passed on the four-node replay.

## The problem

An internal coding-agent pilot served GLM-5.3. A second team wanted to join, but count of engineers is a poor predictor of load: agents make concurrent tool calls and subagents can create long bursts. We needed a capacity target instead of a generic tokens-per-second score.

## What I built

We captured representative traffic and replayed it across serving configurations. The study compared latency, interactivity, errors, refusals and abandoned requests, rather than throughput alone. We wrote pass/fail criteria before deciding which change to adopt.

## Result

The pilot served roughly 4,800 requests on an ordinary day and 6,100 on its busiest day. In a separate replay, two SGLang replicas on four nodes (32 GPUs) met the targets through 20 concurrent sessions, at roughly the existing pilot's cost per session-hour. None of the tested two-node configurations clearly met the target of 15 sessions.

## Limits and decision

Those were controlled replays, one run per configuration with one traffic mix, not a live production canary or proof of unlimited capacity. They gave the team a concrete next configuration to test. Cost per session-hour and cost per token answer different questions; both matter when agents make variable-length requests.

## Evidence & references

- [Published capacity study](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Modelplane](https://modelplane.ai/)
