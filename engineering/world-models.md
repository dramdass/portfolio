# What should a world model remember? — Engineering document

**Context:** Independent research · 2026 · ongoing

**My role:** Independent research exploration

## Architecture diagram

![World-model research | information versus action](../diagrams/world-models.svg)

*This is a research question and evaluation framework, not a released algorithm, benchmark result or trained system.* [Diagram source](../diagrams/world-models.dot).

## Research note: information and action budgets

An agent sees only a portion of its environment. Sometimes it can discard an observation because a low-cost probe can recover the missing information; sometimes the probe consumes a scarce move or changes the state irreversibly.

The useful comparison separates memory representation from planner, observation privileges and budget. Consider two worlds with identical current observations but different histories that require different actions. A planner without the relevant distinction must either guess, recover the information or take a robust action. Evaluate decision quality and action cost rather than state reconstruction alone.

Important experimental hygiene: fixed seeds and paired inputs, matched action and clock budgets, strong recency/recurrent baselines, held-out environment compositions, and labeling any supplied structure. These are methodological constraints. Detailed methods, source code and experimental results are not released.

No performance claim is made here; this note provides the research question and why it matters for interactive agents.

## Sources and related work

- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Case study](../case-studies/world-models.md)
