# A startup pivot to cloud threat defense — Engineering document

**Context:** Bracket Computing · May 2014–May 2018

**My role:** Staff Software Engineer; technical lead and forward-deployed engineer

## Architecture diagram

![Bracket Computing | guest and hypervisor boundary](../diagrams/secure-cloud.svg)

*The public patent describes an intermediary guest manager between operating system and hypervisor; this drawing abstracts that boundary without exposing proprietary mechanisms.* [Diagram source](../diagrams/secure-cloud.dot).

## Architectural evidence

The public Threat Defense Techniques patent (US9892256B1) names Jason Lango, Dennis Ramdass and James Voll and describes defenses using an intermediary guest manager between the guest operating system and hypervisor. That layer changes the trust boundary relative to instrumentation embedded in the workload. A related tag-based network policy patent represents another platform control effort.

My historical role involved initiating and leading the Server Guard POC, cloud management/control-plane engineering, and working with enterprise customers. Separately, the company pivoted its product direction and was acquired by VMware. Those facts are not evidence that every control described in the patent shipped or that I alone created the product.

## Trade-off

Moving enforcement outside applications trades deployment friction and tampering concerns for a harder platform integration problem: collecting meaningful security observations at the right layer while managing workload compatibility and operational effects. Demonstrating detection without application instrumentation was central to the proof of concept. No deployment-specific performance or security test results are released here.

## Sources and related work

- [Threat defense patent](https://patents.google.com/patent/US9892256B1/en)
- [Tag-based network policy patent](https://patents.google.com/patent/US10652281B1/en)
- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Case study](../case-studies/secure-cloud.md)
