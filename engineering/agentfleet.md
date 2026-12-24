# AgentFleet: competing engineering approaches — Engineering document

**Context:** Independent open-source prototype · public commit Dec 4, 2025

**My role:** Author and maintainer

## Architecture diagram

![AgentFleet | parallel implementation tournament](../diagrams/agentfleet.svg)

*Git worktrees isolate competing implementations; criteria precede coding, but generated tests still need scrutiny.* [Diagram source](../diagrams/agentfleet.dot).

## Components

| Component | Responsibility |
|---|---|
| Supervisor / planner | Establish criteria, tests, metrics and weights before implementation |
| Agent runner | Implement a named approach and iterate through evaluation failures |
| Per-agent Git worktree | Keep concurrent modifications isolated; retain a branch for review |
| Tournament | Apply weighted evaluation to the candidates and rank them |
| Decision trail | Preserve interpretive choices for comparison and review |
| CLI and PR integration | Surface results and optionally propose a winning branch |

## Design decisions

Branch isolation makes each candidate reproducible and reviewable without copying one agent's uncommitted changes into another candidate. Evaluation criteria precede the implementation so that the ranking is not chosen to favor the resulting code. The supervisor is not independent human ground truth: a generated test may still be incomplete or wrong, and weighted criteria reflect the chosen objective.

The public code supports interactive and speculative decision modes, persistent worktrees, local repositories or cloning a GitHub repository, and optional automatic pull requests. The ranking proposes a candidate; it does not demonstrate deployment readiness. Human review and independent hidden or adversarial checks remain valuable.

## Sources and related work

- [Repository and example](https://github.com/dramdass/agentfleet)
- [Case study](../case-studies/agentfleet.md)
