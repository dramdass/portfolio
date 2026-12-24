# When a one-token model is enough

**Context:** Upbound · Modelplane · 2026

**My role:** Principal AI Engineer; experiment and write-up

I benchmarked narrow decisions against a frontier model and tested when decomposing the question helps.

**96% lower** — modeled cost per spam decision.

## The problem

Not every decision inside an agent workflow warrants a large reasoning model. The harder question is whether a smaller classifier preserves the decision quality that the workflow needs, rather than merely producing cheaper tokens.

## What I built

I served a 4-bit decision model on one NVIDIA L40S, using vLLM through the Modelplane gateway. The experiment compared a single yes/no question with five narrower questions combined in explicit policy code. We compared against a large open model and Claude Opus 5.5 on two human-labeled public datasets: SMS spam and Civil Comments toxicity, with 600 sampled examples for each task.

## What the results said

On the sampled spam task, decomposition raised the decision model's accuracy to 97.7%, compared with 98.0% for Opus under the same questioning strategy. Estimated cost per decision was 96% lower. On toxicity, the single-question approach was closer to Opus; decomposition made the small model worse. That negative result mattered: a finer-grained question is not automatically a better question.

## How I would use it

Use the end-to-end decision as the evaluation unit. Keep the acceptance policy separate from the model, measure accuracy and cost on the actual distribution, and escalate ambiguous outcomes to a stronger model or a human. The study is scoped to these datasets, these models, and the published pricing assumptions; it is not an assurance for arbitrary moderation or agent tasks.

## Evidence & references

- [Experiment, methodology and results](https://modelplane.ai/blog/decision-models-on-modelplane)
