# A startup pivot to cloud threat defense

**Context:** Bracket Computing · May 2014–May 2018

**My role:** Staff Software Engineer; technical lead and forward-deployed engineer

At Bracket Computing I helped lead a pivot from a cloud hypervisor to security delivered from outside the protected workload. I initiated the Server Guard proof of concept, which developed into a flagship product, and designed the cloud management control plane.

The product idea was to use a platform layer between a guest and hypervisor, where security controls can observe workloads without adding instrumentation to every application. I demonstrated detection without modifying applications; the architectural approach is supported by public patents that I co-invented with colleagues.

The patent establishes an invention and inventorship, not a detection rate or customer outcome. The broader product pivot and acquisition were team accomplishments, and I haven't disclosed customer deployments, internal threat datasets or quantitative performance figures.

## Layer choice was the product decision

The public patent describes an intermediary guest-management layer between the operating system and hypervisor. Moving observations outside applications changes the deployment model: individual application teams do not have to instrument every program for the platform to observe relevant activity. The trade-off is a more demanding compatibility and operational problem at the guest/platform boundary.

I built the Server Guard proof of concept and worked on the cloud management control plane and customer-facing engineering. The POC demonstrated detection without modifying applications. Product delivery also needed infrastructure lifecycle and compatibility work; a patent describes an invention and co-inventors, not a validation report for a deployed environment. No production detection rates or employer-specific traces are asserted.

## Architecture and evidence

![Bracket Computing | guest and hypervisor boundary](../diagrams/secure-cloud.svg)

*The public patent describes an intermediary guest manager between operating system and hypervisor; this drawing abstracts that boundary without exposing proprietary mechanisms.* [Diagram source](../diagrams/secure-cloud.dot).


## Sources and related work

- [Threat defense patent](https://patents.google.com/patent/US9892256B1/en)
- [Tag-based network policy patent](https://patents.google.com/patent/US10652281B1/en)
- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Engineering deep dive](../engineering/secure-cloud.md)
