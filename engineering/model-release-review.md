# Model releases as evidence-backed decisions — Engineering document

**Context:** Independent public RFC · Nov 25, 2026

**My role:** Author

## Architecture diagram

![Release review | claims, evidence and affected people](../diagrams/model-release-review.svg)

*Proposed review framework. No actual model performance, certification or deployment is claimed.* [Diagram source](../diagrams/model-release-review.dot).

## Proposed review boundary

The proposed review separates the claim, the evidence, the people affected, and the decision. An evaluation result alone is not an objective: a model may improve one measure while increasing the risks or costs carried by a different group.

| Principle | Design question |
|---|---|
| Fairness | Whose outcomes are measured, and who bears the costs, risks and delays? |
| Resilience | Which bounded failures are anticipated, and how is recovery tested? |
| Empowerment | What actions can affected people take, and how can restrictions be challenged? |
| Collaboration | How can affected people influence decisions, and how are disagreements recorded? |

The review output should make the assumptions and unresolved trade-offs inspectable. New evidence may change a decision, so review is revisitable rather than a one-time claim of compliance. This is a draft governance process; the diagram is a conceptual rendering of the RFC principles, not a deployed system.

## Sources and related work

- [RFC 0001 and RFC 0002](https://github.com/dramdass/model-release-review)
- [Case study](../case-studies/model-release-review.md)
