# Authorization-aware retrieval

**Context:** Personal public prototype · December 2023

I explored authorization before retrieval in a document question-answering
application. A model cannot reliably enforce access policy after it receives
restricted text. The retrieval layer must apply policy before supplying
context to the model.

The Streamlit prototype labels document chunks as internal, restricted or
confidential. For each simulated user claim, it constructs a Chroma retriever
with a classification metadata filter. The authorized retrievers feed a
LangChain ensemble and then the QA chain.

```mermaid
flowchart LR
  D[Documents and classification labels] --> C[Chroma index]
  U[User claim] --> R[Per-claim metadata filtered retrievers]
  C --> R
  R --> E[Ensemble retriever]
  E --> Q[Retrieval QA]
```

The interesting boundary is the filter, not a prompt instructing the model to
keep documents secret. The experiment predates my later production data-agent
work.

This is a prototype, not a verified access-control system. Claims are entered
by the user, not issued by an identity provider. The public version also has
incomplete ingestion across classifications and empty-claim handling. A
production design would derive normalized claims from trusted identity,
enforce tenant and document authorization at query time, and test forbidden
retrieval and policy changes against the actual index.

[Source at December 12, 2023 commit](https://github.com/dramdass/langchain-rbac-ask-the-doc/blob/bb05980701add00fd0ec63960f0f9ac6fa4d7e62/streamlit_app.py) · [Repository](https://github.com/dramdass/langchain-rbac-ask-the-doc)
