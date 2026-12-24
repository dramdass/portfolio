# Bayesian diagnosis and storage infrastructure

**Context:** MIT thesis, 2009 · NetApp, Jun 2008–Apr 2014

**My role:** Master's researcher; later senior software engineer

As an MIT M.Eng. researcher at NetApp, I studied a problem that still matters in applied AI: how to build a probabilistic diagnostic system when labeled incidents are rare but domain experts understand the machinery.

My 2009 thesis proposed a methodology to use and augment expert estimates to derive the quantitative parameters of Bayesian networks. The aim was to balance expert involvement and modeling complexity rather than force a choice between hand-written diagnostic rules and a data-hungry learned model. Samuel Madden and Swaminathan Ramany advised the work.

I later moved to the platform team at NetApp, where I helped build an early cloud storage device. The research and the infrastructure work were distinct career stages, and selected storage patents document the latter. This is a real archival research project, not a claim that the modern LLM methods described elsewhere were involved.

## Separate model structure, evidence and conditional probabilities

A Bayesian diagnosis network represents dependencies between possible faults and observations. Asking experts to supply conditional probabilities for every combination of parent conditions is expensive; incident logs may be too sparse to estimate them independently. My master's research tackled the parameter elicitation problem, using expert knowledge to derive quantitative estimates while reducing the amount of manual assessment.

The structure can be debated independently of the parameter estimates, and inference conditions on available observations rather than making an absolute diagnosis with incomplete evidence. The [MIT archive](https://dspace.mit.edu/entities/publication/5ec81a82-87a7-45a4-bd74-ef3375ed4389) is the primary source for the actual methodology and experimental details. My subsequent NetApp engineering and patents document separate storage systems work; they do not establish deployment of the exact thesis model.

## Architecture and evidence

![Bayesian diagnosis | combine expertise and evidence](../diagrams/bayesian-diagnosis.svg)

*Logical reconstruction of the thesis method; no historical diagnostic engine accuracy or deployment claim.* [Diagram source](../diagrams/bayesian-diagnosis.dot).


## Sources and related work

- [MIT thesis record, 2009](https://dspace.mit.edu/entities/publication/5ec81a82-87a7-45a4-bd74-ef3375ed4389)
- [Storage monitoring patent](https://patents.justia.com/patent/9231957)
- [Virtualized data alignment patent](https://patents.justia.com/patent/9280289)
- [Engineering deep dive](../engineering/bayesian-diagnosis.md)
