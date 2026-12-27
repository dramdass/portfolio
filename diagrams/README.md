# Architecture diagrams

These figures distinguish published systems, historical architecture sketches, and illustrative research. They are not a substitute for the source evidence or a claim that undisclosed implementation details are known. Blue nodes mark inputs or system components; amber marks checks, policy or decision boundaries. Green often marks an output. The figures have editable Graphviz or SVG source.

| Diagram | Evidence scope | Engineering note | Source |
|---|---|---|---|
| [Modelplane – fleet and workload API](modelplane.svg) | Published API architecture · July 2026 | [Engineering](../engineering/modelplane.md) | [DOT](modelplane.dot) |
| [Self-hosted inference – engineering feedback loop](self-hosted-inference.svg) | Published project synthesis · September–November 2026 | [Engineering](../engineering/self-hosted-inference.md) | [DOT](self-hosted-inference.dot) |
| [Build-security evaluation – independent acceptance](build-security-agent.svg) | Published experiment · October 2026 | [Engineering](../engineering/build-security-agent.md) | [DOT](build-security-agent.dot) |
| [Serving capacity – replay and acceptance](serving-capacity.svg) | Published experiment · October 2026 | [Engineering](../engineering/serving-capacity.md) | [DOT](serving-capacity.dot) |
| [Decision model – separate signal from policy](decision-models.svg) | Published experiment · December 2026 | [Engineering](../engineering/decision-models.md) | [DOT](decision-models.dot) |
| [Inference readiness – checkpoint and restore](gpu-cold-start.svg) | Published experiment · December 2026 | [Engineering](../engineering/gpu-cold-start.md) | [DOT](gpu-cold-start.dot) |
| [Day-zero inference – comparable measurement paths](new-models.svg) | Published experiment · December 2026 | [Engineering](../engineering/new-models.md) | [DOT](new-models.dot) |
| [Speech inference – multipart routing and extraction](speech-pipeline.svg) | Published experiment · December 2026 | [Engineering](../engineering/speech-pipeline.md) | [DOT](speech-pipeline.dot) |
| [PickLLM – learning a selection policy](pickllm.svg) | Published research · 2024 preprint / 2025 workshop | [Engineering](../engineering/pickllm.md) | [DOT](pickllm.dot) |
| [Tako – four successive product capabilities](tako.svg) | Historical summary · July 2024–January 2026 | [Engineering](../engineering/tako.md) | [DOT](tako.dot) |
| [Real-time search – request path under a hard deadline](tako-search-api.svg) | Historical architecture sketch · stage timings undisclosed | [Engineering](../engineering/tako-search-api.md) | [DOT](tako-search-api.dot) |
| [Semantic search – classification and graph retrieval](tako-search-agent.svg) | Historical architecture sketch · internal interfaces undisclosed | [Engineering](../engineering/tako-search-agent.md) | [DOT](tako-search-agent.dot) |
| [Analyst agent – just-in-time analysis](tako-business-analyst.svg) | Historical architecture sketch · exact execution stack undisclosed | [Engineering](../engineering/tako-business-analyst.md) | [DOT](tako-business-analyst.dot) |
| [Proactive intelligence – act or remain quiet](tako-proactive-agent.svg) | Illustrative design · not a historical implementation diagram | [Engineering](../engineering/tako-proactive-agent.md) | [DOT](tako-proactive-agent.dot) |
| [VMware – progression from platform to portfolio](vmware-leadership.svg) | Career chronology · 2018–2024 | [Engineering](../engineering/vmware-leadership.md) | [DOT](vmware-leadership.dot) |
| [Project Trinidad – telemetry and learning](project-trinidad.svg) | Public patent and research synthesis · 2022–23 | [Engineering](../engineering/project-trinidad.md) | [SVG source](project-trinidad.svg) |
| [Model adaptation – behavior and knowledge](model-adaptation.svg) | Conceptual architecture · VMware program scope | [Engineering](../engineering/model-adaptation.md) | [DOT](model-adaptation.dot) |
| [Bracket Computing – guest and hypervisor boundary](secure-cloud.svg) | Conceptual topology from public patent · 2014–2018 | [Engineering](../engineering/secure-cloud.md) | [DOT](secure-cloud.dot) |
| [Bayesian diagnosis – combine expertise and evidence](bayesian-diagnosis.svg) | Thesis methodology · MIT 2009 | [Engineering](../engineering/bayesian-diagnosis.md) | [DOT](bayesian-diagnosis.dot) |
| [OutcomeRouter – independent acceptance boundary](agent-evals.svg) | Public implementation and formal model · 2026 | [Engineering](../engineering/agent-evals.md) | [DOT](agent-evals.dot) |
| [Open Harness Bench – fixed-case comparison](open-harness-bench.svg) | Public benchmark (integrated into main Dec 2026) · November 2026 | [Engineering](../engineering/open-harness-bench.md) | [SVG source](open-harness-bench.svg) |
| [World-model research – information versus action](world-models.svg) | Research question · 2026 · illustrative, unpublished | [Engineering](../engineering/world-models.md) | [DOT](world-models.dot) |
| [ATIF-evals – trace to calibrated benchmark](atif-evals.svg) | Public implementation · December 2026 | [Engineering](../engineering/atif-evals.md) | [DOT](atif-evals.dot) |
| [ATIF Analytics and Visuals – local-to-public data boundary](../engineering/atif-analytics.md#data-and-authority-boundaries) | Released pipeline · December 2026 | [Engineering](../engineering/atif-analytics.md) | Mermaid in engineering note |
| [formal-plan – verified Plan Mode gate and ATIF audit](formal-plan.svg) | Public implementation · December 2026 | [Engineering](../engineering/formal-plan.md) | [DOT](formal-plan.dot) |
| [AgentFleet – parallel implementation tournament](agentfleet.svg) | Public prototype · December 2025 | [Engineering](../engineering/agentfleet.md) | [DOT](agentfleet.dot) |
| [BioBrain – commit-and-monitor agent](biobrain.svg) | Public v0.2 architecture · June 2026 | [Engineering](../engineering/biobrain.md) | [DOT](biobrain.dot) |
| [Release review – claims, evidence and affected people](model-release-review.svg) | Draft RFC · November 2026 · conceptual | [Engineering](../engineering/model-release-review.md) | [DOT](model-release-review.dot) |

## Experiment figures

- [Capacity at service targets](capacity-results.svg): passing session count and GPU economics.
- [Cold launch vs checkpoint restoration](cold-start-results.svg): measured readiness time.
- [Decision-model accuracy and cost](decision-results.svg): balanced sample and workload-dependent estimates.
