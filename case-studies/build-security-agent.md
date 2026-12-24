# When the eval is wrong: a build-security agent

**Context:** Upbound · Project Champagne part 3 · 2026

**My role:** Principal AI Engineer; authored evaluation and findings

Measured whether self-hosted open models could handle a real build-security workflow, then isolated model, harness, serving and grader failure modes.

**4 steps** — local artifact-producing steps independently graded.

## The problem

A build agent can produce a perfectly formatted dependency-update plan that still leaves the vulnerability unresolved. A plausible response and a passing formatting check are not enough.

## Design

The agent used a chain of skills with files between stages. We graded the four local steps deterministically against expected artifacts and the scanner’s results. The two stages that affect remote systems were excluded from this evaluation. Compare the same tasks across model/serving configurations and keep grading separate from the worker.

## What we discovered

A low score did not always mean a bad model. We found failures caused by the harness, timeout and infrastructure behavior, and flawed checks. An early check counted mentions of a file as actual writes; inspecting artifacts exposed that defect. Fix the evaluator before drawing model-quality conclusions.

## What the study supports

Small runs suggested one open model performed comparably to Claude on locally gradable tasks while another missed tasks primarily due to timeouts. The study did not establish full production reliability or equivalence across all stages. This is a lesson about evaluation integrity as much as model choice.

## Evidence & references

- [Author's Upbound article](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Project Champagne overview](https://github.com/dramdass/portfolio/blob/main/case-studies/project-champagne.md)
