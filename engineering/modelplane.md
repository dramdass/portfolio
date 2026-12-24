# A control plane for inference fleets — Engineering document

**Context:** Upbound · open source · 2026

**My role:** Core maintainer; API design, serving experiments and release writing

Public open-source control-plane design and December release; roles and design credit are shared with the Modelplane team.

## System boundary and architecture

Conceptual flow:

1. Desired model deployment
2. Fleet control plane
3. Placement across clusters
4. Engine-specific pods / routers
5. OpenAI-compatible endpoint

## Design choices and trade-offs

- Keep cluster lifecycle separate from model deployment lifecycle to allow owned and bring-your-own clusters.
- Keep compute constraints and engine member definitions explicit. Engine-specific settings remain where maintainers can evolve them rather than forcing a single parameter schema.
- Use controllers to reconcile desired and current state. Fleet placement and routing need health and capacity evidence; avoid claiming that a deployment is ready because its manifest was accepted.
- Support heterogeneous accelerator, topology and storage choices. Large model deployments expose weight staging and cache-offload tradeoffs that should be represented without leaking unnecessary cluster implementation detail.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| API abstraction | InferenceCluster / ModelDeployment | Describe the fleet and required model-serving workload |
| Engine freedom | vLLM / SGLang / other engines | Separate workload intent from engine-specific flags |
| Release v0.8 | UpCloud; audio routing; node-local NVMe | Add provisioning, routing and storage/probe capabilities; not blanket readiness |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Test the same portable deployment contract with distinct engine configurations and cluster providers. Check observed readiness, selected placements, failure recovery and request routing.
- Exercise health probes, loss of a cluster, weight staging, incompatible storage and unavailable GPUs; verify that failure status is visible and the remaining fleet continues to serve.
- Track latency and capacity with representative workload traces. An integration that deploys a pod is not by itself a verified inference service.

## Limitations and failure modes

The CNCF Sandbox vote is a community milestone, not a guarantee of operational maturity. Specific providers and engines need their own compatible configurations; no universal performance figures are implied.

## Next experiment or documentation task

Publish a topology-specific reproduction with manifest, engine revision, driver, routing configuration, benchmark traffic and failures.

## Evidence and references

- [Fleet API design](https://modelplane.ai/blog/how-we-designed-modelplane)
- [v0.8 release notes](https://modelplane.ai/blog/modelplane-v0-8)
- [Open-source repository](https://github.com/modelplaneai/modelplane)
- [CNCF vote record](https://github.com/cncf/sandbox/issues/550#issuecomment-7732475607)
