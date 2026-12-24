# BioBrain: symbolic active inference in interactive environments

**Context:** Independent open-source research prototype · public updates Jun 1, 2026

**My role:** Author and research engineer

BioBrain explores the problem of learning how to act in an unfamiliar grid environment with limited observations and no task-specific pretraining. Rather than have a language model choose every next action, it decomposes the system into eight explicit components for online inference, perception, action, memory, and planning.

The public v0.2 architecture includes a pluggable encoder, salience, Bayesian world-model updates and intrinsic curiosity, goal detectors, forward simulation, per-game memory, action vocabulary, and a commit-and-monitor planner. When a predicted transition stops matching observation, the planner can return to reasoning.

This is an exploratory prototype, separate from my ongoing unpublished world-model research. The public README reports passing unit tests; end-to-end results on the public game set are explicitly still to be established. I do not claim ARC-AGI-3 benchmark scores, model superiority, or a completed evaluation.

## Architecture and evidence

![BioBrain | commit-and-monitor agent](../diagrams/biobrain.svg)

*Logical dependencies of the eight components. The composer coordinates interactions; arrows denote information or decision flow, not direct inter-component calls.* [Diagram source](../diagrams/biobrain.dot).


## Sources and related work

- [Public implementation](https://github.com/dramdass/biobrain)
- [Engineering deep dive](../engineering/biobrain.md)
- [Ongoing world-model research](world-models.md)
