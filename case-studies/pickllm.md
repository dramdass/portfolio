# Learning which language model to call

**Context:** VMware/Broadcom research · preprint Dec 12, 2024 · AAAI SEAS 2025

**My role:** Co-author with Dimitrios Sikeridis and Pranay Pareek

In 2024, Dimitrios Sikeridis, Pranay Pareek and I co-authored PickLLM, a study of choosing between available language models while adapting to an application's cost, latency and response-quality preferences.

Instead of querying every model for every prompt, the router explores alternatives and learns which tends to be preferable for the current session. The paper compares a learning automaton using gradient-ascent updates with stateless epsilon-greedy Q-learning; a customizable score combines measured quality, price and latency.

On the paper's benchmark sessions the best cost-focused variant lowered total cost by approximately 60% relative to the specified high-cost comparison, and a latency-focused trial reduced mean latency by 52% relative to random routing. These were separate experiments, not simultaneous universal savings. Quality was evaluated with external scoring models against four-member model pools and dataset prompts.

The paper is a useful earlier expression of my inference-economics work: learn how to choose a resource based on evaluated outcome, not just model size.

## The routing objective depends on the application

The paper treats model selection as an action and the observed response as feedback. Reward is a weighted, normalized combination of quality, cost and latency. A cost-sensitive application therefore need not converge to the same choice as a latency-sensitive one. The study used a gradient learning automaton and stateless epsilon-greedy Q-learning to adapt the selection over a session; it did not train the LLM weights.

The key comparison is between selection policies under the same model pool, data and reward weights. A per-session learner cannot directly represent complex evolving conversation state or changing cost/latency distributions; a contextual router and held-out workloads are natural follow-on experiments, not shipped PickLLM features. Use the [full paper](https://arxiv.org/html/2412.12170v1) for the exact reward, learning rules and baselines. The reported cost and latency benefits use different comparison baselines and should never be combined into one headline.

## Architecture and evidence

![PickLLM | learning a selection policy](../diagrams/pickllm.svg)

*The policy learns from measured outcomes under weighted quality, latency and cost. Reported savings depend on the comparison baseline.* [Diagram source](../diagrams/pickllm.dot).


## Sources and related work

- [PickLLM paper, full text](https://arxiv.org/html/2412.12170v1)
- [AAAI SEAS 2025 accepted papers](https://seasworkshop.github.io/aaai25/accepted_papers.html)
- [Engineering deep dive](../engineering/pickllm.md)
