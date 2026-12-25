# Project Trinidad: eBPF telemetry and API anomaly detection

**Context:** VMware xLabs / Office of the CTO · 2022 public research; patent applications filed June 2022

**My role:** Built the eBPF telemetry sensor, led technical delivery and co-invented the published anomaly-detection designs.

Microservice applications distribute application behavior across many services. Observing only requests at the edge leaves internal service-to-service activity outside the detection system. Project Trinidad explored API visibility and machine-learning-assisted anomaly detection across that boundary.

I built the eBPF sensor used for telemetry. The sensor is an important part of the design: a model cannot evaluate behavior it never observes. The ML team, including Yujing Chen, investigated models for individual calls and call sequences. Their [public experiments](https://blogs.vmware.com/opensource/2022/08/31/federated-learning-with-openfl-for-microservices-applications-2/) used demonstration applications to explore federated learning with OpenFL.

## Separate observation, learning and detection

The team's public work moved from individual application models toward collaboration across applications with comparable feature spaces. Local training reduces the need to transfer original records between environments. It does not, by itself, eliminate leakage through model updates or guarantee useful generalization.

Two published VMware patent applications name me as a co-inventor. The [system design](https://patents.google.com/patent/US20230409412A1/en) separates trace collection, individual and sequence analysis, and prediction validation. The [ML design](https://patents.google.com/patent/US20230409714A1/en) describes alternatives for sequence learning and model drift. These describe inventions, not proof that all alternatives shipped. Both were published December 21, 2023 as applications, not granted patents.

![Project Trinidad: evidence-bounded conceptual architecture](../diagrams/project-trinidad.svg)

The figure reconstructs the public design boundaries and my sensor contribution; it is not a proprietary or verified deployment topology.

[Engineering note and sources](../engineering/project-trinidad.md) · [VMware engineering and leadership](vmware-leadership.md)
