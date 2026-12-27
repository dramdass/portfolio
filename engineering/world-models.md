# World models: information versus action budgets

Independent research exploration · 2026 · Ongoing, unpublished

[Case study](../case-studies/world-models.md) · [Diagram spec](../diagrams/specs/world-models.json)

![World-model research comparing memory against costly probes](../diagrams/world-models.svg)

## Information and action budgets

A partially observed agent faces a recurring trade-off between storing history and probing its environment. Dropping an observation works cleanly when a cheap probe recovers the missing fact, while failing when probing burns scarce moves or triggers irreversible state changes.

Clean comparisons decouple memory representation from the planner, observation privileges, and compute or action budget. Picture two environments presenting identical current observations whose distinct histories require different actions. A planner lacking that state distinction must guess, pay to probe, or fall back to a conservative action. Scoring decision quality alongside total action cost captures that trade-off better than state-reconstruction error alone.

## Experimental hygiene

Meaningful trials require fixed seeds on paired inputs, matched action and wall-clock budgets, strong recency and recurrent baselines, held-out environment compositions, and explicit labeling of any hand-supplied domain structure. Methods, code, and empirical results remain unpublished.

## Sources

- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Case study](../case-studies/world-models.md)
