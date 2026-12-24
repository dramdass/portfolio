# Reducing inference cold-start time

**Context:** NVIDIA Run:ai workshop · Upbound · 2026

**My role:** Modelplane maintainer; worked with Nic Cope and upstream contributors

Measured where startup time went, then tested checkpoint restore rather than optimizing only weight downloads.

**110s → 21s** — cold start vs. first checkpoint restore.

## The problem

An inference engine needs weights, GPU memory, compiled kernels and cache setup before it can serve. That makes autoscaling and recovery slow. We wanted to separate time spent downloading weights from time spent initializing the runtime.

## Experiment

At the Run:ai open-source workshop I tested Qwen3-8B with vLLM on an Amazon EKS node with one L4 GPU. NVIDIA Snapshot captures a running GPU workload and can restore it on a compatible node. I measured the time from pod creation to Ready in a cold run and three restores, alongside the cost of creating and storing the checkpoint.

## Result and trade-off

The cold observation was 110 seconds. Restores took 21, 21 and 22 seconds. The capture took 163 seconds and used about 20 GB of storage. That is an experiment with one cold run, specific hardware and software, and compatibility constraints; checkpointing is not free and is not always the appropriate deployment strategy.

## Engineering outcome

The workshop produced contributions across NVIDIA Snapshot, Model Streamer and KAI Scheduler, as well as a design direction for Modelplane. Nic Cope worked on GPU sharing while I focused on engine start-up. For more details, the write-up explains the negative weight-loading result as well as the successful checkpoint experiment.

## Evidence & references

- [Workshop measurements and contribution links](https://modelplane.ai/blog/run-ai-workshop)
