# Fine-tuning, retrieval and model adaptation — Engineering document

**Context:** VMware AI Labs · Mar 2022–Jul 2024 (director tenure)

**My role:** Director of Engineering; technical oversight and architecture

## Architecture diagram

![Model adaptation | behavior and knowledge](../diagrams/model-adaptation.svg)

*The VMware program included RAG and fine-tuned coding models. The illustrated evaluation and combination are a framework, not a claim about the training pipeline, model sizes or historical metrics.* [Diagram source](../diagrams/model-adaptation.dot).

## Program scope

| Delivered area | Role |
|---|---|
| Fine-tuned code models for internal coding assistants | Technical program leadership |
| RAG applications for VMware Private AI | Architecture and application direction |
| Serving infrastructure and tooling | Cross-team technical strategy |

A model adaptation dossier would be incomplete without base model and version; training data provenance; train/eval splits; optimizer/training configuration; prompt/RAG baseline; held-out task score; inference cost; and deployment evidence. These details are not established in the public record available here.

I separate program outcomes (what the team worked on and my leadership) from scientific outcomes (measured lift or reproducibility of model adaptation). I won't claim PEFT, specific hyperparameters or a successful numerical comparison unless I can point to the actual experiment.

## Sources and related work

- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Related leadership case](vmware-leadership.md)
- [Case study](../case-studies/model-adaptation.md)
