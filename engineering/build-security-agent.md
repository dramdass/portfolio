# Evaluating a build-security remediation agent

Upbound · Oct 12, 2026 · Principal AI Engineer, evaluation author

[Case study](../case-studies/build-security-agent.md) · [Diagram spec](../diagrams/specs/build-security-agent.json)

![Build-security independent acceptance pipeline](../diagrams/build-security-agent.svg)

## Evaluation contract

Inspect launches the real remediation skill container against pinned Go modules and a frozen Grype vulnerability database, passing intermediate files between skill stages. The grader derives required dependency versions from the scan report and inspects modified files directly. After fixes run, it rescans the repository and checks working-tree state. It also rejects unintended Git commits. Evaluation runs the four local stages and excludes remote publishing.

| Stage (latest round) | MiMo | Qwen3.8 | Sonnet 4.5 |
|---|---:|---:|---:|
| Scan | 14/15 | 15/15 | 15/15 |
| Plan | 12/12 | 9/12 | 12/12 |
| Fix | 11/12 | 9/12 | 8/12 |
| All three repeats passed | 11/13 | 9/13 | 11/13 |

MiMo ran on two RTX PRO 6000 GPUs and Qwen ran on one L40S in FP8, both on vLLM. Sonnet ran over its hosted API. Small fixture counts measure harness reliability and failure shapes on selected repositories while leaving broader security coverage unmeasured.

## Debugging the harness

An unpinned scanner database drifted mid-study when a previously clean Go version gained 13 new advisories, invalidating cross-run comparisons until we froze the database. A separate scan failure traced to a skill waiting on an absent result file, which shared context requiring file verification fixed across the tested models without maintaining model-specific forks.

A gateway proxy also cut off long reasoning requests silently at exactly 60 seconds. Raising the `ModelService` timeout alone failed because two upstream load balancers and retry settings also enforced idle limits.

| Gateway replay | Completed |
|---|---:|
| MiMo, 60s idle | 3/3 |
| Qwen, 60s idle | 4/11 |
| Qwen, 30m idle | 5/5 |

![Build-security agent local stage passes and gateway timeout replay](../diagrams/build-security-results.svg)

Switching the auxiliary helper to MiMo resolved a separate helper-model stall. The harness logged infrastructure-aborted trials as unmeasured and reran them so network timeouts never corrupted model scores.

## Grader validation

We tested the grader itself against merged human fixes as positive controls and deliberately broken fixes as negative controls. Negative mutations included insufficient dependency bumps, omitted dependencies, and false claims that no fix existed. Those controls caught a missing grader check early.

Hide fixture names from the worker so models solve the repository state directly. Rerun the vulnerability scanner at the end, since a version bump that clears one release branch can remain vulnerable on another.

The published article contains detailed latency distributions and trace examples. For unattended security automation, safe failure behavior and repeatable passes across trials mattered most.

## Sources

- [Build-security agent evaluation](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Inspect evaluation framework](https://inspect.aisi.org.uk/)
- [Case study](../case-studies/build-security-agent.md)
