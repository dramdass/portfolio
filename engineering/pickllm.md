# Learning which language model to call — Engineering document

**Context:** Research publication · 2024–25

**My role:** Co-author with Dimitrios Sikeridis and Pranay Pareek

Co-authored publication: PickLLM, context-aware RL-assisted language model routing; AAAI 2025 SEAS workshop.

## System boundary and architecture

Conceptual flow:

1. Input task/context
2. Routing policy
3. Candidate language model
4. Observe quality, latency, cost
5. Update routing model

## Design choices and trade-offs

- Treat model selection as a sequential decision rather than assuming the same model dominates all tasks. Use exploration to collect comparative evidence and exploitation when confidence is sufficient.
- Define reward in terms meaningful for a downstream application: accuracy/quality, latency, price. Normalize units and make trade-offs explicit; never treat price alone as quality.
- Preserve attribution to all co-authors. The paper is the source for the exact experimental design and empirical results.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Approach A | Learning automaton | Policy selects an LLM using gradient-ascent-based learning |
| Approach B | Stateless Q-learning | Explores and selects candidates using learned values |
| Objective | Quality, latency, cost | Multi-objective selection rather than universal best model |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Read the published methodology and reproduce stated configurations and metrics before extending the work. Use the exact task distributions and reward definition.
- Test on unseen task distributions, compare simple static and oracle baselines, monitor regret against alternatives, and measure adaptation after workload shifts.
- Analyze sensitivity to reward weighting, exploration policy and delayed/noisy quality observations. Include cost of routing decisions themselves.

## Limitations and failure modes

Research on the conditions in the paper; not a production performance guarantee and not solely my work. Avoid claims outside the paper's evaluation scope.

## Next experiment or documentation task

Extend the routing objective to whole-agent task completion and cost-per-pass, with independent graders and online distribution-shift tests.

## Evidence and references

- [PickLLM paper](https://arxiv.org/abs/2412.12170)
- [AAAI SEAS accepted papers](https://seasworkshop.github.io/aaai25/accepted_papers.html)
