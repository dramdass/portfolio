# A startup pivot to cloud threat defense — Engineering document

**Context:** Bracket Computing · 2014–18

**My role:** Staff Software Engineer; technical lead and forward-deployed engineer

Bracket Computing historical work; public patent evidence plus résumé description. Security concepts are high-level, with no client configuration or sensitive implementation details.

## System boundary and architecture

Conceptual flow:

1. Enterprise workload
2. Hypervisor-layer observations
3. Behavior / policy assessment
4. Security control plane
5. Customer operations and review

## Design choices and trade-offs

- Target the adoption problem: improve visibility and threat defense for cloud workloads without requiring every application to be modified. Validate the architecture against real customer constraints.
- Build a shared control plane that supports reliable policy changes and lifecycle management. Treat agentless observability as a design constraint, not proof of perfect detection.
- Make customer deployment experience part of product development. A security architecture must be operable by the team that inherits it.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Prototype | Server Guard | Individual initial POC evolved into team-delivered flagship product |
| Cloud platform | Public APIs and internal services | Go / Kubernetes / AWS control-plane development per résumé |
| External record | U.S. patents | Co-inventor attribution; not sole credit for the company outcome |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Evaluate coverage and false positives on representative, approved workload traces. Test policy correctness, lifecycle changes, safe update/rollback and tenant boundaries.
- Assess operational side effects and supportability; record customer-approved requirements, deployment readiness and known gaps. Do not infer effectiveness from patent ownership.
- For a pivot, compare adoption and technical feasibility against the original direction and document the team decision.

## Limitations and failure modes

Historical summary and public patents, no proprietary customer or detection data. Acquisition was a company/team outcome, not solely attributable to one engineer.

## Next experiment or documentation task

Curate a shareable architectural diagram and a public explanation of the tradeoff between workload instrumentation and external visibility.

## Evidence and references

- [Virtual-machine threat defense patent](https://patents.google.com/patent/US9892256B1/en)
- [Tag-based network policy patent](https://patents.google.com/patent/US10652281B1/en)
