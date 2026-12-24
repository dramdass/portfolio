# What should a world model remember?

**Context:** Independent research · 2026 · ongoing

**My role:** Independent research exploration

**Research in progress.**

My independent work studies what an agent needs to remember when it can take actions to recover information. In a partially observed interactive environment, a compressed representation may predict observations while discarding distinctions that are decisive for planning.

I am investigating bounded memory, probing and the difference between identifying a hidden state and making a good decision. The test is the quality of actions under a fixed interaction/time budget rather than the visual fidelity of a world reconstruction.

The work is unpublished. I am not making claims about novelty, trained model performance, accepted results or benchmark ranking. This is a research direction, not a completed engineering case study.

## What action quality can reveal that reconstruction cannot

Consider two possible histories with the same current observation but different actions required to reach a goal. If memory maps both to the same representation, it may predict the observation while discarding exactly what planning needs. A probe can recover the distinction, but it consumes an interaction or changes the state.

A useful comparison must match observation privileges and interaction budgets, then ask whether the agent makes the correct decision under the same information/time constraints. Evaluate success and probe cost together rather than privilege representation fidelity. Strong recency/recurrent baselines and held-out environment compositions are essential to avoid conflating information access with memory performance. This is an illustrative research question. My separate public [BioBrain prototype](biobrain.md) is an inspectable system, not evidence of completed performance on this ongoing question.

## Architecture and evidence

![World-model research | information versus action](../diagrams/world-models.svg)

*This is a research question and evaluation framework, not a released algorithm, benchmark result or trained system.* [Diagram source](../diagrams/world-models.dot).


## Sources and related work

- [BioBrain: separate public prototype](biobrain.md)

- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Engineering deep dive](../engineering/world-models.md)
