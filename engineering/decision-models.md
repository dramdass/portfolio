# When a one-token model is enough — Engineering document

**Context:** Upbound · Modelplane · 2026

**My role:** Principal AI Engineer; experiment and write-up

Published December 2026 experiment. The measurement unit is a labeled decision, not a token or free-form response.

## System boundary and architecture

Conceptual flow:

1. Labeled SMS / comment
2. Fixed one- or five-question prompt
3. Model gateway / vLLM
4. Yes/no scores and policy
5. Decision vs. human label

## Design choices and trade-offs

- Use an explicit deterministic aggregation rule so policy is inspectable and can be versioned. For spam, a personal-message check gates a combination of prize, action, promotion and link checks.
- Send the same item and five prewritten questions, run the narrow requests in parallel, and account for all requests. One request returned one token and scored Yes relative to Yes plus No using returned probabilities.
- Compare a small serving model with a large open model and a frontier model using the same seed and labeled examples. Avoid adjusting questions after inspecting the test run.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Spam | 600 balanced items | OTel one broad question: 89.2%; five questions: 97.7%; Opus five: 98.0% |
| Toxicity | 600 balanced items | A single question was closer to Opus; combining five questions reduced accuracy |
| Cost | per 1,000 decisions | Estimated from L40S on-demand rate and full-queue throughput or API list prices; spam five-question comparison ~96% lower |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Reproduce from the public datasets and the published seed, model identifiers, runtime settings and rule. Preserve each question's output and latency, not just the final label.
- Measure accuracy, confusion matrices, per-class error, cost per decision, and latency. Use a paired comparison or bootstrap interval when comparing classifiers.
- Hold out a genuinely untouched traffic sample, sweep thresholds using development data, and measure confidence calibration. Do not use balanced-dataset accuracy as an estimate of real-world spam prevalence.

## Limitations and failure modes

Scope: two narrow classification tasks, sampled test sets, one hardware/pricing configuration. Full-queue hardware cost is not end-to-end deployment cost. Decomposition may hurt, as shown by toxicity; the model is not a general substitute for frontier reasoning.

## Next experiment or documentation task

Add abstention and routing thresholds; measure the additional cost of human escalation, workload mix, and false-positive/negative tradeoffs.

## Evidence and references

- [Experiment, methodology and results](https://modelplane.ai/blog/decision-models-on-modelplane)
