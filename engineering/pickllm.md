# PickLLM: learning which language model to call

VMware / Broadcom research · Preprint Dec 12, 2024 · AAAI SEAS 2025 · Co-author with Dimitrios Sikeridis and Pranay Pareek

[Case study](../case-studies/pickllm.md) · [Diagram spec](../diagrams/specs/pickllm.json)

![PickLLM model-selection policy loop](../diagrams/pickllm.svg)

## Router formulation

PickLLM models LLM selection as a bandit action over a pool of existing models without additional weight training. Each query returns a weighted scalar reward combining measured response quality, token cost, and latency. Online selection updates action probabilities or value estimates across a session and can concentrate on one model for the active objective.

The paper evaluates a gradient-ascent learning automaton alongside stateless epsilon-greedy Q-learning, sweeping reward weights to model cost-first, latency-first, and balanced regimes. Separate evaluation scores responses across HC3 topic sessions against fixed single-model baselines including Llama2-70B and Mixtral.

## Measured findings and limits

- **Cost-focused regime.** Cut inference spend by roughly 60% relative to the maximum-cost baseline under the paper's model pool and reward weights.
- **Latency-focused regime.** Cut latency by up to 52% against random model selection in the strongest studied case.
- **Quality trade-off.** Maintained competitive topic-dataset scores while relying on automated judges across open-ended responses, where actual cost and latency shift whenever model versions or pricing change.

Because the learners are stateless per session, they do not condition on fine-grained prompt features or abrupt workload shifts. The paper leaves contextual routing to future work. Sections 3 and 4 of the paper give full reward normalization formulas, update rules, and experimental tables.

## Sources

- [PickLLM paper (arXiv:2412.12170)](https://arxiv.org/html/2412.12170v1)
- [AAAI SEAS 2025 accepted papers](https://seasworkshop.github.io/aaai25/accepted_papers.html)
- [Case study](../case-studies/pickllm.md)
