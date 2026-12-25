# Project Trinidad: eBPF telemetry and API anomaly detection (engineering notes)

[Case study](../case-studies/project-trinidad.md) · [Architecture](../diagrams/project-trinidad.svg)

## Design boundaries

| Layer | Engineering responsibility | Evidence |
|---|---|---|
| Observation | Capture telemetry around microservice API interactions, including internal service-to-service traffic. | I implemented the eBPF sensor; private source, hook selection and capture metrics are not disclosed. |
| Collection | Represent events as traces, transform/filter them for analysis. | The public system application describes a collection layer, not an exact sensor implementation. |
| Analysis | Establish expected behavior at individual-call and multi-call scopes. | Published patent applications describe alternative point and sequence models. |
| Decision | Separate unexpected behavior from operationally relevant anomalies. | The published system application describes prediction validation; no production alert precision claimed. |
| Learning | Train across participating applications with aligned feature spaces while keeping original datasets local. | Yujing Chen's OpenFL research reports preliminary demo-application experiments. |

The distinction between single-event and sequence detection matters: individually plausible calls can still differ from an expected pattern when grouped. Grounding analysis in observed telemetry introduces coverage, event-correlation and schema constraints before any model evaluation is meaningful.

## Federated learning and limits

Chen's team explored horizontal federated learning with OpenFL through point-anomaly experiments on Online Boutique and sequence-anomaly experiments on HotROD. The feature-processing and model work is hers and the ML team's, not solely mine. The article is preliminary; it does not establish a production false-positive rate, broad cross-application transfer, or a formal privacy guarantee.

A modern validation plan would measure sensor capture coverage and overhead separately from detection performance; evaluate on held-out application versions and workflows; and report precision and recall at a defined alert operating point. This is a proposed evaluation boundary, not a reconstructed historical benchmark. The patents also discuss retraining under drift and integrity checking as alternative embodiments, not actual operational guarantees.

## Public primary evidence

- [VMware Open Source blog, Yujing Chen, August 31, 2022](https://blogs.vmware.com/opensource/2022/08/31/federated-learning-with-openfl-for-microservices-applications-2/)
- [US20230409412A1](https://patents.google.com/patent/US20230409412A1/en), system architecture, traces, validation and learning. Figure 2 outlines the system, Figures 6–8 the analyzers.
- [US20230409714A1](https://patents.google.com/patent/US20230409714A1/en), ML techniques for API-call behavior. Named co-inventors include Dennis Ramdass; filed June 17, 2022, published December 21, 2023. Both records are published applications, not granted patents.
- [VMware leadership engineering chronology](vmware-leadership.md)

No confidential source code, customer traffic, internal measurements or exact sensor behavior are reproduced here.
