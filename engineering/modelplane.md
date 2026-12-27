# Modelplane inference fleet control plane

Upbound · Mar 2026 to present (API design published Jul 14, v0.8 Dec 22, 2026) · Core maintainer, API design, serving experiments, and release notes

[Case study](../case-studies/modelplane.md) · [Diagram spec](../diagrams/specs/modelplane.json)

![Modelplane fleet and workload API](../diagrams/modelplane.svg)

## Control plane and data plane

The control cluster runs without accelerators. Declarative resource composition and placement run on a separate plane from the request data path. Both gateways rewrite routes so external model names stay consistent when backing engine names change. Modelplane selects devices through counts and CEL predicates independent of the underlying infrastructure provider.

## Core API choices

| Choice | Reason | Trade-off |
|---|---|---|
| Container image and args instead of per-engine schemas | New engine flags work without a fleet API release | Invalid flags fail at runtime |
| Engine and member topology shapes | One structure models standalone, distributed, and disaggregated roles | July v0.1 gang placement covered one pool per engine |
| Crossplane composites and composition functions | Reuse declarative infrastructure reconciliation | Placement reconciles external state asynchronously |

Workload clusters handle scheduling and DRA allocation. July 2026 API design documentation notes weak bin-packing on some single-GPU requests and missing cross-pool fabric awareness at that point in time.

## Pressure from real deployments

The v0.8 release added operational primitives needed by live models. Workloads can stage weights with init containers and mount local NVMe through a volume claim on `modelplane-local`. Teams can also configure custom serving ports and health probes while observing staged provisioning status. Updating a GPU request once left a stale resource-claim template behind, which [issue #710](https://github.com/modelplaneai/modelplane/issues/710) tracked and v0.8 fixed by rolling to a new template. Upgrading the endpoint picker also lifted a speech API parsing limitation. Session-affinity routing remains a separate design proposal outside v0.8.

## Merged code and design record

| Failure or requirement | Merged change | Validation and scope |
|---|---|---|
| Changing an 8-GPU replica to 2 × 4 GPUs hit an immutable device claim | [#717](https://github.com/modelplaneai/modelplane/pull/717) (Dec 11) keyed both the composed Object and claim template by spec hash, updated references, and garbage-collected the old template | Tests cover claim changes while serving and after readiness. Upgrading rolls existing templates once |
| Ready status could report an earlier ReplicaSet | [#570](https://github.com/modelplaneai/modelplane/pull/570) (Nov 3) checked current observedGeneration, updatedReplicas, and replica count so models can keep serving during rollout | CEL queries passed against eight status fixtures. Grove behavior matched upstream source without a cluster run |
| A surge pod could not claim a GPU on a full pool | [#572](https://github.com/modelplaneai/modelplane/pull/572) (Nov 3) set maxSurge to 0 and maxUnavailable to 1 | Fake-DRA reproduction stalled a surge pod in Pending for nine minutes until the strategy change freed capacity. Single-replica engines take downtime while replacing |
| Changing backend kind left the old workload holding GPUs | [#576](https://github.com/modelplaneai/modelplane/pull/576) (Nov 4) keyed the workload Object by backend and engine | Unit tests cover the prior observed Object without a live cluster run. One-time upgrade recreation and brief Pending pods remain accepted trade-offs |
| Missing template.spec crashed composition | [#577](https://github.com/modelplaneai/modelplane/pull/577) (Nov 4) required spec at admission in both XRDs | Server-side envtest accepted 29 existing manifests and rejected empty templates. Pre-1.0 migration stays out of scope |
| Engines needed custom ports, probes, staging volumes, and mounts | [#573](https://github.com/modelplaneai/modelplane/pull/573) and [#691](https://github.com/modelplaneai/modelplane/pull/691) (Dec 5) passed replica serving ports, typed probes, volumes, and init containers to native, Grove, and llm-d backends | Shared InferencePool ports make the serving port replica-wide. Admission checks block reserved mount paths and volume names |
| KV offload needed local NVMe storage | [#719](https://github.com/modelplaneai/modelplane/pull/719) (Dec 14) added InferenceClass opt-in and ServingStack installation of local CSI plus `modelplane-local` StorageClass with WaitForFirstConsumer | Applies to fixed-size EKS, GKE, and AKS pools until storage-aware autoscaling completes validation. BYO clusters supply their own driver |
| One endpoint picker failed closed during node drain | [#575](https://github.com/modelplaneai/modelplane/pull/575) (Nov 4) ran two pickers with host spread and a disruption budget | An earlier drain caused roughly four minutes of 503 responses while engines stayed Ready. Split picker histories trade cache locality for availability |
| GPU metrics dropped workload identity under DRA | [#613](https://github.com/modelplaneai/modelplane/pull/613) (Nov 2) added a DRA-aware DCGM exporter, scoped labels, and collector metric mapping | Unit and KWOK tests passed in the PR, with real-GPU verification still pending at merge. Managed GKE exporters stay out of scope |

Modelplane separates serving traffic from current-spec convergence:

- Existing replicas can continue serving traffic while replacement pods wait for scheduling.
- A new claim template must appear in observed state before the replica reports readiness for the new spec.
- `ModelServing` reflects observed ready copies once pods can answer traffic.
- `ModelReady` waits for the current desired resources to converge, so a ready previous-generation pod cannot mark a rollout complete.

## Cache locality proposals

Both RFCs below merged as designs and await engine and gateway builds before measuring fleet cache or cost gains.

[Rank routing #721](https://github.com/modelplaneai/modelplane/pull/721) cites a controlled GLM-5.3 SGLang comparison on one eight-B300 node showing 96% cached prompt tokens with one TP8 attention group against 64% across eight DP ranks. Pod-level routing lacked visibility into which rank held a conversation's cache. The proposed engine annotation exposes rank topology without forcing Modelplane to parse engine CLI flags, matching llm-d v1.1.0 rank addressing.

[Session affinity #722](https://github.com/modelplaneai/modelplane/pull/722) derives an affinity key at the gateway and hashes requests to a replica via Maglev and then to a pod or rank via rendezvous hashing, filtered by availability and queue depth. The proposal moves single-tier fleet defaults away from least-request while keeping least-request on multi-tier fleets because of retry semantics. It documents the cache-versus-load trade-off and lists required upstream changes.

## Sources

- [Modelplane API design, July 2026](https://modelplane.ai/blog/how-we-designed-modelplane)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Source repository](https://github.com/modelplaneai/modelplane)
- [Case study](../case-studies/modelplane.md)
