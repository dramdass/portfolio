# Model releases as evidence-backed decisions

**Context:** Independent public RFC · Nov 25, 2026

**My role:** Author

Model cards often document a model but do not necessarily provide people with a way to judge whether the evidence supports a particular release decision. I drafted two RFCs to make the evaluation of human-machine systems and model releases more explicit.

The first proposes four principles: fairness, resilience, empowerment, and collaboration. It requires an objective, consideration of people who bear the costs and risks, evidence of trade-offs, and an opportunity to challenge the decision. The second applies the principles to model-card release review.

The work is a draft for comment, not a deployed compliance process, certification scheme, or evaluation of a real model. A synthetic model-card example illustrates the review approach rather than reporting real model results.

## Record what was reviewed and decided

The proposed release review is bound to a version, baseline and criteria agreed before testing. The Model Card should link evidence, identify reviewer roles and record changes made because of review. The RFC pairs affected users with eval leads, operators with downstream deployers, users with maintainers, and affected participants with a facilitator outside the model team.

In the draft process, missing required review, insufficient evidence or unresolved objections hold a release; a narrower scope can be approved with reasons. The record is updated after rollout, material changes and retirement. The [RFC](https://github.com/dramdass/model-release-review/blob/main/rfcs/0002-model-card-release-review.md) proposes a pilot in one publisher's card while documentation maintainers consider the change. This is an open proposal, not adoption by Hugging Face, a functioning committee, or a real model's evaluation result.

## Architecture and evidence

![Release review | claims, evidence and affected people](../diagrams/model-release-review.svg)

*Proposed review framework. No actual model performance, certification or deployment is claimed.* [Diagram source](../diagrams/model-release-review.dot).


## Sources and related work

- [Public RFCs](https://github.com/dramdass/model-release-review)
- [Model-card release review](https://github.com/dramdass/model-release-review/blob/main/rfcs/0002-model-card-release-review.md)
- [Engineering note](../engineering/model-release-review.md)
