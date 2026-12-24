# Learning which language model to call

**Context:** VMware/Broadcom research · preprint Dec 12, 2024 · AAAI SEAS 2025

**My role:** Co-author with Dimitrios Sikeridis and Pranay Pareek

In 2024, Dimitrios Sikeridis, Pranay Pareek and I co-authored PickLLM, a study of choosing between available language models while adapting to an application's cost, latency and response-quality preferences.

Instead of querying every model for every prompt, the router explores alternatives and learns which tends to be preferable for the current session. The paper compares a learning automaton using gradient-ascent updates with stateless epsilon-greedy Q-learning; a customizable score combines measured quality, price and latency.

On the paper's benchmark sessions the best cost-focused variant lowered total cost by approximately 60% relative to the specified high-cost comparison, and a latency-focused trial reduced mean latency by 52% relative to random routing. These were separate experiments, not simultaneous universal savings. Quality was evaluated with external scoring models against four-member model pools and dataset prompts.

The paper is a useful earlier expression of my inference-economics work: learn how to choose a resource based on evaluated outcome, not just model size.

## Architecture and evidence

![PickLLM | learning a selection policy](../diagrams/pickllm.svg)

*The policy learns from measured outcomes under weighted quality, latency and cost. Reported savings depend on the comparison baseline.* [Diagram source](../diagrams/pickllm.dot).


## Sources and related work

- [PickLLM paper, full text](https://arxiv.org/html/2412.12170v1)
- [AAAI SEAS 2025 accepted papers](https://seasworkshop.github.io/aaai25/accepted_papers.html)
- [Engineering deep dive](../engineering/pickllm.md)
