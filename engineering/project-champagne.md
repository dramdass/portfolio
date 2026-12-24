# Project Champagne: operating our own inference stack — Engineering document

**Context:** Upbound · Project Champagne · 2026

**My role:** Principal AI Engineer; co-owned technical work, authored Parts 3 and 5

Published Upbound team project, Sept–Nov 2026: real engineering workloads using self-hosted Modelplane. Dennis authored Parts 3 and 5; other posts are explicitly attributed.

## System boundary and architecture

Conceptual flow:

1. Internal engineering use cases
2. Model / GPU / engine selection
3. Modelplane deployments + gateway
4. Real users and controlled evals
5. Observe, test, tune and roll out

## Design choices and trade-offs

- Run the project as real users would: a control plane above independently operated GPU clusters, real internal use cases, and upstream fixes rather than a hidden fork.
- Separate three operating roles: platform team for fleet/gateway, inference operator for models/engine and cache behavior, and consumers for task-level quality. Make the responsibility for diagnosis explicit.
- Use model-level and system-level evaluation independently. A HTTP 200 does not prove a streaming completion; a ready resource does not prove a usable model; a plausible task artifact does not prove correctness.
- Set rollout acceptance metrics before tests, track latency/errors/cost under representative load and preserve a rollback path. Treat pilot feedback as evidence, not the only evaluator.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Stage 1 | Modelplane internal dogfooding | Chat, agentic coding, build-security use cases; split control plane and GPU infrastructure |
| POCs | Heterogeneous GPUs, v0.4 then 0.5 pre-release | Two proofs exposed silent stream, readiness, capacity and metrics failures |
| Part 3 (Dennis) | Local build-security skills | Artifact-based deterministic grading; separate harness/infrastructure/grader errors |
| Part 5 (Dennis) | Coding-model capacity | Four-node SGLang configuration met target; two nodes did not in tested recipes |
| Retrospective (Sumbry) | Same-model copy test | Engine change isolated a reliability problem; 30% vs 100% in the published diagnostic, not a general benchmark |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Reproduce the public studies using their configurations and task definitions. Compare engine behavior with identical weights/hardware when possible; test stream completion and long calls.
- Collect fleet placement/health and model-level metrics, errors and client-visible latency; add functional probes that exercise the actual request path.
- Evaluate tasks with independent graders, inspect failures, and use staged deployments and load tests before promotion. Keep the 7-week retrospective in team attribution.

## Limitations and failure modes

Team project; articles describe specific POCs, narrow evals and capacity experiments. The test copying names was diagnostic, not a general claim about model quality. Private production traces and customer data are not included.

## Next experiment or documentation task

Build a consolidated, reproducible inference-engineering report: machine/config version, task eval, serving load test, fault injection and economic outcome.

## Evidence and references

- [Part 1 · What it takes to own your intelligence](https://www.upbound.io/blog/drinking-our-own-champagne-what-it-takes-to-own-your-intelligence)
- [Part 2 · Finding the corks](https://www.upbound.io/blog/drinking-our-own-champagne-part-2-finding-the-corks)
- [Part 3 · The build security agent](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Part 4 · Candling the bottles](https://www.upbound.io/blog/drinking-our-own-champagne-part-4-candling-the-bottles)
- [Part 5 · From a self-hosted model pilot to a team](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Part 6 · The model was rarely the problem](https://www.upbound.io/blog/drinking-our-own-champagne-part-6-the-model-was-rarely-the-problem)
- [My Modelplane writing](https://github.com/dramdass/portfolio/blob/main/Writing.md)
- [Capacity case](https://github.com/dramdass/portfolio/blob/main/case-studies/serving-capacity.md)
- [Agent evaluation case](https://github.com/dramdass/portfolio/blob/main/case-studies/build-security-agent.md)
