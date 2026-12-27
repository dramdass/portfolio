# One-token decision models versus frontier APIs

Upbound · Modelplane · Dec 4, 2026 · Principal AI Engineer, experiment and write-up

[Case study](../case-studies/decision-models.md) · [Diagram spec](../diagrams/specs/decision-models.json)

![Decision model separating signal estimation from deterministic policy](../diagrams/decision-models.svg)

## Mechanism and setup

One Modelplane endpoint served `OTel-2.0-Decision-26B-A4B` (4-bit on one L40S GPU) alongside `MiMo-V2.6-Flash` (two RTX PRO 6000 GPUs). OTel emits one token at temperature zero. From top-token log probabilities, the evaluator normalizes `Yes` against `Yes + No` and thresholds at 0.5. The harness runs five predicate prompts concurrently over a shared text prefix, and an inspectable deterministic rule combines their five binary votes. Opus evaluated the same five predicates in one JSON response.

Benchmarks ran on UCI SMS spam and Civil Comments, sampling 300 positive and 300 negative cases each with seed 0. Toxicity ground truth excluded ambiguous rater scores, and I fixed the five predicates before running inference.

## Findings from error analysis

- **SMS spam.** Asking one broad spam question misclassified dozens of ordinary personal messages. Pairing explicit spam signals with a non-personal gate cut false positives from 55 down to 3.
- **Toxicity.** OTel's single broad question scored 74.0% accuracy against 75.3% for Opus, while combining five predicates with a broad OR dropped accuracy to 67.5%. One over-triggering predicate caused 123 false positives on clean text. Dropping that predicate after inspecting errors raised accuracy, though that post-hoc edit needs a fresh validation set before trusting the gain.
- **Temperature-zero variability.** Repeating the five-predicate run at temperature zero flipped eight final decisions. A separate batch-invariance trial removed minor flips on its audit-log task.

## Economics and base-rate limits

![Decision-model accuracy and estimated fully queued cost](../diagrams/decision-results.svg)

Cost estimates divide hourly L40S capacity (`$1.861/hour`) by measured fully queued decision throughput across all five concurrent OTel calls, compared with billed input and output API tokens for hosted baselines. Low arrival rates leave GPUs idle and erode that cost gap. Balanced 50/50 benchmark samples also inflate apparent precision relative to low-prevalence production traffic, where operators must recompute precision at the live base rate. The published article contains full confidence intervals and raw tables.

## Sources

- [Decision-model experiment](https://modelplane.ai/blog/decision-models-on-modelplane)
- [Case study](../case-studies/decision-models.md)
