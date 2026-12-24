# Fine-tuning, retrieval and model adaptation — Engineering document

**Context:** VMware AI Labs · 2022–24

**My role:** Director of Engineering; technical oversight and architecture

Historical VMware AI Labs experience and proposed reproducible documentation framework. No private models, data, training logs or invented results.

## System boundary and architecture

Conceptual flow:

1. Task & approved data
2. Prompt/RAG baseline
3. Candidate adaptation
4. Frozen evaluation suite
5. Cost/quality/deploy decision

## Design choices and trade-offs

- Separate knowledge acquisition from behavioral adaptation. Retrieval can supply documents that change frequently; fine-tuning can target recurring task behavior and format; a larger general model may outperform both.
- Use a simple prompt and RAG baseline with source citations before adding a training pipeline. For parameter-efficient tuning, version the base model, dataset, splits, objective, adapter and checkpoint.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Historical scope | Private AI RAG applications / internal coding assistants | Director-level technical direction and architecture |
| Fine-tuning | Fine-tuned code LLM assistants | Resume documents program; no verified public training recipe or numeric result |
| Proposed study | Prompt vs retrieval vs PEFT | Use fixed held-out tasks and same serving budget; not yet measured here |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Review data rights and decontaminate examples against the held-out suite. Keep source lineage and avoid leaking proprietary or personal text into checkpoints.
- Score task completion, factual grounding, format adherence, calibration and robustness along with inference latency, memory and serving cost. Compare to equal baseline budgets.
- Track training compute, preprocessing costs, data version, evaluation errors and rollback procedures; use a held-out evaluation after selection. Publish only a reproducible experiment with approved data.

## Limitations and failure modes

The historical program involved fine-tuned code models, but private checkpoints and numerical outcomes are not available for publication. The suggested evaluation plan is a future documentation template, not a completed training run.

## Next experiment or documentation task

Add one recent public fine-tuning project with model, dataset, training configuration, baseline metrics, held-out results and evidence of deployment.

## Evidence and references

- [VMware career context](/resume/)
