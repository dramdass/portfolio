# Bayesian diagnosis and storage infrastructure (engineering notes)

**Context:** MIT thesis, 2009 · NetApp, Jun 2008–Apr 2014

**My role:** Master's researcher; later senior software engineer

[Case study and diagram](../case-studies/bayesian-diagnosis.md) · [Diagram source](../diagrams/bayesian-diagnosis.dot)

## Archived technical problem

Problems in complex storage systems may have multiple possible causes and little training data for each. The thesis examines deriving Bayesian-network parameters from expert domain knowledge in a way that controls the human elicitation burden. A Bayesian network represents dependencies and conditional probabilities, allowing inference about diagnoses under uncertain evidence.

The MIT thesis documents the formal model, elicitation methods and experiments.

My subsequent platform work involved cloud storage, virtualized data alignment and storage monitoring/control. Patent records provide separate evidence of inventions and co-inventorship. They do not establish that the thesis model was deployed in those products.

## Sources

- [MIT thesis record, 2009](https://dspace.mit.edu/entities/publication/5ec81a82-87a7-45a4-bd74-ef3375ed4389)
- [Storage monitoring patent](https://patents.justia.com/patent/9231957)
- [Virtualized data alignment patent](https://patents.justia.com/patent/9280289)
- [Case study](../case-studies/bayesian-diagnosis.md)
