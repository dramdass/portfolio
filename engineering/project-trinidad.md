# Project Trinidad: eBPF telemetry and API anomaly detection

VMware xLabs / Office of the CTO · 2022 to 2023 · eBPF sensor author, technical delivery lead, and co-inventor

[Case study](../case-studies/project-trinidad.md) · [Diagram spec](../diagrams/specs/project-trinidad.json)

![Project Trinidad telemetry and federated learning boundaries](../diagrams/project-trinidad.svg)

## Design boundaries

| Layer | Responsibility | Public evidence |
|---|---|---|
| Observation | Capture microservice API telemetry including internal service-to-service traffic | I built the eBPF sensor. Private source code, hook choices, and overhead numbers stay confidential |
| Collection | Assemble traces and transform or filter events for downstream analysis | System patent application outlines trace collection at the architectural level |
| Analysis | Model expected behavior across single API calls and multi-call sequences | Patent applications detail candidate point and sequence anomaly detectors |
| Decision | Distinguish benign novelty from operationally relevant anomalies | System patent application describes prediction validation with no production precision figures claimed |
| Learning | Train across applications sharing feature spaces while keeping raw datasets local | Yujing Chen's OpenFL article reports preliminary demonstration experiments |

Separating single-call anomalies from sequence anomalies matters because individually valid calls can violate an application's normal workflow when chained together. Grounding detection in eBPF telemetry also exposes capture coverage, event correlation, and schema alignment as prerequisites before any model metric holds meaning.

## Federated learning and validation boundaries

Yujing Chen and the ML team evaluated horizontal federated learning with OpenFL, running point-anomaly tests on Online Boutique and sequence-anomaly tests on HotROD. Feature engineering and model training belonged to Chen and the ML team while I built the telemetry sensor and led program delivery. Those published experiments report early feasibility on demo workloads and leave production false-positive rates, broad cross-application transfer, and formal privacy bounds open.

A production validation plan for this architecture would separate sensor coverage and runtime overhead benchmarks from detector accuracy. It would evaluate on held-out service releases and workflows while reporting precision and recall at a chosen alert threshold. The published patent applications also cover drift retraining and integrity checks as alternative embodiments without claiming deployed operational results.

## Primary sources

- [Federated learning with OpenFL for microservices, Yujing Chen (Aug 31, 2022)](https://blogs.vmware.com/opensource/2022/08/31/federated-learning-with-openfl-for-microservices-applications-2/)
- [US20230409412A1](https://patents.google.com/patent/US20230409412A1/en) (system architecture, trace collection, validation, and learning. Figure 2 outlines the system and Figures 6 to 8 show the analyzers)
- [US20230409714A1](https://patents.google.com/patent/US20230409714A1/en) (ML techniques for anomalous API calls)
- Both `US20230409412A1` and `US20230409714A1` name Dennis Ramdass among co-inventors, filed Jun 17, 2022 and published Dec 21, 2023 as patent applications without granted-patent status asserted here.
- [VMware leadership chronology](vmware-leadership.md)
- [Case study](../case-studies/project-trinidad.md)
