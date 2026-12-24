# A control plane for inference fleets — Engineering document

**Context:** Upbound · Mar 2026–present · API design published Jul 14; v0.8 Dec 22, 2026

**My role:** Core maintainer; API design, serving experiments and release writing

[Architecture diagram and case study](../case-studies/modelplane.md) · [Editable diagram](../diagrams/modelplane.dot)

## Control plane and data plane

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

## Merged code and design evidence

| Failure / requirement | My change | Validation or accepted limit |
|---|---|---|
| Immutable device claim when 8-GPU copy becomes 2 × 4 GPUs | [#717](https://github.com/modelplaneai/modelplane/pull/717), merged Dec 11: key both composed Object and template by spec hash. Update references, then garbage-collect old resource. | Tests cover changed claim while serving and after readiness; upgrades roll existing templates once. |
| Ready status could describe earlier ReplicaSet | [#570](https://github.com/modelplaneai/modelplane/pull/570), merged Nov 3: current observedGeneration, updatedReplicas and replica count; model can serve while rolling. | CEL queries compared against eight status fixtures; Grove checked against upstream source, not cluster. |
| Surge pod cannot obtain a GPU on a full pool | [#572](https://github.com/modelplaneai/modelplane/pull/572), merged Nov 3: maxSurge 0, maxUnavailable 1. | Fake-DRA reproduction had a Pending surge for nine minutes; changing strategy freed capacity. A single-copy engine loses availability while replacing. |
| Change backend kind leaves former workload occupying GPUs | [#576](https://github.com/modelplaneai/modelplane/pull/576), merged Nov 4: key workload Object by backend and engine. | Unit-tested old observed Object; one-time upgrade recreation and transient Pending new pods are accepted trade-offs. Not live-tested in PR. |
| Missing template.spec crashes composition | [#577](https://github.com/modelplaneai/modelplane/pull/577), merged Nov 4: require spec at admission in both XRDs. | envtest server-side validation accepted 29 existing manifests, rejected empty template. Pre-1.0 migration not implemented. |
| Required engine port, probes, stage volumes and mounts | [#573](https://github.com/modelplaneai/modelplane/pull/573), [#691](https://github.com/modelplaneai/modelplane/pull/691), merged Dec 5: replica serving port, typed readiness/other probes, volume and init-container pass-through to native/Grove/llm-d. | Shared InferencePool port makes this replica-wide; reserved mount paths/volume names are checked at admission. |
| NVMe local storage for KV offload | [#719](https://github.com/modelplaneai/modelplane/pull/719), merged Dec 14: InferenceClass opt-in, ServingStack installs local CSI and modelplane-local StorageClass, WaitForFirstConsumer. | Fixed-size EKS/GKE/AKS pools until storage-aware autoscaling is validated; Existing clusters supply their driver. |
| A single endpoint picker fails closed during node drain | [#575](https://github.com/modelplaneai/modelplane/pull/575), merged Nov 4: two pickers with host spread and disruption budget. | A prior incident had ~4 minutes of 503 while engines were Ready. Separate picker histories trade cache locality for availability. |
| GPU metrics omitted workload identity under DRA | [#613](https://github.com/modelplaneai/modelplane/pull/613), merged Nov 2: DRA-aware DCGM exporter, scoped labels and collector metric mapping. | Unit/KWOK tests pass per PR, real GPU verification still needed in PR; GKE managed exporter excluded. |

The distinction between service and current-spec convergence is explicit:

- The old replica may continue receiving traffic while its replacement is pending.
- A new claim template must be observed before the replica reports readiness of the new specification.
- ModelServing depends on observed ready copies, not a new template's mere existence.
- ModelReady requires the current desired resources to converge. A transition is therefore not classified as complete just because a previous-generation pod is healthy.

## Cache locality designs (merged RFC, implementation not claimed)

[Rank routing #721](https://github.com/modelplaneai/modelplane/pull/721) reports a controlled GLM-5.3 SGLang serving comparison on one eight-B300 node: 96% cached prompt tokens using one TP8 attention group versus 64% with eight DP ranks. Pod-level routing did not identify which rank's cache contained a conversation. The proposed engine annotation describes rank topology without making Modelplane parse engine CLI flags; llm-d v1.1.0 can address individual ranks.

[Session affinity #722](https://github.com/modelplaneai/modelplane/pull/722) derives an affinity key at the gateway and hashes to a replica (Maglev) and then pod/rank (rendezvous hashing), with availability/queue filtering. The proposed default changes single-tier fleet routing away from least-request; multi-tier routing retains least-request due to retry semantics. This creates a cache-versus-load trade-off, and the design names needed upstream changes. These are designs, not a measured cache or cost improvement after implementation.

## Sources and related work

- [Modelplane API design, July 2026](https://modelplane.ai/blog/how-we-designed-modelplane)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Source code](https://github.com/modelplaneai/modelplane)
- [Case study](../case-studies/modelplane.md)
