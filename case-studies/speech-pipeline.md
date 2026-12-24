# Speech inference to a structured workflow

**Context:** Upbound · Modelplane · 2026

**My role:** Principal AI Engineer; deployment, validation and demo write-up

Served an open-weight transcription model and integrated it into a multi-model claims demo.

**$0.002** — estimated GPU cost per audio hour at measured throughput.

## The problem

A new speech model is useful only when the rest of the workflow can call it reliably, validate the transcript, and use the result. I wanted to demonstrate model placement and routing, not just a raw transcription benchmark.

## What I built

I deployed Cohere Transcribe 2 on an L40S, tested its output against Cohere reference transcripts and connected the speech endpoint to a separate chat model through one Modelplane gateway. The demonstration turned a recorded call into structured claim information with fields and follow-up flags.

## What the measurement means

At the measured throughput, the GPU-time estimate was about $0.002 per audio hour. The transcription errors on spelled identifiers and names are exactly the kind to preserve in an evaluation suite. This was a demonstration, not a claims-quality or medical/financial compliance claim; the cost excludes the remainder of the workflow.

## Transferable lesson

Build evaluation into the boundary between model output and action. A fluent transcript can still corrupt an identifier. An extraction step needs source grounding, schema validation and uncertainty or human-review paths.

## Evidence & references

- [Deployment, transcripts and demo](https://modelplane.ai/blog/cohere-transcribe-2-day-zero)
