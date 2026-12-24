# Project Champagne: operating our own inference stack

**Context:** Upbound · Project Champagne · Sep 28–Nov 2, 2026 (series publication)

**My role:** Principal AI Engineer; co-owned technical work, authored Parts 3 and 5

Project Champagne was our own customer test: run self-hosted open models through Modelplane for day-to-day engineering, then learn from the parts that failed. The important question was not whether a model could respond, but whether a team could rely on the overall system at a sustainable cost.

My authored parts were the build-security evaluation and the serving-capacity study. The first made correctness inspectable at each local step; the second built a measured capacity decision around traces, concurrency, service targets and economics. They are complementary: swapping a model can alter correctness, but swapping a serving recipe can also break tool use or introduce timeouts without changing the weights.

| Work | What it established |
|---|---|
| [Part 3](build-security-agent.md) | A deterministic eval can separate skill/infra/grader bugs from actual model errors |
| [Part 5](serving-capacity.md) | Two SGLang copies across four nodes passed the twenty-session stress step (32 GPUs total); next decision was canary rollout |

The broader seven-week project was team work. Parts 1, 2 and 6 were Sumbry's; Part 4 was Dalorion Johnson's. All six parts are in [Selected Writing](../Writing.md).

## Architecture and evidence

![Project Champagne | engineering feedback loop](../diagrams/project-champagne.svg)

*The two studies measure different properties of the same serving stack. Passing either one alone is insufficient to qualify a configuration.* [Diagram source](../diagrams/project-champagne.dot).


## Sources and related work

- [Project Champagne Part 3: original evaluation](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Project Champagne Part 5: original experiment](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Complete series](../Writing.md)
- [Engineering deep dive](../engineering/project-champagne.md)
