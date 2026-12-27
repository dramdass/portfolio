# Cloud threat defense below the guest OS

Bracket Computing · May 2014 to May 2018 · Staff Software Engineer, technical lead, and forward-deployed engineer

[Case study](../case-studies/secure-cloud.md) · [Diagram spec](../diagrams/specs/secure-cloud.json)

![Bracket Computing guest and hypervisor boundary](../diagrams/secure-cloud.svg)

## Architectural boundary

The granted Threat Defense Techniques patent ([US9892256B1](https://patents.google.com/patent/US9892256B1/en)), co-invented by Jason Lango, Dennis Ramdass, and James Voll, places an intermediary guest manager between the guest operating system and the hypervisor. Positioning enforcement below the guest kernel moves the trust boundary outside application-level agents. A companion patent ([US10652281B1](https://patents.google.com/patent/US10652281B1/en)) covers tag-based network policy enforcement at the platform layer.

At Bracket Computing, I initiated and led the Server Guard proof of concept while building cloud control-plane services and working directly with enterprise customers. Later, Bracket Computing pivoted toward threat defense before VMware acquired the company in 2018, though neither milestone establishes that every patent control entered production or that I built the product alone.

## Engineering trade-off

Moving security inspection below the guest OS eliminates per-application instrumentation and reduces agent tampering exposure, while introducing a harder integration problem at the platform boundary. The intermediary layer must extract reliable security signals without breaking guest OS compatibility or degrading workload performance. Proving detection without in-app agents was central to the Server Guard proof of concept, while internal performance and security benchmarks remain private.

## Sources

- [Threat defense patent (US9892256B1)](https://patents.google.com/patent/US9892256B1/en)
- [Tag-based network policy patent (US10652281B1)](https://patents.google.com/patent/US10652281B1/en)
- [Career history](../hiring/Dennis-Ramdass-Resume.md)
- [Case study](../case-studies/secure-cloud.md)
