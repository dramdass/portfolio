# When the eval is wrong: a build-security agent — Engineering document

**Context:** Upbound · Project Champagne Part 3 · Oct 12, 2026 (publication)

**My role:** Principal AI Engineer; authored evaluation and findings

## Architecture diagram

![Build-security evaluation | independent acceptance](../diagrams/build-security-agent.svg)

*The grader tests outcomes, not persuasive plans. Mutation controls test whether the grader itself detects a wrong artifact.* [Diagram source](../diagrams/build-security-agent.dot).

## Evaluation contract

Rather than score an answer with another LLM, Inspect starts the real skill container against pinned Go modules and a fixed Grype database. Intermediate files flow between skills; the grader computes the required dependency versions from the scan report, inspects actual modified files, re-scans after a fix, checks source state and verifies no unintended Git commits. Four local stages are gradable; remote publishing was excluded.

| Stage (latest round) | MiMo | Qwen3.8 | Sonnet 4.5 |
|---|---:|---:|---:|
| Scan | 14/15 | 15/15 | 15/15 |
| Plan | 12/12 | 9/12 | 12/12 |
| Fix | 11/12 | 9/12 | 8/12 |
| All three repeats passed | 11/13 | 9/13 | 11/13 |

MiMo ran on two RTX PRO 6000s, Qwen on one L40S (FP8), both vLLM; Sonnet via hosted API. These are small denominators and selected task fixtures, not security-effectiveness estimates.

## Debugging the experiment

A dynamic scanner database changed the ground truth between runs (a previously clean Go version acquired 13 advisories). Pinning the database fixed comparison validity. An apparent failure to produce the scan artifact traced to a skill waiting for a missing result; common context requiring file verification resolved it without maintaining model-specific forks.

A proxy showed exactly 60-second silent failures on large reasoning requests. Adjusting the ModelService timeout alone wasn't enough: two load balancers and retry behavior were also implicated.

| Gateway replay | Completed |
|---|---:|
| MiMo, 60s idle | 3/3 |
| Qwen, 60s idle | 4/11 |
| Qwen, 30m idle | 5/5 |

A separate helper-model stall was addressed by using MiMo for the helper. Infrastructure-aborted trials were recorded as unmeasured and rerun, not assigned a model-error score.

## Grader validation

Use merged human fixes as positive controls and altered fixes as negative controls: insufficient versions, missing dependency, or a false assertion that no fix exists. This revealed a missing check. Hide fixture labels from the worker; otherwise a model can recognize the scenario rather than solve it. Check the final scanner state because a valid minimum on one release branch can remain vulnerable on another.

The original publication contains more detailed trace examples, including model latency and the different failure modes. The practical conclusion was not model equivalence but identifying the safer failure behavior and the need for repeat reliability in unattended automation.

## Sources and related work

- [Project Champagne Part 3: original evaluation](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Inspect evaluation framework](https://inspect.aisi.org.uk/)
- [Case study](../case-studies/build-security-agent.md)
