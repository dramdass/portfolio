# BioBrain: symbolic active inference — Engineering document

**Context:** Independent open-source research prototype · public updates Jun 1, 2026

**My role:** Author and research engineer

## Architecture diagram

![BioBrain | commit-and-monitor agent](../diagrams/biobrain.svg)

*Logical dependencies of the eight components. The composer coordinates interactions; arrows denote information or decision flow, not direct inter-component calls.* [Diagram source](../diagrams/biobrain.dot).

## Public v0.2 architecture

| Component | Function |
|---|---|
| Motor cortex | DSL action vocabulary |
| Perception | Pluggable encoder and finer attention |
| Salience | Curate observations for reasoning |
| Curiosity | Bayesian world model and intrinsic-curiosity mechanism |
| Critic | Library of goal detectors |
| Simulator | Forward queries using the world model |
| Ledger | Per-game program memory |
| Planner | Commit to a program and monitor predicted transitions |

The generic brain API is typed over state and action, separating the environment adapter from the brain. The composer coordinates the components. An observation transition comprises previous state, action, next state and detected events; a compute budget bounds the decision. The planner can commit to a program, execute it while monitoring predictions, and re-engage reasoning when a prediction is violated.

Resetting the game and resetting an attempt have different meanings: knowledge can persist across attempts in the same game, but a new game resets per-game state. The public design also describes research iterations; the diagram represents v0.2 as described in the README rather than claiming all later described changes are implemented.

## What is and is not proven

Reported passing unit tests establish component-level functionality, not puzzle-solving performance. A meaningful comparison needs per-game results under the same interaction budgets, seeds, reset rules, action vocabulary and observation privileges, plus ablations for planning and memory. The repository says end-to-end evaluation of the public game set is TBD.

## Sources and related work

- [README](https://github.com/dramdass/biobrain)
- [Public design](https://github.com/dramdass/biobrain/blob/main/docs/DESIGN.md)
- [Case study](../case-studies/biobrain.md)
