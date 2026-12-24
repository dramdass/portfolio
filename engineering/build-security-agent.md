# When the eval is wrong: a build-security agent — Engineering document

**Context:** Upbound · Project Champagne part 3 · 2026

**My role:** Principal AI Engineer; authored evaluation and findings

Dennis’s October 12 Upbound article: evaluation of internal build-security workflows using open models, with deterministic grading of the local steps.

## System boundary and architecture

Conceptual flow:

1. Scanner input / reference
2. Skill 1…4 produce artifacts
3. Local file/state checks
4. Scanner & plan validation
5. Classify failures before model conclusions

## Design choices and trade-offs

- Start from the objective checks engineers already apply: does the dependency change actually satisfy the scanner and fix the intended issue? Separate plan correctness from output format.
- Have each skill write artifacts the next stage consumes. The grader sees the artifacts rather than trusting a textual assertion. File mentions do not demonstrate that a file was written.
- Diagnose results by checking whether the harness, infrastructure or grader failed before evaluating model capability. Hold all but the intended variable stable as much as possible.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Scope | Four local stages | Remote GitHub and registry stages excluded from evaluation |
| Grader | Deterministic checks of produced files, versions and scanner outcomes | Avoid grading surface fluency or assertions of completion |
| Result | Small benchmark runs | Open model comparable on measured stages; other misses often timeouts, not uniformly model failures |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Use reference tasks with known outcomes and inspect each stage. Check the required artifact exists, it contains the specific correct data, and the scanner/evidence agrees.
- Record traces and explicit stop reasons; distinguish wall-clock timeout, engine error, permission failure, harness bug, grader bug, and real task failure. Maintain known positive/negative grader fixtures.
- Repeat on held-out tasks and report pass rate, timeout/error rate, wall clock and cost. Do not extrapolate local-stage success into full remote-workflow reliability.

## Limitations and failure modes

Small study with local-step scope and particular model/serving configurations. It is not a claim that autonomous security changes should be accepted without review.

## Next experiment or documentation task

Freeze a repeatable task set, audit graders against human review, and add authorized integration tests for the remaining stages where appropriate.

## Evidence and references

- [Author's Upbound article](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Project Champagne overview](https://github.com/dramdass/portfolio/blob/main/case-studies/project-champagne.md)
