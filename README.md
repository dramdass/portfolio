# Dennis Ramdass | AI systems engineering

Principal AI Engineer at Upbound and Modelplane maintainer. I build and evaluate inference systems, agents and structured-data applications. Previously founding engineer at Tako and Director of Engineering at VMware AI Labs.

[Website](https://dramdass.com) · [Résumé (Markdown)](hiring/Dennis-Ramdass-Resume.md) · [Résumé (PDF)](hiring/Dennis-Ramdass-Resume.pdf) · [Writing](Writing.md) · [Career timeline](Timeline.md)

## Selected engineering work

| Problem | My contribution and strongest evidence |
|---|---|
| Inference fleet lifecycle | [Modelplane](case-studies/modelplane.md): maintained the control-plane API and fixed GPU rollout and readiness failures ([merged claim-template fix](https://github.com/modelplaneai/modelplane/pull/717), [readiness fix](https://github.com/modelplaneai/modelplane/pull/570)). |
| Cold-start latency | [GPU checkpoint restore](case-studies/gpu-cold-start.md): measured 110s cold readiness versus 21/21/22s restored on one L4, then proposed a compatibility-aware lifecycle with bounded TLA+ checks. |
| Capacity and cost | [Serving capacity](case-studies/serving-capacity.md): held application-shaped workload and service criteria fixed; a 32-GPU configuration sustained twenty replay sessions at roughly the baseline cost per passing session-hour. |
| Reliable agents | [Build-security evaluation](case-studies/build-security-agent.md): designed deterministic artifact checks and isolated harness/serving faults from model errors. [Open Harness Bench](case-studies/open-harness-bench.md): paired experiments found a context–action-filter interaction and a negative result for reviewer handoff. |
| System correctness | [Formal verification](case-studies/formal-verification.md): bounded TLA+ checks for compatibility-aware recovery and revision-bound settlement, with guard-removal counterexamples. |
| Production AI products | [Tako](case-studies/tako.md): built the real-time search API, semantic retrieval, JIT warehouse analysis and proactive agent. Search had a sub-second p90 and 99.9% uptime SLA; the product served 10M+ queries at peak. |
| Evaluation and observability | [ATIF-evals](case-studies/atif-evals.md) and [ATIF Analytics + Visuals](case-studies/atif-analytics.md): released normalized trace, calibration and aggregate visualization tooling with a live privacy-bounded deployment. |
| Engineering leadership | [VMware](case-studies/vmware-leadership.md): one of the first core developers of VMware Kubernetes (Project Pacific); later grew AI Labs from 15 to 25 engineers. |

[Technical evidence index](Evidence.md) maps these claims to source artifacts, experiment boundaries and verification instructions. [Full project chronology](Timeline.md) separates independent research from employer work and publication dates.

## Full case-study archive

### Inference, serving and model selection

| Work | Engineering detail |
|---|---|
| [Modelplane](case-studies/modelplane.md) | [API, reconciliation, routing, code and design PRs](engineering/modelplane.md) |
| [Self-hosted inference](case-studies/self-hosted-inference.md) | [Experimental boundaries](engineering/self-hosted-inference.md) |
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
| [ATIF Analytics and Visuals](case-studies/atif-analytics.md) | [Aggregation and visualization contracts](engineering/atif-analytics.md) · [Live collaboration atlas](https://dramdass.com/chat-analytics/) |
| [Authorization-aware retrieval (2023)](case-studies/rbac-retrieval.md) | [Metadata-filtered Chroma prototype](https://github.com/dramdass/langchain-rbac-ask-the-doc) |
| [AgentFleet](case-studies/agentfleet.md) | [Competing implementations and decision trails](engineering/agentfleet.md) |

### Independent research and prior engineering

| Work | Engineering detail |
|---|---|
| [VMware engineering leadership](case-studies/vmware-leadership.md) | [Program chronology and public work](engineering/vmware-leadership.md) |
| [Project Trinidad (eBPF and anomaly detection)](case-studies/project-trinidad.md) | [Telemetry and ML system boundaries](engineering/project-trinidad.md) |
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
