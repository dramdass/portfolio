# When a one-token model is enough

**Context:** Upbound · Modelplane · Dec 4, 2026 (publication)

**My role:** Principal AI Engineer, experiment and write-up

**Can a small model replace the expensive judgment call inside an agent?** I tried it on two classification problems that behave very differently: spam and toxicity.

I served a 4-bit OTel decision model (26B mixture-of-experts, 4B active) with vLLM on one L40S. Its output is a yes/no token, with probabilities available for an explicit policy rule. For spam, five independent predicates (promotion, prize, link, call to action, and personal message) were far better than asking one broad question.

| Spam approach (600 balanced items) | Accuracy | Median latency | $/1K decisions |
|---|---:|---:|---:|
| OTel, one | 89.2% | 0.30s | $0.016 |
| OTel, five | 97.7% | 0.39s | $0.059 |
| Opus 5.5, five | 98.0% | 2.24s | $1.521 |

The five-check policy removed most false positives (55 down to 3). By contrast, decomposing toxicity reduced accuracy from 74.0% to 67.5%. A loose hostility predicate over-triggered.

Costs compare saturated local GPU throughput with API list prices. MiMo, a large open model, had similar costs. Task structure and the policy rule determine whether decomposition helps.

## Separate classification from policy

A one-token decision model returns scores for Yes and No. Normalize the Yes score against their sum and threshold it. An application combines the signals in policy code. A fixed set of parallel predicates makes failures inspectable: in spam, explicit promotional indicators gated by nonpersonal content reduced false positives. In toxicity, broad categories combined with OR did the opposite. One hostility predicate accounted for 123 clean-only false positives. Removing it after inspecting the dataset is a hypothesis for a new held-out split, not an independently validated improvement.

A deployment would tune error costs and thresholds against its real base rate, rather than extrapolate precision from a balanced dataset. Repeated temperature-zero outputs can still change with numerical/batch behavior, as the repeated runs showed. The cost comparison includes every predicate, uses saturated GPU throughput, and does not make idle GPU capacity free. This is a method for evaluating narrow decision calls; not evidence that a small model replaces every expensive judgment.

## Architecture

![Decision model | separate signal from policy](../diagrams/decision-models.svg)

*This documents the spam architecture; the toxicity experiment exposed why a broad OR policy can reduce accuracy. Classification policy is inspectable and replaceable.* [Diagram spec](../diagrams/specs/decision-models.json).

## Measured results

![Decision models versus general LLMs: accuracy and log cost across SMS spam and toxicity](../diagrams/decision-results.svg)

*Accuracy versus estimated log cost per 1,000 decisions across balanced N=600 SMS spam and Civil Comments toxicity samples; local GPU cost assumes saturated throughput.* [Chart spec](../diagrams/specs/decision-results.json).

## Sources

- [Decision-model experiment](https://modelplane.ai/blog/decision-models-on-modelplane)
- [Engineering notes](../engineering/decision-models.md)
