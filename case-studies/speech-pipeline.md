# Speech inference to a structured workflow

**Context:** Upbound · Modelplane · Dec 10, 2026 (publication)

**My role:** Principal AI Engineer, deployment, validation and demo write-up

**I wanted to know whether a newly released speech model worked through our infrastructure and whether it was usable in a larger workflow.** I served Cohere Transcribe 2 on one L40S, compared it with the publisher's reference output, then connected transcription to MiMo for a structured claim demonstration.

The first problem was routing, not model quality: the endpoint picker could not parse the multipart speech request. An override to llm-d-router v1.1.0 made it work, although two of 84 uploads, sent 28 at a time, failed and succeeded on retry.

On 28 FLEURS clips, the error rate across seven runs was 11.46–11.73%, compared with Cohere's reference output at 11.55%. The separate GPU sweep plateaued around 978 audio hours/hour, implying about $0.0019 per audio hour for a continuously busy on-demand L40S.

A scripted 63-second call made the failure concrete: the transcript confounded a letter and digit in a policy number and altered a surname. A valid-looking JSON claim could still be wrong. This was clean synthetic audio, not a real insurance claims evaluation or production automation result.

## Changing the request contract

Chat requests used JSON; transcription used multipart uploads. The old endpoint picker rejected them before the speech model saw them. [#728](https://github.com/modelplaneai/modelplane/pull/728) updated the picker and rendered configuration and added multipart path tests. [#733](https://github.com/modelplaneai/modelplane/pull/733) aligned RBAC, documentation and the example's upload limit with the picker's 32 MiB maximum. [#736](https://github.com/modelplaneai/modelplane/pull/736) replaced an obsolete scrape fixture with data from the new picker so metric changes would not silently escape CI.

The experiment has three different evidence boundaries: multilingual transcription against a reference, direct GPU concurrency without the gateway, and an end-to-end structured claims demonstration. Even when a transcript is correct and extraction produces valid fields, identifiers can be wrong. The demo identified exactly that limitation. A production decision would require independently verifying records and measuring noisy, long audio and failed multipart requests. Read the [parity and throughput evidence](../engineering/speech-pipeline.md).

## Architecture

![Speech inference | multipart routing and extraction](../diagrams/speech-pipeline.svg)

*The two-model workflow is a demonstration rather than a production claims system. The parity and direct-throughput tests use different measurement boundaries.* [Diagram spec](../diagrams/specs/speech-pipeline.json).

## Measured results

![Cohere Transcribe 2 throughput versus p95 latency on one L40S](../diagrams/speech-throughput-results.svg)

![Transcription cost per audio hour on one L40S versus hosted APIs](../diagrams/speech-cost-results.svg)

*Direct-GPU scaling sweep and log-scale unit cost from the Modelplane Transcribe 2 benchmark; excludes idle GPU time, gateway, and extraction model.* [Throughput spec](../diagrams/specs/speech-throughput-results.json) · [Cost spec](../diagrams/specs/speech-cost-results.json).

## Sources

- [Transcribe 2 deployment and benchmark](https://modelplane.ai/blog/cohere-transcribe-2-day-zero)
- [Modelplane v0.8 release](https://modelplane.ai/blog/modelplane-v0-8)
- [Engineering notes](../engineering/speech-pipeline.md)
