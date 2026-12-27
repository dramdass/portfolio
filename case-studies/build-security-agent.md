# When the eval is wrong: a build-security agent

**Context:** Upbound · build-security agent evaluation · Oct 12, 2026 (publication)

**My role:** Principal AI Engineer, authored evaluation and findings

**The decision:** can a self-hosted open model safely replace the hosted model in a Go dependency remediation agent?

A scanner report supplies an objectively checkable situation. One agent proposed a dependency bump from 0.46 to 0.54, even though the report required 0.56. A believable plan could therefore pass a format check and produce a PR without fixing the vulnerability.

I built an Inspect evaluation with deterministic checks on artifacts from the agent’s local skills. It exposed wrong dependency versions, interrupted runs caused by the harness or inference path, and graders that accepted invalid repairs.

Across 13 local scan/plan/fix cases, three trials per model, MiMo-V2.6-Flash and Sonnet 4.5 passed 11 cases on every repeat; Qwen3.8-27B did so for nine. Qwen's slow reasoning triggered timeouts, and raising layered idle limits made a previously failing replay succeed. The benchmark was too small to rank these models confidently, and remote GitHub/registry steps were deliberately excluded.

The result is a concrete way to choose model, harness and serving changes separately, instead of interpreting every failed run as a model defect.

## Verify the resulting dependency state

A plan giving an apparently plausible version can be inconsistent with the scanner's fixed-version requirement. The evaluation ran the real local skills, retained the scan, plan and fix artifacts, compared versions with scanner evidence, and rescanned the modified tree. Positive controls came from accepted human fixes; deliberately altered outputs tested whether the verifier rejected insufficient versions or missing dependencies. The scanner database was pinned after a previously clean Go version acquired new advisories. Otherwise two runs with identical code would face different ground truth.

## Triage the measurement apparatus before blaming the model

A trace ended at precisely the proxy's 60-second idle limit rather than recording a wrong choice. ModelService timeout alone did not control every load balancer. Qwen completed 4/11 gateway replay requests at the old limit and 5/5 after the change. These unequal replay samples demonstrate a resolved blocker, not a new 100% model-quality estimate. Infrastructure-aborted results were rerun rather than attributed to the worker.

Unattended remediation needs repeat reliability. Check intermediate state, source changes and the final scan separately. A model that occasionally passes is not interchangeable with one that always handles the particular fixture. The benchmark stopped at local stages, so publish/registry side effects still need independent end-to-end validation. [Trial counts and grader controls](../engineering/build-security-agent.md) document the tested contract.

## Architecture

![Build-security evaluation | independent acceptance](../diagrams/build-security-agent.svg)

*The grader tests outcomes, not persuasive plans. Mutation controls test whether the grader itself detects a wrong artifact.* [Diagram spec](../diagrams/specs/build-security-agent.json).

## Measured results

![Build-security agent local stage passes and gateway timeout replay](../diagrams/build-security-results.svg)

*Local stage outcomes alongside the 60-second versus 30-minute gateway idle-timeout replay.* [Chart spec](../diagrams/specs/build-security-results.json).

## Sources

- [Original build-security agent evaluation](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Inspect evaluation framework](https://inspect.aisi.org.uk/)
- [Engineering notes](../engineering/build-security-agent.md)
