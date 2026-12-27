# Dennis Ramdass | AI systems engineering

Principal AI Engineer at Upbound and Modelplane maintainer. I build and evaluate inference systems, agents and structured-data applications. Previously founding engineer at Tako and Director of Engineering at VMware AI Labs.

[Website](https://dramdass.com) · [Résumé (Markdown)](hiring/Dennis-Ramdass-Resume.md) · [Résumé (PDF)](hiring/Dennis-Ramdass-Resume.pdf) · [Writing](Writing.md) · [Career timeline](Timeline.md)

<a name="start-here"></a>
## Selected engineering work

Product engineering and historical engineering leadership.

### Modelplane · inference fleet control plane

Changing GPU allocation on a serving model exposed an immutable resource-claim template: new pods could remain Pending while the desired specification changed. As a core maintainer, I fixed the claim identity using a specification hash and distinguished ready replicas serving traffic from readiness of the current generation. The merged changes support rollout and correct readiness reporting without treating old pods as proof of convergence. I also designed and measured inference serving configurations.

[Case study](case-studies/modelplane.md) · [Engineering decisions and merged code](engineering/modelplane.md) · [Claim-template fix](https://github.com/modelplaneai/modelplane/pull/717) · [Readiness fix](https://github.com/modelplaneai/modelplane/pull/570)

### Tako · real-time search and data agents

A customer's one-second proxy cutoff meant a late response could be indistinguishable from failure. As founding engineer, I optimized the LLM request path for sub-second p90 search with a 99.9% uptime SLA. I then built a semantic search agent using an OpenSearch knowledge graph and classifiers, a warehouse-backed analyst that generated and executed code, and an always-on proactive agent. The product served 10M+ queries at peak across two integrations; the original traces and aggregation interval are not public.

[Case study](case-studies/tako.md) · [Engineering breakdown](engineering/tako.md) · [Public search API](https://docs.tako.com/api-reference/search-v3)

### VMware · Kubernetes platform and engineering leadership

I was one of the first core developers of VMware’s Kubernetes platform (Project Pacific), building Go controllers and APIs around native vSphere Kubernetes lifecycle. I then led VM Service and GPU enablement work. At xLabs I built the eBPF sensor for Project Trinidad, an incubation project for microservice telemetry and anomaly detection. As Director of Engineering at AI Labs, I grew the team from 15 to 25 engineers and led research-to-product programs. The early platform engineering and later management responsibilities were distinct.

[Career and engineering case study](case-studies/vmware-leadership.md) · [Program chronology](engineering/vmware-leadership.md) · [Project Trinidad](case-studies/project-trinidad.md) · [Public Project Pacific announcement](https://blogs.vmware.com/tanzu/project-pacific-kubernetes-to-the-core/)

## Published measurements and research

- [GPU checkpoint restore](case-studies/gpu-cold-start.md): one L4 experiment, 110s cold readiness vs 21/21/22s restored; integration is a proposal, not a deployed fleet feature.
- [Serving capacity](case-studies/serving-capacity.md): 20 simultaneous replay sessions at roughly baseline GPU cost per passing session-hour; not live onboarding.
- [Build-security agent evaluation](case-studies/build-security-agent.md): deterministic local artifact checks and attribution of infrastructure failures; remote side effects were not tested.
- [New-model deployment](case-studies/new-models.md), [speech inference](case-studies/speech-pipeline.md), [decision models](case-studies/decision-models.md) and [PickLLM](case-studies/pickllm.md): published experiments and research, distinct from sustained production operation.

## Released independent tools

**ATIF: use agent traces to improve evaluation, not just count messages.** [ATIF-evals](case-studies/atif-evals.md) audits whether an agent's claim of completion agrees with a recorded verifier outcome, and calibrates failure checks against labels. [ATIF Analytics and Visuals](case-studies/atif-analytics.md) helps identify which recorded interventions and actions deserve review without publishing raw sessions.

[Measured public completion audit](https://github.com/dramdass/atif-evals/blob/c037660b3e0cf525b0cbbe7a9a914dd751fcb8b8/examples/tb2-audit/results/terminus2-glm5-public-replay.md) · [Run the API-free labeled example](engineering/atif-evals.md#run-the-public-example) · [Audit your Harbor job](engineering/atif-evals.md#audit-a-real-harbor-job) · [Review your own logs locally](engineering/atif-analytics.md#apply-the-tools-to-your-own-work) · [Live atlas](https://dramdass.com/labs/chat-analytics/)

**formal-plan: stress-test an AI agent's plan before it edits files.** [formal-plan](case-studies/formal-plan.md) adds a plain-English requirement gate to Plan Mode backed by a zero-dependency finite-state counterexample checker, an optional TLA+ / TLC concurrency gatekeeper, and a bare-core Lean 4 kernel auditor (25 red-team tests). Saved isolated Claude Code runs export ATIF-v1.8 trajectories joined with external fault receipts (`4/4` vs `2/4` hidden faults on Sonnet; `1/4` vs `1/4` negative control on Haiku showing model-to-code limits).

[Case study](case-studies/formal-plan.md) · [Engineering notes and reproduction](engineering/formal-plan.md#reproduce-locally) · [Public repository](https://github.com/dramdass/formal-plan)

## Experimental and exploratory work

- [Open Harness Bench](case-studies/open-harness-bench.md): experimental paired benchmark and replay harness. The latest public fixture qualification passed 515/539 task IDs and quarantined 24 incompatible references without editing their checks. Synthetic paired results remain separate from that fixture audit. It is not a production service or a private capability benchmark. [Reproduce the qualification](engineering/open-harness-bench.md#second-hardening-pass-qualify-canonical-references) · [Fails closed on inconsistent checker receipts](engineering/open-harness-bench.md#receipt-consistency-hardening).
- [FPL Bench](https://github.com/dramdass/fpl-bench/tree/v0.1.6) and [FPL Gym](https://github.com/dramdass/fpl-gym/tree/v0.1.5): synthetic decision benchmark and contextual interaction protocol. A separate [historical metadata audit](https://github.com/dramdass/fpl-bench/blob/20232c9804bc4c11597bb053e7864fb4dcdcfb11/examples/historical-audit/aggregate-report.json) found zero eligible official FPL scoring cases; a [related clean-sheet proxy](https://github.com/dramdass/fpl-bench/blob/20232c9804bc4c11597bb053e7864fb4dcdcfb11/examples/feedback-transfer/promotion-gate-report.json) rejected policy promotion. No official FPL performance claim.
- [Formal verification](case-studies/formal-verification.md) and [OutcomeRouter](case-studies/agent-evals.md): bounded models, counterexamples and independent acceptance experiments; implementation and deployment guarantees are separate.
- [World models](case-studies/world-models.md), [BioBrain](case-studies/biobrain.md), [AgentFleet](case-studies/agentfleet.md), [authorization-aware retrieval](case-studies/rbac-retrieval.md) and [model-release review](case-studies/model-release-review.md): research directions, prototypes or draft designs.

[Run ten local engineering replays](demos/engineering-replays/README.md) to explore project decisions and discrete published measurements. Each card separates toy behavior from historical evidence. [Live versions](https://dramdass.com/labs/engineering-replays/).

The [technical evidence index](Evidence.md) explains what each source establishes and what it does not. The [chronology](Timeline.md) separates employer work, independent research and publication dates.

<a name="case-studies"></a>
## Full case-study archive

Browse by technical subject. Each entry identifies its evidence scope; experimental work and historical product engineering are not equivalent.

### Inference, serving and model selection

| Work | Evidence scope | Engineering detail |
|---|---|---|
| [Modelplane](case-studies/modelplane.md) | Released control plane; designs distinguished | [API, reconciliation, routing, code and design PRs](engineering/modelplane.md) |
| [Self-hosted inference](case-studies/self-hosted-inference.md) | Published program synthesis | [Experimental boundaries](engineering/self-hosted-inference.md) |
| [Capacity study](case-studies/serving-capacity.md) | Published replay experiment | [Workload and decision table](engineering/serving-capacity.md) |
| [Formal verification](case-studies/formal-verification.md) | Bounded models | [Checkpoint lifecycle](engineering/gpu-cold-start.md#modelplane-integration-design-and-formal-verification) · [Settlement contracts](engineering/agent-evals.md) |
| [GPU checkpoint restore](case-studies/gpu-cold-start.md) | Measured experiment; proposed integration | [Experiments and formal lifecycle proposal](engineering/gpu-cold-start.md) |
| [Deploying Muse and Ergo](case-studies/new-models.md) | Published benchmark | [Manifest and comparative benchmarks](engineering/new-models.md) |
| [Speech inference](case-studies/speech-pipeline.md) | Published deployment and demo | [Routing, validation and throughput](engineering/speech-pipeline.md) |
| [Decision models](case-studies/decision-models.md) | Published experiment | [Classification, error analysis and economics](engineering/decision-models.md) |
| [PickLLM](case-studies/pickllm.md) | Published research | [Model routing research methodology](engineering/pickllm.md) |

### Agents, evaluation and data

| Work | Evidence scope | Engineering detail |
|---|---|---|
| [Build-security agent](case-studies/build-security-agent.md) | Published local evaluation | [Artifact checks and failure attribution](engineering/build-security-agent.md) |
| [Tako](case-studies/tako.md) | Historical product engineering | [Product and measurement boundaries](engineering/tako.md) |
| [Natural-language search API](case-studies/tako-search-api.md) | Historical production API | [Deadline and response contract](engineering/tako-search-api.md) |
| [Semantic search agent](case-studies/tako-search-agent.md) | Historical product engineering | [Graph and evaluation boundaries](engineering/tako-search-agent.md) |
| [Business analyst agent](case-studies/tako-business-analyst.md) | Historical product engineering | [Warehouse computation](engineering/tako-business-analyst.md) |
| [Proactive intelligence](case-studies/tako-proactive-agent.md) | Historical product engineering | [Historical scope and constraints](engineering/tako-proactive-agent.md) |
| [OutcomeRouter](case-studies/agent-evals.md) | Independent experiments | [Independent acceptance, cost per pass and settlement](engineering/agent-evals.md) |
| [Open Harness Bench](case-studies/open-harness-bench.md) | Experimental benchmark | [Paired harness-layer experiments and replay commands](engineering/open-harness-bench.md) |
| [ATIF-evals](case-studies/atif-evals.md) | Released independent tools | [Trace conversion and calibration](engineering/atif-evals.md) |
| [ATIF Analytics and Visuals](case-studies/atif-analytics.md) | Released independent tools | [Aggregation and visualization contracts](engineering/atif-analytics.md) · [Live collaboration atlas](https://dramdass.com/labs/chat-analytics/) |
| [formal-plan](case-studies/formal-plan.md) | Released independent tools | [Plan Mode verification, Lean 4 auditor and ATIF receipts](engineering/formal-plan.md) |
| [Authorization-aware retrieval (2023)](case-studies/rbac-retrieval.md) | Prototype | [Metadata-filtered Chroma prototype](https://github.com/dramdass/langchain-rbac-ask-the-doc) |
| [AgentFleet](case-studies/agentfleet.md) | Prototype | [Competing implementations and decision trails](engineering/agentfleet.md) |

### Independent research and prior engineering

| Work | Evidence scope | Engineering detail |
|---|---|---|
| [VMware engineering leadership](case-studies/vmware-leadership.md) | Historical platform and leadership | [Program chronology and public work](engineering/vmware-leadership.md) |
| [Project Trinidad (eBPF and anomaly detection)](case-studies/project-trinidad.md) | Incubation and published research | [Telemetry and ML system boundaries](engineering/project-trinidad.md) |
| [Model adaptation and RAG](case-studies/model-adaptation.md) | Historical program (research and prototypes) | [VMware program scope](engineering/model-adaptation.md) |
| [BioBrain](case-studies/biobrain.md) | Research prototype | [Symbolic active inference architecture](engineering/biobrain.md) |
| [World-model research](case-studies/world-models.md) | Exploratory research | [Research question and limits](engineering/world-models.md) |
| [Model-release review](case-studies/model-release-review.md) | Draft RFC | [Draft RFC](engineering/model-release-review.md) |
| [Bracket Computing](case-studies/secure-cloud.md) | Historical product engineering | [Cloud threat-defense architecture](engineering/secure-cloud.md) |
| [MIT and NetApp](case-studies/bayesian-diagnosis.md) | Historical engineering and thesis research | [Bayesian diagnosis and storage infrastructure](engineering/bayesian-diagnosis.md) |

[Diagram gallery](diagrams/README.md) · [Publications and talks](Writing.md) · [Cover letter (Markdown)](hiring/Dennis-Ramdass-Cover-Letter.md) · [Cover letter (PDF)](hiring/Dennis-Ramdass-Cover-Letter.pdf)

Case studies distinguish published experiments, historical work and proposals. Diagrams label illustrative architecture.

## Other public personal experiments

- [Hacker News For You](https://github.com/dramdass/hackernews-for-you) (2025): design for semantic story retrieval, memory and graph recommendations. Proposed, not implemented.
- [Facts-only](https://github.com/dramdass/facts-only) (2023): expert-classified evidence and a fact-checking chatbot experiment.
