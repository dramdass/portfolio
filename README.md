# Dennis Ramdass | AI infrastructure & engineering

I'm a Principal AI Engineer at Upbound and an independent AI consultant. I build production AI systems and evaluate how well they work: inference, model and agent routing, real-time search, structured-data analysis and reliability. Before Tako and Upbound I led multidisciplinary engineering at VMware AI Labs.

[Website](https://dramdass.com) · [Résumé (PDF)](hiring/Dennis-Ramdass-Resume.pdf) · [Résumé (Markdown)](hiring/Dennis-Ramdass-Resume.md) · [Selected writing](Writing.md) · [Career & project timeline](Timeline.md)

[Architecture diagram gallery](diagrams/README.md) · 24 evidence-scoped diagrams, with editable sources.

## Start here

These are the strongest documented examples of my work. Each pairs a concise case with a deeper engineering note and links to original sources.

| Case study | Evidence or decision | Deep dive |
|---|---|---|
| [Project Champagne: capacity](case-studies/serving-capacity.md) | 32 GPUs, 20 replay sessions within service targets; cost per session rather than tokens | [Engineering](engineering/serving-capacity.md) |
| [Build-security agent evaluation](case-studies/build-security-agent.md) | Deterministic artifact checks; identified model, infrastructure and grader defects | [Engineering](engineering/build-security-agent.md) |
| [Modelplane fleet API](case-studies/modelplane.md) | Open-source control plane; stable workload contract without per-engine schemas | [Engineering](engineering/modelplane.md) |
| [Tako: search to proactive intelligence](case-studies/tako.md) | Sub-second p90 API, 99.9% uptime SLA; 10M+ product queries at peak | [Four systems](engineering/tako.md) |
| [Decision models](case-studies/decision-models.md) | 97.7% vs 98.0% sampled spam accuracy; 96% lower estimated cost, with important caveats | [Engineering](engineering/decision-models.md) |
| [Engineering leadership at VMware](case-studies/vmware-leadership.md) | Grew team 15 to 25; incubation, platform delivery, GenAI applications | [Program notes](engineering/vmware-leadership.md) |

## Inference experiments and model routing

- [Project Champagne overview](case-studies/project-champagne.md) · [Method](engineering/project-champagne.md)
- [Checkpoint restore: 110s → 21s on an L4](case-studies/gpu-cold-start.md) · [Engineering](engineering/gpu-cold-start.md)
- [Muse and Ergo on Spot B300s; real vs simulated decoding](case-studies/new-models.md) · [Engineering](engineering/new-models.md)
- [Speech model deployment and validation](case-studies/speech-pipeline.md) · [Engineering](engineering/speech-pipeline.md)
- [PickLLM research: reinforcement-learning model routing](case-studies/pickllm.md) · [Engineering](engineering/pickllm.md)

## Tako: four system stages

- [Sub-second search API](case-studies/tako-search-api.md) · [Engineering](engineering/tako-search-api.md)
- [Semantic search with graph and classifiers](case-studies/tako-search-agent.md) · [Engineering](engineering/tako-search-agent.md)
- [Warehouse-backed business analyst agent](case-studies/tako-business-analyst.md) · [Engineering](engineering/tako-business-analyst.md)
- [Always-on proactive agent](case-studies/tako-proactive-agent.md) · [Scope note](engineering/tako-proactive-agent.md)

## Open-source agent research and evaluation tooling

- [ATIF-evals: traces to calibrated benchmarks](case-studies/atif-evals.md) · [Engineering](engineering/atif-evals.md)
- [AgentFleet: parallel engineering tournaments](case-studies/agentfleet.md) · [Engineering](engineering/agentfleet.md)
- [BioBrain: symbolic active inference](case-studies/biobrain.md) · [Engineering](engineering/biobrain.md)
- [Model-release review RFC](case-studies/model-release-review.md) · [Engineering](engineering/model-release-review.md)

## Independent research and prior engineering

- [OutcomeRouter / Open Harness Bench](case-studies/agent-evals.md) · [Open artifacts](engineering/agent-evals.md)
- [Ongoing world-model research](case-studies/world-models.md) · [Research note](engineering/world-models.md) (unpublished, no performance claim)
- [Fine-tuned code models and model adaptation at VMware](case-studies/model-adaptation.md) · [Program scope](engineering/model-adaptation.md)
- [Bracket Computing: hypervisor-layer threat defense](case-studies/secure-cloud.md) · [Engineering](engineering/secure-cloud.md)
- [MIT/NetApp: Bayesian diagnosis and storage infrastructure](case-studies/bayesian-diagnosis.md) · [Research and patents](engineering/bayesian-diagnosis.md)

## Hiring and consulting

- [Résumé Markdown](hiring/Dennis-Ramdass-Resume.md) · [PDF](hiring/Dennis-Ramdass-Resume.pdf)
- [Cover letter Markdown](hiring/Dennis-Ramdass-Cover-Letter.md) · [PDF](hiring/Dennis-Ramdass-Cover-Letter.pdf)
- [Technical writing and conference material](Writing.md)

Published research and engineering articles supply experimental evidence. Career-era project notes are based on my work and clearly distinguish public evidence from historical details not released. Customer names are anonymized. Costs and performance figures apply to their described setup and measurement, not arbitrary production workloads.
