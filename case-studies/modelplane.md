# A control plane for inference fleets

**Context:** Upbound · Mar 2026–present · API design published Jul 14; v0.8 Dec 22, 2026

**My role:** Core maintainer; API design, serving experiments and release writing

**A fleet API should make engines replaceable without hiding what makes them fast.**

In a large inference deployment there are at least two operators: the platform team maintaining accelerator pools and the ML team deploying workloads. A single-cluster abstraction forces one party to know the other's details. I co-designed and maintain Modelplane's API to keep them separate.

Platform teams describe clusters, hardware classes and the fleet gateway. Application teams declare deployments and services using engine images, arguments and topology. The control plane composes the intermediate replica/endpoint resources and reconciles observed fleet state. Engine flags remain engine-owned; vLLM can add a new configuration without the control plane adding a matching field.

The work is open source, and v0.8 followed the CNCF Sandbox acceptance vote. Serving large models on B300s uncovered missing volume/init-container/probe passthrough; v0.8 addresses that and provides a node-local storage class. Audio routing and staged cluster status also shipped. The session-affinity design merged but implementation was still future work at that release.

This is the API design and its actual operational consequences, not an assertion that every topology or cloud is supported.

## Architecture and evidence

![Modelplane | fleet and workload API](../diagrams/modelplane.svg)

*The API separates platform fleet configuration from application workloads. Request routing and declarative reconciliation are separate planes.* [Diagram source](../diagrams/modelplane.dot).


## Sources and related work

- [Modelplane API design, July 2026](https://modelplane.ai/blog/how-we-designed-modelplane)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Source code](https://github.com/modelplaneai/modelplane)
- [Engineering deep dive](../engineering/modelplane.md)
