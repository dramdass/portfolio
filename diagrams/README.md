# Architecture diagrams

Each figure marks whether it documents a published system, a historical architecture sketch, or an illustrative research framework. Source evidence is in the linked case study and engineering note.

Stone and white boxes show inputs and components. Terracotta and ochre borders mark checks, gates, and policy layers. Teal marks outputs and measured results.

All 35 SVGs render deterministically from JSON specs in [specs/](specs/) via [scripts/render_diagrams.py](../scripts/render_diagrams.py), spanning swimlane schematics, layered stacks, latency waterfalls, curved control loops, Gantt timelines, XY Pareto plots, log-cost charts, and interaction heatmaps.

| Diagram | Evidence scope | Engineering note | Spec |
|---|---|---|---|
| [Modelplane fleet and workload API](modelplane.svg) | Published API architecture · July 2026 | [Engineering](../engineering/modelplane.md) | [JSON](specs/modelplane.json) |
| [Self-hosted inference feedback loop](self-hosted-inference.svg) | Published project synthesis · September to November 2026 | [Engineering](../engineering/self-hosted-inference.md) | [JSON](specs/self-hosted-inference.json) |
| [Build-security independent acceptance](build-security-agent.svg) | Published experiment · October 2026 | [Engineering](../engineering/build-security-agent.md) | [JSON](specs/build-security-agent.json) |
| [Serving capacity replay and acceptance](serving-capacity.svg) | Published experiment · October 2026 | [Engineering](../engineering/serving-capacity.md) | [JSON](specs/serving-capacity.json) |
| [Decision model signal and policy split](decision-models.svg) | Published experiment · December 2026 | [Engineering](../engineering/decision-models.md) | [JSON](specs/decision-models.json) |
| [Inference readiness checkpoint and restore](gpu-cold-start.svg) | Published experiment · December 2026 | [Engineering](../engineering/gpu-cold-start.md) | [JSON](specs/gpu-cold-start.json) |
| [Day-zero inference measurement paths](new-models.svg) | Published experiment · December 2026 | [Engineering](../engineering/new-models.md) | [JSON](specs/new-models.json) |
| [Speech inference routing and extraction](speech-pipeline.svg) | Published experiment · December 2026 | [Engineering](../engineering/speech-pipeline.md) | [JSON](specs/speech-pipeline.json) |
| [PickLLM selection policy](pickllm.svg) | Published research · 2024 preprint / 2025 workshop | [Engineering](../engineering/pickllm.md) | [JSON](specs/pickllm.json) |
| [Tako four successive product capabilities](tako.svg) | Historical summary · July 2024 to January 2026 | [Engineering](../engineering/tako.md) | [JSON](specs/tako.json) |
| [Real-time search request path under deadline](tako-search-api.svg) | Historical architecture sketch · stage timings undisclosed | [Engineering](../engineering/tako-search-api.md) | [JSON](specs/tako-search-api.json) |
| [Semantic search classification and graph retrieval](tako-search-agent.svg) | Historical architecture sketch · internal interfaces undisclosed | [Engineering](../engineering/tako-search-agent.md) | [JSON](specs/tako-search-agent.json) |
| [Analyst agent just-in-time computation](tako-business-analyst.svg) | Historical architecture sketch · exact execution stack undisclosed | [Engineering](../engineering/tako-business-analyst.md) | [JSON](specs/tako-business-analyst.json) |
| [Always-on intelligence act or withhold](tako-proactive-agent.svg) | Illustrative design · historical architecture unpublished | [Engineering](../engineering/tako-proactive-agent.md) | [JSON](specs/tako-proactive-agent.json) |
| [VMware platform to portfolio progression](vmware-leadership.svg) | Career chronology · 2018 to 2024 | [Engineering](../engineering/vmware-leadership.md) | [JSON](specs/vmware-leadership.json) |
| [Project Trinidad telemetry and learning](project-trinidad.svg) | Public patent and research synthesis · 2022 to 2023 | [Engineering](../engineering/project-trinidad.md) | [JSON](specs/project-trinidad.json) |
| [Model adaptation behavior and knowledge](model-adaptation.svg) | Conceptual architecture · VMware program scope | [Engineering](../engineering/model-adaptation.md) | [JSON](specs/model-adaptation.json) |
| [Bracket Computing guest and hypervisor boundary](secure-cloud.svg) | Conceptual topology from public patent · 2014 to 2018 | [Engineering](../engineering/secure-cloud.md) | [JSON](specs/secure-cloud.json) |
| [Bayesian diagnosis expertise and evidence](bayesian-diagnosis.svg) | Thesis methodology · MIT 2009 | [Engineering](../engineering/bayesian-diagnosis.md) | [JSON](specs/bayesian-diagnosis.json) |
| [OutcomeRouter independent acceptance boundary](agent-evals.svg) | Public code and formal model · 2026 | [Engineering](../engineering/agent-evals.md) | [JSON](specs/agent-evals.json) |
| [Open Harness Bench fixed-case comparison](open-harness-bench.svg) | Public benchmark (integrated into main Dec 2026) · November 2026 | [Engineering](../engineering/open-harness-bench.md) | [JSON](specs/open-harness-bench.json) |
| [World-model research information versus action](world-models.svg) | Research question · 2026 · illustrative, unpublished | [Engineering](../engineering/world-models.md) | [JSON](specs/world-models.json) |
| [ATIF-evals trace to calibrated benchmark](atif-evals.svg) | Public code · December 2026 | [Engineering](../engineering/atif-evals.md) | [JSON](specs/atif-evals.json) |
| [ATIF Analytics local-to-public boundary](atif-analytics.svg) | Released pipeline · December 2026 | [Engineering](../engineering/atif-analytics.md) | [JSON](specs/atif-analytics.json) |
| [AgentFleet parallel branch tournament](agentfleet.svg) | Public prototype · December 2025 | [Engineering](../engineering/agentfleet.md) | [JSON](specs/agentfleet.json) |
| [BioBrain commit-and-monitor agent](biobrain.svg) | Public v0.2 architecture · June 2026 | [Engineering](../engineering/biobrain.md) | [JSON](specs/biobrain.json) |
| [Release review claims, evidence, and affected people](model-release-review.svg) | Draft RFC · November 2026 · conceptual | [Engineering](../engineering/model-release-review.md) | [JSON](specs/model-release-review.json) |

## Experiment charts

- [Capacity at service targets](capacity-results.svg) ([JSON](specs/capacity-results.json)): passing session counts and GPU economics with limiting bottlenecks across serving recipes.
- [Cold launch vs checkpoint restoration](cold-start-results.svg) ([JSON](specs/cold-start-results.json)): cold readiness breakdown against three checkpoint restore runs.
- [Decision-model accuracy and cost](decision-results.svg) ([JSON](specs/decision-results.json)): two-panel accuracy versus log-cost scatter across UCI SMS spam and Civil Comments toxicity.
- [Muse and Ergo Pareto frontier](muse-pareto-results.svg) ([JSON](specs/muse-pareto-results.json)): B300 AgentX throughput versus p90 interactivity comparing simulated speculative decoding against real decoding.
- [Speech throughput versus latency](speech-throughput-results.svg) ([JSON](specs/speech-throughput-results.json)): direct-GPU scaling curve for Cohere Transcribe 2 across 1 to 256 requests in flight on one L40S.
- [Speech cost per audio hour](speech-cost-results.svg) ([JSON](specs/speech-cost-results.json)): log-scale unit cost comparing one self-hosted L40S against hosted transcription APIs.
- [Build-security stages and timeout replay](build-security-results.svg) ([JSON](specs/build-security-results.json)): local remediation stage passes paired with 60-second versus 30-minute gateway idle replay.
- [Open Harness Bench interaction heatmap](harness-interaction-results.svg) ([JSON](specs/harness-interaction-results.json)): 2×2 context-and-filter interaction matrix alongside the 18-episode upgrade comparison.
