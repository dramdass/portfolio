# Project Champagne: operating our own inference stack — Engineering document

**Context:** Upbound · Project Champagne · Sep 28–Nov 2, 2026 (series publication)

**My role:** Principal AI Engineer; co-owned technical work, authored Parts 3 and 5

## Two distinct measurement systems

```mermaid
flowchart LR
    A[Engineering workloads] --> B[Agent harness / client]
    B --> C[Modelplane gateway]
    C --> D[Serving engine]
    D --> E[GPU fleet]
    B --> F[Artifacts + deterministic checks]
    C --> G[Service telemetry]
    D --> G
    F --> H[Correctness decision]
    G --> I[Capacity / economics decision]
```

My Part 3 work isolates task correctness and end state. The benchmark executes a real CVE remediation skill on frozen test modules, uses deterministic artifact checks, records why the run stopped, and tests its own grader with controls. It found that reasoning models could appear to fail because of idle limits across the network. Compare [the evidence](build-security-agent.md).

My Part 5 work uses two distinct datasets: pilot usage to characterize load, and public AgentX traces for repeatable trials. It holds acceptance thresholds constant while changing engine, context limits, replica count, and topology. Measure mixed workload capacity and errors; compare cost per held session, not peak tokens. See [the decision table](serving-capacity.md).

## Integration lessons from the team

- Engine, routing, credentials and model must be debugged as independent failure boundaries.
- Correctness tests need to run at serving load as well as in isolation; malformed tool output was invisible to basic throughput dashboards.
- Modelplane's engine-neutral resource shape let the team change recipes rapidly. MetricMapping translated different engines' metrics into a common comparison surface.

The team published all six articles and the modelplane source. This document is an index to the two workstreams I authored, not a third imitation of their experiments.

## Sources and related work

- [Project Champagne Part 3: original evaluation](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Project Champagne Part 5: original experiment](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Complete series](../Writing.md)
- [Case study](../case-studies/project-champagne.md)
