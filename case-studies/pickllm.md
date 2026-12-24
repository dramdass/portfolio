# Learning which language model to call

**Context:** Research publication · 2024–25

**My role:** Co-author with Dimitrios Sikeridis and Pranay Pareek

Co-authored research on reinforcement-learning-assisted routing across LLMs with quality, latency and cost objectives.

**AAAI 2025** — SEAS workshop.

## The problem

Multiple LLMs differ in task-specific ability, serving latency and cost. A single fixed model can be the wrong choice, especially when the router sees tasks with different difficulty.

## What we explored

PickLLM studies adaptive model selection through reinforcement-learning approaches, including a learning automaton and stateless Q-learning. The router's objective considers response quality together with the cost and latency of a model call.

## Why it connects to my current work

Model routing is a smaller version of an engineering allocation problem: decide which resource to use under a quality constraint, collect outcome evidence and improve the decision. That connects directly to decision-model benchmarks and the cost of a passing agent result.

## Evidence

The paper is public and provides the detailed experimental setup. The project is co-authored research, not solely my work, and its findings should be read within the paper's benchmark conditions.

## Evidence & references

- [PickLLM paper](https://arxiv.org/abs/2412.12170)
- [AAAI SEAS accepted papers](https://seasworkshop.github.io/aaai25/accepted_papers.html)
