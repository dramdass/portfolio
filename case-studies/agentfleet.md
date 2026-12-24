# AgentFleet: competing engineering approaches under one test contract

**Context:** Independent open-source prototype · public commit Dec 4, 2025

**My role:** Author and maintainer

Two coding agents can solve the same task by different designs, but a self-reported completion message is not a reliable comparison. AgentFleet runs alternative implementation approaches in parallel, with a supervisor that generates blind evaluation criteria and weights before the agents implement.

Each agent gets a Git worktree and branch. It iterates against the evaluation, records its decisions, and returns a candidate that can be inspected independently. The tournament ranks candidates using the predefined weighted scores and can open a pull request for the winning branch.

The example in the README compares approaches to a rate limiter; its sample score is illustrative, not a published empirical benchmark. The prototype makes the design choices inspectable, and leaves the worktrees available for a human reviewer.

## Architecture and evidence

![AgentFleet | parallel implementation tournament](../diagrams/agentfleet.svg)

*Git worktrees isolate competing implementations; criteria precede coding, but generated tests still need scrutiny.* [Diagram source](../diagrams/agentfleet.dot).


## Sources and related work

- [AgentFleet repository](https://github.com/dramdass/agentfleet)
- [Engineering deep dive](../engineering/agentfleet.md)
- [OutcomeRouter: a subsequent independent acceptance approach](agent-evals.md)
