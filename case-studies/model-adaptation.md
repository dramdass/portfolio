# Fine-tuning, retrieval and model adaptation

**Context:** VMware AI Labs · 2022–24

**My role:** Director of Engineering; technical oversight and architecture

Led applied generative-AI exploration across internal coding assistants, retrieval and enterprise serving.

**Build vs. adapt** — the architecture decision.

## The problem

An enterprise team has proprietary information, specific tasks and a reliability bar. It is not obvious when to use a general model, retrieval, task-specific adaptation or a conventional system.

## What we worked on

As director in VMware AI Labs I led generative-AI application exploration, including retrieval-augmented LLM applications for Private AI and internal coding assistants using fine-tuned code models. Our broader experiments included GPU and serving infrastructure and tooling for model development. My role included technical direction, architecture, hiring and project delivery; implementation was shared across the team.

## Decision framework

Start with a reproducible baseline. Separate the ability to retrieve current facts from the ability to perform a task. Compare prompting, retrieval and parameter-efficient tuning on held-out work under the same acceptance checks; account for data rights, review effort, latency and ongoing maintenance. A trained checkpoint is not the measure of success.

## Status

This is a historical team-work overview. I am not reporting private model checkpoints, datasets or unverified training metrics. A future deep dive could use a public, reproducible adaptation experiment.

## Evidence & references

- [VMware career context](/resume/)
