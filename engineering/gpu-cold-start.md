# Reducing inference cold-start time — Engineering document

**Context:** NVIDIA Run:ai workshop · Upbound · 2026

**My role:** Modelplane maintainer; worked with Nic Cope and upstream contributors

Published Run:ai workshop experiment from December 16, 2026. Specific pod, engine, model and L4 node.

## System boundary and architecture

Conceptual flow:

1. Create serving pod
2. Download/load weights
3. Runtime initialization
4. Checkpoint ready GPU pod
5. Restore compatible pod → Ready

## Design choices and trade-offs

- Measure start-to-readiness as a system metric. Characterize downloads separately from initialization so the intervention targets the actual bottleneck.
- Checkpoint a ready workload rather than assuming faster downloads solve initialization. Restore only on compatible GPU, driver, kernel and CPU; fallback to a normal start when compatibility fails.
- Evaluate amortization: capture plus storage costs, frequency of replacement, time saved at restore and operational failure behavior. Upstream contributions and joint work are credited rather than conflated into personal output.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Cold observation | Qwen3-8B, vLLM, one NVIDIA L4 | 110 seconds from pod creation to Ready (one run) |
| Restore trials | Three timed compatible restores | 21 s, 21 s, 22 s |
| Capture | One checkpoint | 163 s capture; about 20 GB stored |
| Separate loader test | Discussed in published write-up | Faster weight transfer did not materially reduce the tested end-to-end ready time |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Record the event timestamps and exact container/driver/kernel revisions. Reproduce cold and restore paths on the same hardware; run multiple cold baselines and collect distributions.
- Test the cold fallback when a snapshot is missing, invalid, or hardware-incompatible; verify correctness of actual requests after the readiness signal.
- Quantify capture and storage overhead, restore transfer, autoscaling/capacity behavior, and failure recovery. Do not compare snapshots on different workloads as if controlled.

## Limitations and failure modes

One cold observation and three restores on specific hardware. Captured state requires matching system characteristics. Time saved does not include universally applicable costs.

## Next experiment or documentation task

Repeat across model sizes and engine versions; test expected cost per scaling event under actual traffic and the correctness/failure fallback.

## Evidence and references

- [Workshop measurements and contribution links](https://modelplane.ai/blog/run-ai-workshop)
