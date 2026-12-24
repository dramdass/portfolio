# A control plane for inference fleets

**Context:** Upbound · Mar 2026–present · API design published Jul 14; v0.8 Dec 22, 2026

**My role:** Core maintainer; API design, serving experiments and release writing

**A fleet API should make engines replaceable without hiding what makes them fast.**

In a large inference deployment there are at least two operators: the platform team maintaining accelerator pools and the ML team deploying workloads. A single-cluster abstraction forces one party to know the other's details. I co-designed and maintain Modelplane's API to keep them separate.

Platform teams describe clusters, hardware classes and the fleet gateway. Application teams declare deployments and services using engine images, arguments and topology. The control plane composes the intermediate replica/endpoint resources and reconciles observed fleet state. Engine flags remain engine-owned; vLLM can add a new configuration without the control plane adding a matching field.

The work is open source, and v0.8 followed the CNCF Sandbox acceptance vote. Serving large models on B300s uncovered missing volume/init-container/probe passthrough; v0.8 addresses that and provides a node-local storage class. Audio routing and staged cluster status also shipped. The session-affinity design merged but implementation was still future work at that release.

This is the API design and its actual operational consequences, not an assertion that every topology or cloud is supported.

## Reconciliation is a lifecycle, not just resource creation

Changing a running model from one eight-GPU copy to two four-GPU copies exposed an immutable ResourceClaimTemplate. The spec update failed, leaving both new pods requesting eight devices and one Pending. I fixed resource identity in [#717](https://github.com/modelplaneai/modelplane/pull/717): hash the claim specification into both the composed resource key and template name, roll the pods onto the new claim, and let Crossplane remove the old template. Existing serving endpoints remain available while the new template is pending.

A ready pod from a previous generation is also not evidence that the current spec has converged. [#570](https://github.com/modelplaneai/modelplane/pull/570) separated the readiness check from serving state using observedGeneration, updated replica count and total count. The default surge rollout could deadlock on a pool with no free accelerator. [#572](https://github.com/modelplaneai/modelplane/pull/572) releases the old resource first and accepts a temporary reduction in capacity. On a one-copy workload the trade-off is downtime during replacement.

## Engine-neutral is not engine-ignorant

An engine may need an init container to stage weights, direct access to NVMe and an engine-specific probe. The member schema originally pruned those fields, forcing workarounds on the workload cluster. I extended the template and admission rules ([#691](https://github.com/modelplaneai/modelplane/pull/691), [#573](https://github.com/modelplaneai/modelplane/pull/573)) and implemented local storage on provisioned GPU pools ([#719](https://github.com/modelplaneai/modelplane/pull/719)). Engine flags remain owned by the engine; the fleet API owns placement, resource lifetime and serving contracts.

The endpoint picker was another real availability boundary: a draining node could leave the model's GPU pods ready but its requests returning 503. I changed the picker deployment to two replicas with a disruption budget ([#575](https://github.com/modelplaneai/modelplane/pull/575)). Independent pickers learn different prefix-cache histories; the subsequent session and rank affinity proposals ([#722](https://github.com/modelplaneai/modelplane/pull/722), [#721](https://github.com/modelplaneai/modelplane/pull/721)) address the next trade-off. Those designs were merged, not the complete implementation.

These are my concrete code changes and proposals. The [engineering note](../engineering/modelplane.md) documents validation and release boundaries so the PRs can be inspected rather than treating the architecture diagram as the proof.

## Architecture and evidence

![Modelplane | fleet and workload API](../diagrams/modelplane.svg)

*The API separates platform fleet configuration from application workloads. Request routing and declarative reconciliation are separate planes.* [Diagram source](../diagrams/modelplane.dot).


## Sources and related work

- [Modelplane API design, July 2026](https://modelplane.ai/blog/how-we-designed-modelplane)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Source code](https://github.com/modelplaneai/modelplane)
- [Engineering deep dive](../engineering/modelplane.md)
