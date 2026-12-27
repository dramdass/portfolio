# Operating a self-hosted inference stack

Upbound · Sep 28 to Nov 2, 2026 · Principal AI Engineer, co-owned technical work and authored Parts 3 and 5

[Case study](../case-studies/self-hosted-inference.md) · [Diagram spec](../diagrams/specs/self-hosted-inference.json)

![Self-hosted inference engineering feedback loop](../diagrams/self-hosted-inference.svg)

## Complementary measurement systems

Part 3 isolates task correctness and final repository state. That harness runs a real CVE remediation skill against frozen Go modules and verifies modified artifacts deterministically. It logs infrastructure aborts separately from model failures while checking its own grader with positive and negative controls. Those trials uncovered 60-second silent proxy timeouts that initially looked like model failures. See [build-security evaluation notes](build-security-agent.md).

Part 5 measures multi-user serving capacity using two distinct datasets: two weeks of pilot traffic to shape the workload profile, and public AgentX coding traces for repeatable sweeps. It holds TTFT, streaming interactivity, and error thresholds constant while sweeping engines, context limits, replica counts, and serving topologies. Decisions turned on GPU cost per passing session-hour under mixed traffic. See [serving-capacity notes](serving-capacity.md).

## Operational lessons across the stack

- Debug engine, gateway routing, credentials, and model behavior as independent failure boundaries.
- Run correctness checks under realistic serving load as well as in isolation, since malformed tool calls never show up on throughput graphs.
- Modelplane's engine-neutral resource API let the team swap serving recipes quickly, while `MetricMapping` translated engine-specific metrics into one comparable schema.

Upbound published all six series posts alongside the open Modelplane repository.

## Sources

- [Build-security agent evaluation (Part 3)](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Serving-capacity experiment (Part 5)](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Complete series list](../Writing.md)
- [Case study](../case-studies/self-hosted-inference.md)
