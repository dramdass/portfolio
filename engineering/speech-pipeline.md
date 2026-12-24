# Speech inference to a structured workflow — Engineering document

**Context:** Upbound · Modelplane · Dec 10, 2026 (publication)

**My role:** Principal AI Engineer; deployment, validation and demo write-up

[Architecture diagram and case study](../case-studies/speech-pipeline.md) · [Editable diagram](../diagrams/speech-pipeline.dot)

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

## Integration changes that shipped

- [#728](https://github.com/modelplaneai/modelplane/pull/728): picker v0.9.0 had no multipart transcription parser. v1.1.0 forwards the body unchanged and uses llm-d.ai/v1 configuration. Both Unified and PrefillDecode configurations pass validation. The PR reports L40S reference testing and notes intermittent multipart errors; it does not claim that all end-to-end failure cases were resolved.
- [#733](https://github.com/modelplaneai/modelplane/pull/733): align RBAC and sidecar examples; picker limits include 32 MiB/body, 60-second receiving timeout and 256 MiB held-body capacity. The example engine limit now matches the picker. Existing clusters can have CRDs absent on newly provisioned clusters.
- [#736](https://github.com/modelplaneai/modelplane/pull/736): update the metrics fixture from v0.9.0 to a scrape of actual v1.1.0 traffic; correct an unanchored bucket-label match that mistook a role label for a histogram bucket boundary.

Together, these address integration boundaries and regression tests, not transcription accuracy itself.

## Sources and related work

- [Transcribe 2 deployment and benchmark](https://modelplane.ai/blog/cohere-transcribe-2-day-zero)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Case study](../case-studies/speech-pipeline.md)
