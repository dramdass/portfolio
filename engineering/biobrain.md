# BioBrain: symbolic active inference prototype

Independent open-source research prototype · Jun 1, 2026 · Author and research engineer

[Case study](../case-studies/biobrain.md) · [Diagram spec](../diagrams/specs/biobrain.json)

![BioBrain v0.2 commit-and-monitor architecture](../diagrams/biobrain.svg)

## Public v0.2 architecture

| Component | Function |
|---|---|
| Motor cortex | DSL action vocabulary |
| Perception | Pluggable state encoder and attention focus |
| Salience | Select relevant observations for reasoning |
| Curiosity | Bayesian world model and intrinsic-curiosity signal |
| Critic | Library of goal detectors |
| Simulator | Forward rollouts over the world model |
| Ledger | Per-game program memory |
| Planner | Commit to a program and monitor predicted transitions |

A typed brain interface parameterized over state and action decouples the environment adapter from internal modules, while the composer coordinates calls between components. Each observed transition records previous state, action, next state, and detected events under a bounded compute budget. The planner commits to a candidate program while monitoring expected transitions. Whenever observations diverge from predictions, it triggers replanning.

Attempt resets and game resets follow distinct rules: learned programs persist across retries inside one game while starting a new game clears per-game memory. The diagram covers the v0.2 architecture from the README. Later research iterations in `docs/DESIGN.md` remain unbuilt design notes.

## Evaluation status

Unit tests verify individual module behavior while end-to-end game benchmarks remain marked TBD in the repository. Credible puzzle-solving claims require per-game scores under identical interaction budgets, random seeds, reset rules, action vocabularies, and observation privileges, paired with planning and memory ablations.

## Sources

- [Repository README](https://github.com/dramdass/biobrain)
- [Public design document](https://github.com/dramdass/biobrain/blob/main/docs/DESIGN.md)
- [Case study](../case-studies/biobrain.md)
