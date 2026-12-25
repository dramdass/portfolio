# Dennis Ramdass | AI systems engineering

Principal AI Engineer at Upbound and Modelplane maintainer. I build and evaluate inference systems, agents and structured-data applications. Previously founding engineer at Tako and Director of Engineering at VMware AI Labs.

[Website](https://dramdass.com) · [Résumé (Markdown)](hiring/Dennis-Ramdass-Resume.md) · [Résumé (PDF)](hiring/Dennis-Ramdass-Resume.pdf) · [Writing](Writing.md) · [Career timeline](Timeline.md)

<a name="start-here"></a>
## Selected engineering work

### Modelplane · inference fleet control plane

Changing GPU allocation on a serving model exposed an immutable resource-claim template: new pods could remain Pending while the desired specification changed. As a core maintainer, I fixed the claim identity using a specification hash and distinguished ready replicas serving traffic from readiness of the current generation. The merged changes support rollout and correct readiness reporting without treating old pods as proof of convergence. I also designed and measured inference serving configurations.

[Case study](case-studies/modelplane.md) · [Engineering decisions and merged code](engineering/modelplane.md) · [Claim-template fix](https://github.com/modelplaneai/modelplane/pull/717) · [Readiness fix](https://github.com/modelplaneai/modelplane/pull/570)

### Tako · real-time search and data agents

A customer's one-second proxy cutoff meant a late response could be indistinguishable from failure. As founding engineer, I optimized the LLM request path for sub-second p90 search with a 99.9% uptime SLA. I then built a semantic search agent using an OpenSearch knowledge graph and classifiers, a warehouse-backed analyst that generated and executed code, and an always-on proactive agent. The product served 10M+ queries at peak across two integrations; the original traces and aggregation interval are not public.

[Case study](case-studies/tako.md) · [Engineering breakdown](engineering/tako.md) · [Public search API](https://docs.tako.com/api-reference/search-v3)

### Open Harness Bench · evaluating the system, not just the model

Changing the model, instructions, tools and reviewers together makes performance differences hard to explain. I built paired experiments on fixed cases with independent acceptance checks. In a public experimental branch, resetting history or filtering actions alone each yielded 0/32 passes for Qwen3-4B; together they yielded 32/32. A separate model-upgrade experiment recovered from 6/18 to 18/18 with a state-aware repair. A reviewer handoff experiment also produced a negative result. These are bounded synthetic experiments rather than deployed service performance.

[Case study](case-studies/open-harness-bench.md) · [Engineering note and reproducible commands](engineering/open-harness-bench.md) · [Pinned public experimental branch](https://github.com/OutcomeRouter/open/tree/b1554fa24dac5964b68f812680cdeff428e57ba2/benchmarks/open-harness-bench)

## Further evidence

- **Inference:** [GPU restore](case-studies/gpu-cold-start.md), 110s cold readiness vs 21/21/22s restored on one L4; [capacity](case-studies/serving-capacity.md), twenty simultaneous replay sessions at roughly baseline GPU cost per passing session-hour.
- **Evaluation and verification:** [Build-security agent](case-studies/build-security-agent.md), artifact-based grading and infrastructure fault attribution; [formal verification](case-studies/formal-verification.md), bounded TLA+ checks and guard-removal counterexamples; [ATIF tools](case-studies/atif-analytics.md), released trace and aggregate analytics stack.
- **Systems and leadership:** one of the first core developers of [VMware Kubernetes](case-studies/vmware-leadership.md), later grew AI Labs from 15 to 25 engineers; built [Project Trinidad's eBPF telemetry sensor](case-studies/project-trinidad.md).

The [technical evidence index](Evidence.md) explains what each source establishes and what it does not. The [chronology](Timeline.md) separates employer work, independent research and publication dates.

<a name="case-studies"></a>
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
