# From research prototypes to engineering programs

**Context:** VMware · May 2018–Jul 2024; AI Labs director Mar 2022–Jul 2024

**My role:** Director of Engineering, Americas; Acting Senior Director in 2023

I was one of the first core developers of vSphere with Tanzu, VMware's Kubernetes platform, then moved into incubating new systems and leading multidisciplinary engineering. As Director of Engineering in AI Labs (Mar 2022–Jul 2024), I grew the team from 15 to 25 engineers and led a distributed organization; during May–September 2023 I served as acting Senior Director. I was responsible for technical investment choices, hiring, budgets and executive/customer engagement, not only a project architecture.

Three programs illustrate the changing scope:

- Earlier, as a technical lead, I helped deliver Tanzu Kubernetes Grid Service.
- At xLabs I built [Project Trinidad's eBPF sensor](project-trinidad.md) and worked with ML engineers on security telemetry and anomaly detection. The team investigated federated training across applications to share learning without centrally moving customer data.
- I owned technical delivery for VMware Edge Cloud Orchestrator edge incubation and led applied generative-AI programs including fine-tuned coding assistants and retrieval applications.

My technical contribution and the wider team's work are different things. Trinidad's federated-learning research was led by the team's ML specialists; its public write-up credits Yujing Chen. The leadership challenge was creating an organization that could investigate specialized technologies, make investment and transfer decisions and work with receiving teams.

## Platform lifecycle engineering preceded the director role

vSphere with Tanzu placed declarative Kubernetes controllers between desired cluster objects and underlying vSphere infrastructure. VM Service extended this approach to virtual machines, and the open [VM Operator API](https://github.com/vmware-archive/vm-operator-api) illustrates declarative resource configuration and observed status. Storage, networking and compute dependencies must converge through controller reconciliation. I was an early core developer and technical lead on the cluster lifecycle and later VM Operator/GPU enablement work. These assignments predate AI Labs. The [public VM Operator repository](https://github.com/vmware-tanzu/vm-operator) is evidence of the team project, not a claim I alone authored it.

## Research-to-product delivery

For Trinidad I built the eBPF telemetry sensor and led the project. Yujing Chen's public OpenFL work describes moving from per-app centralized models to federated learning with aligned feature spaces and local data. Local distributions may still differ, which is why early demonstrations of point and sequence anomalies do not establish production generalization.

As director I combined investment decisions and technical delivery with hiring, budgeting and organization leadership. VMware Edge Cloud Orchestrator, AI infrastructure and generative applications had different product-transfer and technical constraints. The [engineering note](../engineering/vmware-leadership.md) records the exact periods and team artifacts, rather than folding earlier hands-on platform engineering into the later management tenure.

## Architecture

![VMware | progression from platform to portfolio](../diagrams/vmware-leadership.svg)

*A career and program map, not a software topology. Dates distinguish platform assignments from organization leadership and the overlapping acting role.* [Diagram spec](../diagrams/specs/vmware-leadership.json).

## Sources

- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Project Trinidad federated-learning experiments, Yujing Chen](https://blogs.vmware.com/opensource/2022/08/31/federated-learning-with-openfl-for-microservices-applications-2/)
- [Anomalous API calls patent application](https://patents.google.com/patent/US20230409714A1/en)
- [Anomaly detection for microservices application](https://patents.google.com/patent/US20230409412A1/en)
- [Project Trinidad case study](project-trinidad.md)
- [vSphere with Tanzu (announced as Project Pacific)](https://blogs.vmware.com/tanzu/project-pacific-kubernetes-to-the-core/)
- [Model adaptation program](model-adaptation.md)
- [Engineering notes](../engineering/vmware-leadership.md)
