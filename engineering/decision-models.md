# When a one-token model is enough — Engineering document

**Context:** Upbound · Modelplane · Dec 4, 2026 (publication)

**My role:** Principal AI Engineer; experiment and write-up

## Architecture diagram

![Decision model | separate signal from policy](../diagrams/decision-models.svg)

*This documents the spam architecture; the toxicity experiment exposed why a broad OR policy can reduce accuracy. Classification policy is inspectable and replaceable.* [Diagram source](../diagrams/decision-models.dot).

## Mechanism and experiment

A shared Modelplane endpoint served OTel-2.0-Decision-26B-A4B (4-bit, one L40S) and MiMo-V2.6-Flash (two RTX PRO 6000s). OTel emits a single token at temperature zero. From the top token probabilities, the evaluator normalizes Yes against Yes+No and thresholds at 0.5. Five calls run concurrently, sharing the text prefix; a deterministic rule combines their binary values. Opus answered the five predicates together using JSON.

The datasets were UCI SMS spam and Civil Comments. Each used 300 positive and 300 negative cases sampled with seed 0. The toxicity labels excluded ambiguous rater scores. The predicates were fixed ahead of the run.

## What the error analysis changed

- Spam: a broad single question mislabeled many ordinary personal messages. Explicit positive indicators gated by nonpersonal content reduced false positives to 3 from 55.
- Toxicity: OTel's broad question scored 74.0% vs 75.3% for Opus; the five-predicate OR rule fell to 67.5%. One predicate accounted for 123 clean-only false positives. Removing it after observing results improved measured accuracy but is exploratory, not an independent validation.
- Repeated five-predicate runs changed eight final decisions despite temperature zero; a separate batch-invariance test removed a small number of flips on its particular audit-log task.

## Economics and reproducibility

The benchmark prices GPU capacity ($1.861/hour) divided by measured fully queued decision throughput, against billed input/output API tokens for alternatives. It includes all five OTel calls, not just the selected output. At low arrival rates, idle capacity can erase the advantage. A balanced spam set also inflates apparent real-world precision: a deployment with low prevalence must recalculate it at that base rate. See the original article for confidence intervals and the full result table.

## Measured results

![Balanced spam benchmark accuracy and estimated fully queued decision cost; cost is workload dependent.](../diagrams/decision-results.svg)

*Balanced spam benchmark accuracy and estimated fully queued decision cost; cost is workload dependent.*

## Sources and related work

- [Decision-model experiment](https://modelplane.ai/blog/decision-models-on-modelplane)
- [Case study](../case-studies/decision-models.md)
