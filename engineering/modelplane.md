# A control plane for inference fleets — Engineering document

**Context:** Upbound · Mar 2026–present · API design published Jul 14; v0.8 Dec 22, 2026

**My role:** Core maintainer; API design, serving experiments and release writing

## Control plane and data plane

```mermaid
flowchart LR
  A[Platform: InferenceCluster / InferenceClass] --> C[Crossplane-based control cluster]
  B[Developer: ModelDeployment / ModelService] --> C
  C --> D[ModelReplica / ModelEndpoint]
  E[Client] --> F[Control-plane Gateway API gateway]
  F --> G[Workload-cluster gateway]
  G --> H[Engine pods]
  D --> G
```

The control cluster has no accelerators. Desired resource composition and placement are distinct from the request data path. Both gateways can rewrite the route so the external model name stays stable when engine names change. Devices are selected using counts and CEL predicates, independent of the provisioning provider.

## Engineering choices

| Choice | Why | Accepted drawback |
|---|---|---|
| Container image and args, not per-engine schemas | New engine flags do not need fleet API releases | Invalid args can crash at runtime |
| Topology expressed as engine/member shapes | One structure describes standalone, distributed and disaggregated roles | July v0.1 gang placement was restricted to one pool per engine |
| Crossplane composites and composition functions | Reuse declarative infrastructure lifecycle | Placement must reconcile external state, not assume instantaneous allocation |

Scheduling and DRA allocate resources at workload clusters; July 2026 documentation notes poor packing for some single-GPU requests and a lack of cross-pool fabric awareness. Those are scope-labeled historical constraints, not an assertion about the current release.

## Pressure from real deploys

The v0.8 release exposed the operational side of the API: model workloads can stage weights using init containers, mount NVMe by a volume claim on `modelplane-local`, customize port and health probes, and observe staged provisioning status. A GPU-request change previously left a stale resource-claim template; the rollout now uses a new template ([#710](https://github.com/modelplaneai/modelplane/issues/710)). The endpoint picker upgrade removed a speech API parsing limitation. The future session-affinity work is documented separately from shipped features.

## Sources and related work

- [Modelplane API design, July 2026](https://modelplane.ai/blog/how-we-designed-modelplane)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Source code](https://github.com/modelplaneai/modelplane)
- [Case study](../case-studies/modelplane.md)
