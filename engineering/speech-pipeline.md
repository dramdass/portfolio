# Speech inference to structured extraction

Upbound · Modelplane · Dec 10, 2026 · Principal AI Engineer, deployment, validation, and write-up

[Case study](../case-studies/speech-pipeline.md) · [Diagram spec](../diagrams/specs/speech-pipeline.json)

![Speech inference routing and extraction pipeline](../diagrams/speech-pipeline.svg)

## Routing and parity

Cohere's 2B vLLM transcription checkpoint occupies ~4 GB on a 48 GB L40S GPU and exposes the OpenAI transcription endpoint from the publisher's compatible container image. Traffic flows from client through the gateway and per-model endpoint picker to vLLM ASR, then sends the resulting transcript back through the same gateway to MiMo for structured extraction.

The default endpoint picker lacked multipart form parsing. Overriding to v1.1.0 enabled routing, though two of 84 gateway requests, sent 28 at a time, still hit multipart parsing errors that direct engine calls avoided. [Issue #692](https://github.com/modelplaneai/modelplane/issues/692) and [PR #728](https://github.com/modelplaneai/modelplane/pull/728) record the gateway path.

| Validation check | Measured result |
|---|---|
| FLEURS sample | 28 clips, 14 languages, seven runs |
| Error rate vs human transcripts | 11.46 to 11.73% (reference 11.55%) |
| Agreement with model reference | 26 to 28 of 28 clips after normalization |
| Single-clip median from laptop | 1.6s |

## Throughput versus latency

![Cohere Transcribe 2 throughput versus p95 latency on one L40S](../diagrams/speech-throughput-results.svg)

To isolate raw engine throughput, a load job bypassed the gateway and padded sampled clips with slight silence to prevent cache reuse. At concurrency 1, one L40S processed 86 audio hours per hour. At concurrency 64, throughput hit 864 audio hours per hour with 2.4s p95 latency. At concurrency 128, throughput peaked at 978 audio hours per hour with 4.3s p95 latency, after which additional concurrency stopped adding throughput. Dividing hourly GPU cost (`$1.861 / 978 ≈ $0.0019` per audio hour) excludes gateway overhead, cluster operations, idle GPU time, and the downstream extraction model.

![Transcription cost per audio hour on one L40S versus hosted APIs](../diagrams/speech-cost-results.svg)

## Demonstration scope

A recorded TTS call streamed utterance by utterance with 0.5 to 1.7s transcription latency per line, followed by ~9s for structured claim extraction. Even when the extracted JSON matched the target schema, identifier fields contained errors. Production claims pipelines would require external record reconciliation plus noisy and long-audio evaluation. The original article links the parity scripts, manifests, and raw sweep exports.

## Merged integration changes

- [#728](https://github.com/modelplaneai/modelplane/pull/728) upgraded the endpoint picker from v0.9.0 (which lacked multipart transcription parsing) to v1.1.0, forwarding request bodies unchanged under `llm-d.ai/v1` configuration. Both Unified and PrefillDecode configs pass validation. The PR records L40S reference tests alongside the remaining intermittent multipart errors.
- [#733](https://github.com/modelplaneai/modelplane/pull/733) aligned RBAC and sidecar examples with picker body limits (32 MiB per body, 60-second receive timeout, 256 MiB held-body cap) and noted CRD differences between existing and freshly provisioned clusters.
- [#736](https://github.com/modelplaneai/modelplane/pull/736) replaced the v0.9.0 metrics fixture with a real v1.1.0 traffic scrape and anchored a bucket-label regex that previously mistook a role label for a histogram bucket.

These changes hardened gateway integration and regression fixtures independently of ASR model accuracy.

## Sources

- [Transcribe 2 deployment and benchmark](https://modelplane.ai/blog/cohere-transcribe-2-day-zero)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Case study](../case-studies/speech-pipeline.md)
