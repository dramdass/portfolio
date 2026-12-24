# Capacity testing a self-hosted coding model — Engineering document

**Context:** Upbound · Modelplane · 2026

**My role:** Principal AI Engineer; serving evaluation and publication

Published October 2026 capacity study of an engineering-team coding-agent pilot; separate workload replay, not live canary.

## System boundary and architecture

Conceptual flow:

1. Captured engineering traces
2. Replay at controlled concurrency
3. Gateway / engine topology
4. Latency, failures, output
5. Compare predeclared pass criteria

## Design choices and trade-offs

- Use session concurrency, not active-user count, as the variable. Coding agents may launch several subagents and long tool-rich calls.
- Record server-side latency and interactivity, errors, refusals and abandonment. Choose a pass/fail line before testing and report configurations that fail it.
- Replay the same workload against alternative configurations; isolate changes where possible. Distinguish an engine's tokens per GPU from usable cost per engineering session.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Existing pilot | GLM-5.3, about ten engineers | ~4,800 requests typical day; ~6,100 peak day in cited study |
| Target | 15 simultaneous sessions | Tested two-node recipes did not clearly reach the goal |
| Promising recipe | Two SGLang replicas / four nodes / 32 GPUs | Met replay targets through 20 concurrent sessions at roughly pilot cost per session-hour |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Preserve timestamps, request structure, concurrency schedule, engine and router versions, GPU allocation and run cost. Compare all configurations using the same traffic mix and pass criteria.
- Track the tail, not only the mean: first-token latency, streaming interactivity, error rate and abandoned work. Record refusal or quality signals separately from transport errors.
- Repeat runs across seeds and time windows; add a live canary with controlled exposure before calling the selected recipe production-ready. Verify output/task quality as well as performance.

## Limitations and failure modes

Single runs per recipe and one traffic mix; only server-side evidence where client traces were unavailable. The result does not establish quality for every task, nor a generalizable capacity limit.

## Next experiment or documentation task

Run repeated replays plus live canaries and quantify utilization, cost per session-hour, cost per accepted task and correctness under contention.

## Evidence and references

- [Published capacity study](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Modelplane](https://modelplane.ai/)
