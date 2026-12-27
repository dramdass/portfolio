# Bayesian diagnosis and storage infrastructure

MIT M.Eng. thesis (2009) and NetApp (Jun 2008 to Apr 2014) · Master's researcher and senior software engineer

[Case study](../case-studies/bayesian-diagnosis.md) · [Diagram spec](../diagrams/specs/bayesian-diagnosis.json)

![Bayesian diagnosis combining expert knowledge with sparse evidence](../diagrams/bayesian-diagnosis.svg)

## Thesis problem

Complex storage failures often involve overlapping root causes with scarce labeled failure data for each fault class. My MIT EECS Master's thesis examines how to derive conditional probability parameters for a Bayesian network from domain experts while capping manual elicitation effort. Conditioning the resulting dependency graph on observed symptoms produces a ranked diagnostic posterior under uncertainty.

The archived MIT thesis holds the complete formal model, elicitation algorithms, and experimental results.

## Later NetApp systems work

At NetApp, I worked on cloud storage, virtualized data alignment, and storage monitoring and control systems. Granted co-invented patents cover storage monitoring ([US9231957](https://patents.justia.com/patent/9231957)) and virtualized data alignment ([US9280289](https://patents.justia.com/patent/9280289)) as separate invention records. Those filings document co-inventorship without establishing that the thesis model deployed inside those products.

## Sources

- [MIT thesis record, 2009](https://dspace.mit.edu/entities/publication/5ec81a82-87a7-45a4-bd74-ef3375ed4389)
- [Storage monitoring patent (US9231957)](https://patents.justia.com/patent/9231957)
- [Virtualized data alignment patent (US9280289)](https://patents.justia.com/patent/9280289)
- [Case study](../case-studies/bayesian-diagnosis.md)
