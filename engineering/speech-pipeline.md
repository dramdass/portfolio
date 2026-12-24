# Speech inference to a structured workflow — Engineering document

**Context:** Upbound · Modelplane · Dec 10, 2026 (publication)

**My role:** Principal AI Engineer; deployment, validation and demo write-up

## Architecture diagram

![Speech inference | multipart routing and extraction](../diagrams/speech-pipeline.svg)

*The two-model workflow is a demonstration rather than a production claims system. The parity and direct-throughput tests use different measurement boundaries.* [Diagram source](../diagrams/speech-pipeline.dot).

## Routing and parity

Cohere's 2B vLLM checkpoint is ~4GB; the L40S has 48GB. The deployment uses the publisher's compatible image and the OpenAI transcription interface. Client → gateway → per-model picker → vLLM ASR, then transcript → same gateway → MiMo extraction.

The default picker lacked multipart parsing; override v1.1.0 worked. Two failures on 84 concurrent gateway requests were multipart parsing errors; direct engine testing did not exhibit those errors. [Modelplane issue #692](https://github.com/modelplaneai/modelplane/issues/692) and [PR #728](https://github.com/modelplaneai/modelplane/pull/728) document the route.

| Validation | Result |
|---|---|
| FLEURS | 28 clips, 14 languages, seven runs |
| Error vs human transcripts | 11.46–11.73%; reference 11.55% |
| Agreement with model reference | 26–28 clips of 28 after normalization |
| Single-clip median from laptop | 1.6s |

## Throughput is not latency

A load job bypassed the gateway and sampled clips with slight silence padding to prevent cached reuse. At one request in flight the GPU processed 86 audio hours/hour. At 64: 864, p95 2.4s. At 128: 978, p95 4.3s. More concurrency did not add throughput. `1.861 / 978 ≈ $0.0019` per audio hour excludes gateway, cluster operation and the extraction model; idle GPU cost remains.

## Demonstration boundary

The recorded TTS call played utterance by utterance; lines came back in 0.5–1.7s, extraction took ~9s. Identifiers were wrong even though the claim had the expected schema. Real deployment requires record reconciliation and noisy/long-audio evaluation; no such production study was performed here. Original article links parity scripts, manifests and raw sweep results.

## Sources and related work

- [Transcribe 2 deployment and benchmark](https://modelplane.ai/blog/cohere-transcribe-2-day-zero)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Case study](../case-studies/speech-pipeline.md)
