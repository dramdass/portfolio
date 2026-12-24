# Speech inference to a structured workflow — Engineering document

**Context:** Upbound · Modelplane · 2026

**My role:** Principal AI Engineer; deployment, validation and demo write-up

Public December 2026 demo and transcription comparison, not a production insurance workflow.

## System boundary and architecture

Conceptual flow:

1. Recorded audio
2. Cohere Transcribe 2 / L40S
3. Transcript via gateway
4. Chat model extracts schema
5. Human-reviewed claim fields

## Design choices and trade-offs

- Treat speech and text models as independent deployments accessible through one model-name gateway. A speech endpoint needs compatible multipart request parsing, so check the routing path as well as the engine.
- Validate the transcript before extraction and make the structured fields reviewable. A transcription may be semantically fluent while losing critical characters in identifiers.
- Require source-linked extraction for high-impact fields, flag missing evidence and route uncertain fields to a human. The demonstration does not authorize automated claim decisions.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Model | Cohere Transcribe 2, 2B | One L40S served with a matching vLLM image |
| Validation | Cohere reference transcripts | Compare output/error rate; recorded-call demo had identifier/name errors |
| GPU economics | Throughput-based estimate | About $0.002 GPU time per audio hour, excludes extraction and workflow costs |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Use a reference set with varied audio, language, accents and noise. Record WER, entity accuracy and time-to-transcript. Include spelled identifiers, numerals and names.
- Measure throughput at fixed in-flight concurrency with identical clips and report audio-seconds processed per elapsed time and hardware rate. Include extraction costs when assessing end-to-end economics.
- Check output schema, missing/incorrect identifiers, provenance and review outcomes. Use redacted or consented data and do not expose customer records.

## Limitations and failure modes

A reference-clip and synthetic workflow demonstration. Costs omit orchestration, extraction, storage and review; quality and compliance of a real insurance process were not established.

## Next experiment or documentation task

Create a held-out domain set, measure entity-level errors, and design review/abstention contracts before any operational use.

## Evidence and references

- [Deployment, transcripts and demo](https://modelplane.ai/blog/cohere-transcribe-2-day-zero)
