# Fine-tuning, retrieval and model adaptation

**Context:** VMware AI Labs · Mar 2022–Jul 2024 (director tenure)

**My role:** Director of Engineering; technical oversight and architecture

During my VMware AI Labs director tenure, I led work on generative-AI applications: RAG for Private AI, internal coding assistants using fine-tuned code models, enterprise serving, and model development infrastructure. My role involved architecture, prioritization, hiring and program execution, with team implementation.

The hard product decision was which behavior to adapt, and which knowledge should remain in a separately managed retrieval layer. Fine-tuning a model, however technically successful, cannot by itself prove that a deployed assistant improves engineering work. My subsequent work in evals and inference tackles the same quality-and-cost question more explicitly.

The historical fine-tuning work is accurately represented here as a program I led. I have not provided a cleared model checkpoint, dataset, training recipe, adaptation method or quantitative model-lift evidence. Until those exist this is a leadership and technical direction case, not an experimental training report.

## Architecture and evidence

![Model adaptation | behavior and knowledge](../diagrams/model-adaptation.svg)

*The VMware program included RAG and fine-tuned coding models. The illustrated evaluation and combination are a framework, not a claim about the training pipeline, model sizes or historical metrics.* [Diagram source](../diagrams/model-adaptation.dot).


## Sources and related work

- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Related leadership case](vmware-leadership.md)
- [Engineering deep dive](../engineering/model-adaptation.md)
