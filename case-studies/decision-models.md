# When a one-token model is enough

**Context:** Upbound · Modelplane · Dec 4, 2026 (publication)

**My role:** Principal AI Engineer; experiment and write-up

**Can a small model replace the expensive judgment call inside an agent?** I tried it on two classification problems that behave very differently: spam and toxicity.

I served a 4-bit OTel decision model (26B mixture-of-experts, 4B active) with vLLM on one L40S. Its output is a yes/no token, with probabilities available for an explicit policy rule. For spam, five independent predicates (promotion, prize, link, call to action, and personal message) were far better than asking one broad question.

| Spam approach (600 balanced items) | Accuracy | Median latency | $/1K decisions |
|---|---:|---:|---:|
| OTel, one | 89.2% | 0.30s | $0.016 |
| OTel, five | 97.7% | 0.39s | $0.059 |
| Opus 5.5, five | 98.0% | 2.24s | $1.521 |

The five-check policy removed most false positives (55 down to 3). By contrast, decomposing toxicity reduced accuracy from 74.0% to 67.5%; a loose hostility predicate over-triggered.

The cost comparison uses saturated local GPU throughput against API list pricing, not a fully loaded TCO. A large open model, MiMo, was similarly priced on the task. The interesting result isn't that small models always win; it's that task structure and the policy rule determine whether decomposition pays off.

## Architecture and evidence

![Decision model | separate signal from policy](../diagrams/decision-models.svg)

*This documents the spam architecture; the toxicity experiment exposed why a broad OR policy can reduce accuracy. Classification policy is inspectable and replaceable.* [Diagram source](../diagrams/decision-models.dot).


## Measured results

![Balanced spam benchmark accuracy and estimated fully queued decision cost; cost is workload dependent.](../diagrams/decision-results.svg)

*Balanced spam benchmark accuracy and estimated fully queued decision cost; cost is workload dependent.*

## Sources and related work

- [Decision-model experiment](https://modelplane.ai/blog/decision-models-on-modelplane)
- [Engineering deep dive](../engineering/decision-models.md)
