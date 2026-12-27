# Self-hosted inference: operating our own serving stack

**Context:** Upbound · Self-hosted inference · Sep 28–Nov 2, 2026 (series publication)

**My role:** Principal AI Engineer, co-owned technical work, authored Parts 3 and 5

We ran self-hosted open models through Modelplane for our own engineering work to test reliability and cost.

I authored the build-security evaluation and the serving-capacity study. The first tests whether an agent makes a correct repair. The second measures how many engineers a serving configuration can support within service targets.

| Work | What it established |
|---|---|
| [Part 3](build-security-agent.md) | A deterministic eval can separate skill/infra/grader bugs from actual model errors |
| [Part 5](serving-capacity.md) | Two SGLang copies across four nodes passed the twenty-session stress step (32 GPUs total); next decision was canary rollout |

The broader seven-week project was team work. Parts 1, 2 and 6 were Sumbry's; Part 4 was Dalorion Johnson's. All six parts are in [Selected Writing](../Writing.md).

## Three independent failure boundaries

An invalid repair can return HTTP 200. A connection can fail before a correct model produces artifacts. A defective grader can accept an invalid repair. Part 3 isolates these failures with fixed fixtures, real skills, state checks and mutated outputs. Part 5 measures latency, interactivity and errors at increasing session counts.

Modelplane made changes of serving recipe possible without changing the external client contract. That did not make engine, retry, gateway or parser behavior irrelevant. These change what a client observes and whether the benchmark actually ran. We needed both correctness and capacity tests, run against the intended topology.

The studies qualified a candidate serving recipe for a canary. See the linked cases for the experimental results.

## Architecture

![Self-hosted inference | engineering feedback loop](../diagrams/self-hosted-inference.svg)

*The two studies measure different properties of the same serving stack. Passing either one alone is insufficient to qualify a configuration.* [Diagram spec](../diagrams/specs/self-hosted-inference.json).

## Sources

- [Original build-security agent evaluation](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Original serving-capacity experiment](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Complete series](../Writing.md)
- [Engineering notes](../engineering/self-hosted-inference.md)

[Recorded AI collaboration evidence](https://dramdass.com/labs/chat-analytics/#project-self-hosted-inference) (aggregate associations, not individual private traces or proof of outcomes).
