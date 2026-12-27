# BioBrain: symbolic active inference in interactive environments

**Context:** Independent open-source research prototype · public updates Jun 1, 2026

**My role:** Author and research engineer

BioBrain explores the problem of learning how to act in an unfamiliar grid environment with limited observations and no task-specific pretraining. Rather than have a language model choose every next action, it decomposes the system into eight explicit components for online inference, perception, action, memory, and planning.

The public v0.2 architecture includes a pluggable encoder, salience, Bayesian world-model updates and intrinsic curiosity, goal detectors, forward simulation, per-game memory, action vocabulary, and a commit-and-monitor planner. When a predicted transition stops matching observation, the planner can return to reasoning.

The public prototype reports passing unit tests. End-to-end evaluation on the public game set remains open.

## Program execution with explicit uncertainty

An adapter supplies State and Action types plus a pluggable Encoder. The brain sees fact sets rather than hard-coding an environment schema. The composer mediates component interaction. Curiosity maintains a Bayesian model of next facts conditioned on context; Salience curates modeled variables, retains surprising observations and requests finer perception when coarse facts are insufficient. Simulator queries the model, Critic provides goal detectors, and Ledger persists program knowledge within a game.

Commit-and-monitor planning executes a proposed program while comparing predicted and observed transitions. A surprising transition can re-engage reasoning rather than blindly continue. The public design separates game reset, which clears game-specific knowledge, from an attempt reset, which preserves it. Its later described v0.3 additions include a within-game search graph and role fingerprints. These are research iterations described in the spec, not a completed game-set benchmark. [Public design](https://github.com/dramdass/biobrain/blob/main/docs/DESIGN.md) records the component interfaces and lifecycle.

## Architecture

![BioBrain | commit-and-monitor agent](../diagrams/biobrain.svg)

*Logical dependencies of the eight components. The composer coordinates interactions; arrows denote information or decision flow, not direct inter-component calls.* [Diagram spec](../diagrams/specs/biobrain.json).

## Sources

- [Public implementation](https://github.com/dramdass/biobrain)
- [Engineering notes](../engineering/biobrain.md)
- [Ongoing world-model research](world-models.md)
