# Project Champagne: operating our own inference stack

**Context:** Upbound · Project Champagne · 2026

**My role:** Principal AI Engineer; co-owned technical work, authored Parts 3 and 5

Seven weeks of self-hosted open models for actual engineering workloads, from initial proof of concept through evaluation, observability and capacity.

**7 weeks** — published team retrospective.

## The premise

Upbound built Modelplane to orchestrate inference, so our team decided to depend on it ourselves: pick real workloads, deploy as a customer would, and fix failures upstream rather than hide them in internal forks. The initial use cases were chat, agentic coding and build-security work.

## The technical journey

The series follows model and hardware selection, heterogeneous deployment, gateways, authentication, long streaming calls, GPU fit, observability, and changes under load. Serving a model is just one boundary. The real system includes client harnesses, routing, engine runtime, infrastructure, metrics and operational ownership.

## My contributions

I authored the build-security-agent evaluation (Part 3) and the coding-model capacity study (Part 5): controlled comparisons, deterministic verification, trace replay, explicit acceptance bars, and economic measures grounded in engineering usage. I also authored Modelplane API and deployment write-ups, which document the control-plane decisions beneath the project.

## What we learned as a team

The retrospective documented failures that looked like model problems but were actually in serving or surrounding infrastructure. One diagnostic copied a list of 50 names; the same weights and hardware produced sharply different reliability under two engines. A simple, controlled test changed the debugging direction. The project’s lessons motivated stronger checks, rollout gates, and operational ownership.

## Evidence

This is a shared Upbound engineering effort. Parts 1, 2 and 6 were authored by Sumbry and part 4 by Dalorion Johnson. My authored parts are linked separately below; the series context is not represented as sole-authored writing.

## Evidence & references

- [Part 1 · What it takes to own your intelligence](https://www.upbound.io/blog/drinking-our-own-champagne-what-it-takes-to-own-your-intelligence)
- [Part 2 · Finding the corks](https://www.upbound.io/blog/drinking-our-own-champagne-part-2-finding-the-corks)
- [Part 3 · The build security agent](https://www.upbound.io/blog/drinking-our-own-champagne-part-3-use-case-1-the-build-security-agent)
- [Part 4 · Candling the bottles](https://www.upbound.io/blog/drinking-our-own-champagne-part-4-candling-the-bottles)
- [Part 5 · From a self-hosted model pilot to a team](https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team)
- [Part 6 · The model was rarely the problem](https://www.upbound.io/blog/drinking-our-own-champagne-part-6-the-model-was-rarely-the-problem)
- [My Modelplane writing](https://github.com/dramdass/portfolio/blob/main/Writing.md)
- [Capacity case](https://github.com/dramdass/portfolio/blob/main/case-studies/serving-capacity.md)
- [Agent evaluation case](https://github.com/dramdass/portfolio/blob/main/case-studies/build-security-agent.md)
