# Learning which language model to call — Engineering document

**Context:** VMware/Broadcom research · preprint Dec 12, 2024 · AAAI SEAS 2025

**My role:** Co-author with Dimitrios Sikeridis and Pranay Pareek

## Architecture diagram

![PickLLM | learning a selection policy](../diagrams/pickllm.svg)

*The policy learns from measured outcomes under weighted quality, latency and cost. Reported savings depend on the comparison baseline.* [Diagram source](../diagrams/pickllm.dot).

## Router formulation

Let a model selection be an action. The experiment computes a weighted reward from response quality, cost and latency. A selection algorithm updates action probabilities or values based on observations and can concentrate on one model across a session. That is a model-selection approach, not additional foundation-model training.

The paper studies a gradient-ascent learning automaton and stateless epsilon-greedy Q-learning. Across session trials it varies the reward weights to stress different operational preferences. A separate evaluation scores responses, and HC3 topic-specific sessions compare outcomes with fixed alternative models, including Llama2-70B and Mixtral.

## Results and limitations

- Cost-oriented trial: approximately 60% reduction relative to the maximum-cost scenario, conditional on the studied pool and reward weights.
- Latency-oriented trial: 52% reduction compared with random selection in the best case studied.
- Quality scores were competitive in the tested topic datasets but used judges rather than an objective verifier for every task. Cost and latency vary significantly by model/version/pricing.

The experiments learn per-session preferences; a stateless learner cannot represent detailed conversation context or changing workloads directly. The paper leaves contextual/model-based routing as future work. See sections 3–4 for the exact reward normalization, update rules, setup and results, rather than treating these aggregate gains as guarantees.

## Sources and related work

- [PickLLM paper, full text](https://arxiv.org/html/2412.12170v1)
- [AAAI SEAS 2025 accepted papers](https://seasworkshop.github.io/aaai25/accepted_papers.html)
- [Case study](../case-studies/pickllm.md)
