# A control plane for inference fleets

**Context:** Upbound · open source · 2026

**My role:** Core maintainer; API design, serving experiments and release writing

Co-designed a neutral model-serving API above Kubernetes clusters, engines and hardware providers.

**v0.8** — first release after CNCF Sandbox vote.

## The problem

Serving a model in one cluster is no longer the difficult part. A platform team operating multiple clusters needs one way to describe placement, capacity, hardware and routing across them, without hard-coding a single serving engine.

## What we built

Modelplane separates the control plane from the GPU fleets. We designed APIs around inference clusters and model deployments: the desired deployment declares what is needed; controllers decide where and how to place it. The intent is to make vLLM and SGLang, different topologies, and heterogeneous providers fit within a shared operating model.

## Where it got harder

Large models expose physical limits in software abstractions. The v0.8 release documented work on B300 nodes, node-local NVMe for KV-cache offload, weight staging and restart probes for hung engines. We also added UpCloud provisioning and audio request routing. The project was voted into the CNCF Sandbox in December 2026; that is an open-source milestone, not a claim that every deployment is production-ready.

## What I learned

A good API represents stable workload requirements without freezing implementation choices. Maintain a narrow contract and let engines own their specific knobs. Then use real workload traces and failure observations to decide what belongs at the control-plane level.

## Evidence & references

- [Fleet API design](https://modelplane.ai/blog/how-we-designed-modelplane)
- [v0.8 release notes](https://modelplane.ai/blog/modelplane-v0-8)
- [Open-source repository](https://github.com/modelplaneai/modelplane)
- [CNCF vote record](https://github.com/cncf/sandbox/issues/550#issuecomment-7732475607)
