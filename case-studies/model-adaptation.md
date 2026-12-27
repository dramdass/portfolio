# Fine-tuning, retrieval and model adaptation

**Context:** VMware AI Labs · Mar 2022–Jul 2024 (director tenure)

**My role:** Director of Engineering; technical oversight and architecture

During my VMware AI Labs director tenure, I led work on generative-AI applications: RAG for Private AI, internal coding assistants using fine-tuned code models, enterprise serving, and model development infrastructure. My role involved architecture, prioritization, hiring and program execution, with team implementation.

The hard product decision was which behavior to adapt, and which knowledge should remain in a separately managed retrieval layer. Fine-tuning a model, however technically successful, cannot by itself prove that a deployed assistant improves engineering work. My subsequent work in evals and inference tackles the same quality-and-cost question more explicitly.

I led the fine-tuning and RAG program. The training data, checkpoint, recipe and measured lift are unpublished.

## Decide what belongs in weights and what belongs in retrieval

An enterprise coding assistant needs both adaptable behavior and current repository-specific knowledge. Fine-tuning can address learned behavior, while retrieval supplies changing documentation and source context. The two require distinct evaluation: did the retrieval produce an applicable reference, did the generated patch solve the task, and what serving resources were required? A held-out task suite should not include solutions used for training.

## Architecture

![Model adaptation | behavior and knowledge](../diagrams/model-adaptation.svg)

*The VMware program included RAG and fine-tuned coding models. The illustrated evaluation and combination are a framework, not a claim about the training pipeline, model sizes or historical metrics.* [Diagram spec](../diagrams/specs/model-adaptation.json).

## Sources

- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Related leadership case](vmware-leadership.md)
- [Engineering notes](../engineering/model-adaptation.md)
