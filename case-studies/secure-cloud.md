# A startup pivot to cloud threat defense

**Context:** Bracket Computing · May 2014–May 2018

**My role:** Staff Software Engineer; technical lead and forward-deployed engineer

At Bracket Computing I helped lead a pivot from a cloud hypervisor to security delivered from outside the protected workload. I initiated the Server Guard proof of concept, which developed into a flagship product, and designed the cloud management control plane.

The product idea was to use a platform layer between a guest and hypervisor, where security controls can observe workloads without adding instrumentation to every application. I demonstrated detection without modifying applications; the architectural approach is supported by public patents that I co-invented with colleagues.

The patent establishes an invention and inventorship, not a detection rate or customer outcome. The broader product pivot and acquisition were team accomplishments, and I haven't disclosed customer deployments, internal threat datasets or quantitative performance figures.

## Architecture and evidence

![Bracket Computing | guest and hypervisor boundary](../diagrams/secure-cloud.svg)

*The public patent describes an intermediary guest manager between operating system and hypervisor; this drawing abstracts that boundary without exposing proprietary mechanisms.* [Diagram source](../diagrams/secure-cloud.dot).


## Sources and related work

- [Threat defense patent](https://patents.google.com/patent/US9892256B1/en)
- [Tag-based network policy patent](https://patents.google.com/patent/US10652281B1/en)
- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Engineering deep dive](../engineering/secure-cloud.md)
