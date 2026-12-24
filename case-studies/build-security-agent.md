# When the eval is wrong: a build-security agent

**Context:** Upbound · Project Champagne Part 3 · Oct 12, 2026 (publication)

**My role:** Principal AI Engineer; authored evaluation and findings

**The decision:** can a self-hosted open model safely replace the hosted model in a Go dependency remediation agent?

A scanner report supplies an objectively checkable situation. One agent proposed a dependency bump from 0.46 to 0.54, even though the report required 0.56. A believable plan could therefore pass a format check and produce a PR without fixing the vulnerability.

I built and authored an evaluation using Inspect and deterministic checks over the artifacts produced by the agent's local skills. It exposed three separate classes of errors: models selecting wrong versions; the surrounding harness or inference path interrupting otherwise valid work; and validators that accepted invalid results. Fixing the experimental apparatus was part of the work.

Across 13 local scan/plan/fix cases, three trials per model, MiMo-V2.6-Flash and Sonnet 4.5 passed 11 cases on every repeat; Qwen3.8-27B did so for nine. Qwen's slow reasoning triggered timeouts, and raising layered idle limits made a previously failing replay succeed. The benchmark was too small to rank these models confidently, and remote GitHub/registry steps were deliberately excluded.

The result is a concrete way to choose model, harness and serving changes separately, instead of interpreting every failed run as a model defect.

## Architecture and evidence

![Build-security evaluation | independent acceptance](../diagrams/build-security-agent.svg)

*The grader tests outcomes, not persuasive plans. Mutation controls test whether the grader itself detects a wrong artifact.* [Diagram source](../diagrams/build-security-agent.dot).


## Sources and related work

- [Project Champagne Part 3: original evaluation](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Inspect evaluation framework](https://inspect.aisi.org.uk/)
- [Engineering deep dive](../engineering/build-security-agent.md)
