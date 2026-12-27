# AgentFleet: parallel branch tournament

Independent open-source prototype · Dec 4, 2025 · Author and maintainer

[Case study](../case-studies/agentfleet.md) · [Diagram spec](../diagrams/specs/agentfleet.json)

![AgentFleet parallel worktree tournament and decision trail](../diagrams/agentfleet.svg)

## Architecture components

| Component | Responsibility |
|---|---|
| Supervisor / planner | Define criteria, tests, metrics, and weights before coding starts |
| Agent runner | Build a named approach and iterate against failing checks |
| Per-agent Git worktree | Isolate concurrent edits and keep each candidate branch inspectable |
| Tournament evaluator | Score and rank branches under the pre-agreed weights |
| Decision trail | Record interpretive assumptions made during design and coding |
| CLI and PR integration | Display scores and optionally open a pull request for the top branch |

## Design choices and limits

Giving each worker its own Git worktree makes candidate patches reproducible and reviewable without leaking uncommitted edits across branches. Locking evaluation criteria before agents write code stops post-hoc scoring tweaks from favoring one branch.

Because the same supervisor generates initial checks and weights, automated scores reflect that chosen objective and can miss gaps that human code review or independent adversarial tests catch. The prototype supports interactive and speculative decision modes, persistent worktrees, local or cloned GitHub repositories, and optional pull-request creation to propose a candidate for review.

## Sources

- [Repository and example](https://github.com/dramdass/agentfleet)
- [Case study](../case-studies/agentfleet.md)
