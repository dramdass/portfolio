# Bayesian diagnosis and storage infrastructure — Engineering document

**Context:** MIT · NetApp · 2009–14

**My role:** Master's researcher; later senior software engineer

MIT thesis and NetApp career-era work, with patent references. No proprietary storage diagnostic data.

## System boundary and architecture

Conceptual flow:

1. Expert knowledge and observations
2. Bayesian network structure
3. Conditional probabilities
4. Posterior diagnosis
5. Evidence-driven remediation

## Design choices and trade-offs

- Capture dependency assumptions separately from observations. Expert involvement can inform model structure and interpretation; noisy observations should update rather than overwrite belief.
- Treat diagnosis as a distribution over possible causes, not a deterministic label. Design explanations and evidence collection so domain experts can challenge recommendations.
- Translate probabilistic results into an engineering workflow: collect measurements, compare competing hypotheses, inspect what evidence would change the decision.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Thesis | 2009 MIT M.Eng. | Bayesian networks for highly expert-involved diagnosis domains |
| NetApp | Storage performance / platform | Applied probabilistic reasoning and worked on storage infrastructure |
| Public records | Selected patents | Virtualized data alignment and storage monitoring |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Consult the thesis for exact formalism and evaluation. Distinguish structural assumptions, parameter estimates and independent evidence.
- Measure calibration and diagnostic accuracy on held-out cases; compare to expert rules and simple baselines. Stress test missing observations and changed workloads.
- Preserve reproducibility and model limitations when applying a diagnosis system to an operational environment.

## Limitations and failure modes

The thesis is archival research and the career summary is high-level. It does not report new benchmark results or proprietary implementation details.

## Next experiment or documentation task

Link the public thesis to the modern throughline: uncertainty-aware decision systems, evidence collection, evaluation and operational use.

## Evidence and references

- [MIT thesis](https://dspace.mit.edu/entities/publication/5ec81a82-87a7-45a4-bd74-ef3375ed4389)
- [Storage monitoring patent](https://patents.justia.com/patent/9231957)
- [Virtualized data alignment patent](https://patents.justia.com/patent/9280289)
