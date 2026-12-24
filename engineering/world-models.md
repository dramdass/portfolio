# What should a world model remember? — Engineering document

**Context:** Independent research · work in progress · 2026

**My role:** Independent research exploration

Independent working research, unpublished. Hypotheses and experiment designs below are not settled results or claims of novelty.

## System boundary and architecture

Conceptual flow:

1. Partial observation history
2. Bounded memory writer
3. Current goal and action budget
4. Probe / reread or commit
5. Reward and decision regret

## Design choices and trade-offs

- Treat memory and recovery as a joint problem. A probe costs actions, time and possibly changes state; the meaning of affordability should include the consequences of the recovery action, not only compressibility.
- Separate the observation interface from the latent answer. Ask whether visually indistinguishable environments require different decisions; avoid interpreting successful identification as successful control.
- Test factorized and recurrent/predictive approaches with comparable information and navigation. Report exact constraints and label supplied structure vs. learned representation.
- Prefer a clear falsifier over a grand theoretical claim. Where positive results depend on a scaffold or timeout chosen from development data, distinguish the mechanical effect from the proposed learning principle.

## Measurement and delivery evidence

| Dimension | Setup / scope | Observation |
|---|---|---|
| Question | What must be retained? | Decision-relevant distinctions vs. details that may be reacquired |
| Confound | Supplied scaffolding / privileged structure | Identification gains do not necessarily yield more successful decisions |
| Evaluation priority | Unscaffolded tests under real action and clock limits | Compare against recency and strong recurrent baselines; retain negative results |

## Verification and reproduction plan

Checks to reproduce or extend the work, not represented as completed unless documented.

- Construct disjoint held-out compositions and independently generated environments. Track clears, decision regret, action count, wall time, recovery failures and generalization, not just state identification.
- Compare full-history, recency, recurrent and fixed-probe baselines under equal computation and observation budgets. Test relaxed vs. tight clocks without selecting the test threshold on the outcome.
- Ablate privileged rule interfaces, shared navigation and supplied factorization. Analyze negative results and counterexamples in which forgetting is technically feasible but costs more than retaining information.

## Limitations and failure modes

Working manuscript and critique are not public or accepted. This portfolio does not report a new trained world model, accepted theorem, or unverified performance improvement. Detailed methods and results need the author's release decision.

## Next experiment or documentation task

A preregistered held-out benchmark with real budgeted recovery and independently matched baselines; advance only if it discriminates the hypothesis.

## Evidence and references

Private draft research; no public paper included.
