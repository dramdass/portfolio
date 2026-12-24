# Always-on proactive intelligence agent

**Context:** Tako · founding engineer · 2024–26

**My role:** Founding engineer; proactive agent development

Extended the analytical workflow beyond a single user request: an agent that works continuously and surfaces relevant developments.

**Always on** — proactive agent rather than a one-shot query.

## The problem

A business user must otherwise ask every new question by hand; data can change before anyone thinks to investigate. Proactive intelligence shifts the product from answering a request toward noticing when fresh analysis might be useful.

## What I built

The always-on proactive agent was the next stage of the Tako product after the search API, the knowledge-graph search agent and JIT analyst. It created an ongoing rather than purely reactive experience. This portfolio records the project and its place in the product evolution, without asserting undocumented scheduler or model implementation details.

## Engineering design questions

An always-on agent needs a notion of relevance, meaningful change, duplicate suppression, state across runs, acceptable alert volume and reliable analytical provenance. Evaluate it as a recurring workflow: did it find the right information when it mattered, was the resulting analysis correct, and did the notification justify the user's attention?

## Result and scope

The product work occurred as part of Tako’s progression toward proactive intelligence. No numeric accuracy, compute cost or adoption statistic specific to this agent is asserted here. The 10M+ query scale belongs to the broader product and customer integrations.

## Evidence & references

- [Business analyst agent](https://github.com/dramdass/portfolio/blob/main/case-studies/tako-business-analyst.md)
- [Tako product overview](https://github.com/dramdass/portfolio/blob/main/case-studies/tako.md)
