# Dennis Ramdass | AI systems engineering

Principal AI Engineer at Upbound and Modelplane maintainer. I build and evaluate inference systems, agents and structured-data applications. Previously founding engineer at Tako and Director of Engineering at VMware AI Labs.

[Website](https://dramdass.com) · [Résumé (Markdown)](hiring/Dennis-Ramdass-Resume.md) · [Résumé (PDF)](hiring/Dennis-Ramdass-Resume.pdf) · [Writing](Writing.md) · [Career timeline](Timeline.md)

## Start here

- **Inference systems:** [Modelplane control plane](case-studies/modelplane.md) and [implementation evidence](engineering/modelplane.md), including [GPU rollout lifecycle](https://github.com/modelplaneai/modelplane/pull/717), [readiness and generation](https://github.com/modelplaneai/modelplane/pull/570), and [capacity at service targets](case-studies/serving-capacity.md).
- **Agent and evaluation infrastructure:** [build-security agent evaluation](case-studies/build-security-agent.md), [ATIF-evals](case-studies/atif-evals.md), and [OutcomeRouter acceptance checks](case-studies/agent-evals.md). [Open Harness Bench](case-studies/open-harness-bench.md) compares model upgrades, context, action filters, and handoffs on fixed cases.
- **Production search and agents:** [Tako](case-studies/tako.md) (real-time search, semantic graph retrieval, warehouse-backed analysis and an always-on agent).
- **Formal verification:** [Modelplane checkpoint recovery and OutcomeRouter contract protocols](case-studies/formal-verification.md), including bounded TLC model checks and guard-removal counterexamples.
- **Engineering leadership:** [VMware](case-studies/vmware-leadership.md) (platform engineering, technical programs and AI Labs leadership).

## Case studies

### Inference, serving and model selection

| Work | Engineering detail |
|---|---|
| [Modelplane](case-studies/modelplane.md) | [API, reconciliation, routing, code and design PRs](engineering/modelplane.md) |
| [Project Champagne](case-studies/project-champagne.md) | [Experimental boundaries](engineering/project-champagne.md) |
| [Capacity study](case-studies/serving-capacity.md) | [Workload and decision table](engineering/serving-capacity.md) |
| [Formal verification](case-studies/formal-verification.md) | [Checkpoint lifecycle](engineering/gpu-cold-start.md#modelplane-integration-design-and-formal-verification) · [Settlement contracts](engineering/agent-evals.md) |
| [GPU checkpoint restore](case-studies/gpu-cold-start.md) | [Experiments and formal lifecycle proposal](engineering/gpu-cold-start.md) |
| [Deploying Muse and Ergo](case-studies/new-models.md) | [Manifest and comparative benchmarks](engineering/new-models.md) |
| [Speech inference](case-studies/speech-pipeline.md) | [Routing, validation and throughput](engineering/speech-pipeline.md) |
| [Decision models](case-studies/decision-models.md) | [Classification, error analysis and economics](engineering/decision-models.md) |
| [PickLLM](case-studies/pickllm.md) | [Model routing research methodology](engineering/pickllm.md) |

### Agents, evaluation and data

| Work | Engineering detail |
|---|---|
| [Build-security agent](case-studies/build-security-agent.md) | [Artifact checks and failure attribution](engineering/build-security-agent.md) |
| [Tako](case-studies/tako.md) | [Product and measurement boundaries](engineering/tako.md) |
| [Natural-language search API](case-studies/tako-search-api.md) | [Deadline and response contract](engineering/tako-search-api.md) |
| [Semantic search agent](case-studies/tako-search-agent.md) | [Graph and evaluation boundaries](engineering/tako-search-agent.md) |
| [Business analyst agent](case-studies/tako-business-analyst.md) | [Warehouse computation](engineering/tako-business-analyst.md) |
| [Proactive intelligence](case-studies/tako-proactive-agent.md) | [Historical scope and constraints](engineering/tako-proactive-agent.md) |
| [OutcomeRouter](case-studies/agent-evals.md) | [Independent acceptance, cost per pass and settlement](engineering/agent-evals.md) |
| [Open Harness Bench](case-studies/open-harness-bench.md) | [Paired harness-layer experiments and replay commands](engineering/open-harness-bench.md) |
| [ATIF-evals](case-studies/atif-evals.md) | [Trace conversion and calibration](engineering/atif-evals.md) |
| [ATIF Analytics](https://github.com/dramdass/atif-analytics) | [Live collaboration atlas](https://dramdass.com/chat-analytics/) |
| [ATIF Visuals](https://github.com/dramdass/atif-visuals) | Reusable aggregate flow diagrams, schema and digest checks |
| [Authorization-aware retrieval (2023)](case-studies/rbac-retrieval.md) | [Metadata-filtered Chroma prototype](https://github.com/dramdass/langchain-rbac-ask-the-doc) |
| [AgentFleet](case-studies/agentfleet.md) | [Competing implementations and decision trails](engineering/agentfleet.md) |

### Independent research and prior engineering

| Work | Engineering detail |
|---|---|
| [VMware engineering leadership](case-studies/vmware-leadership.md) | [Program chronology and public work](engineering/vmware-leadership.md) |
| [Model adaptation and RAG](case-studies/model-adaptation.md) | [VMware program scope](engineering/model-adaptation.md) |
| [BioBrain](case-studies/biobrain.md) | [Symbolic active inference architecture](engineering/biobrain.md) |
| [World-model research](case-studies/world-models.md) | [Research question and limits](engineering/world-models.md) |
| [Model-release review](case-studies/model-release-review.md) | [Draft RFC](engineering/model-release-review.md) |
| [Bracket Computing](case-studies/secure-cloud.md) | [Cloud threat-defense architecture](engineering/secure-cloud.md) |
| [MIT and NetApp](case-studies/bayesian-diagnosis.md) | [Bayesian diagnosis and storage infrastructure](engineering/bayesian-diagnosis.md) |

[Diagram gallery](diagrams/README.md) · [Publications and talks](Writing.md) · [Cover letter (Markdown)](hiring/Dennis-Ramdass-Cover-Letter.md) · [Cover letter (PDF)](hiring/Dennis-Ramdass-Cover-Letter.pdf)

Case studies distinguish published experiments, historical work and proposals. Diagrams label illustrative architecture.

## Other public personal experiments

- [Hacker News For You](https://github.com/dramdass/hackernews-for-you) (2025): design for semantic story retrieval, memory and graph recommendations. Proposed, not implemented.
- [Facts-only](https://github.com/dramdass/facts-only) (2023): expert-classified evidence and a fact-checking chatbot experiment.
