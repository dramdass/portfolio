# Formal verification of AI system contracts

I use executable specifications and proof assistants to check behavior that example-based tests miss: concurrent changes, retries, stale approvals, pricing invariants, and recovery. The public TLA+ models and Lean 4 proofs below state what each artifact checks and where runtime tests are still required.

| System | Property | Evidence |
|---|---|---|
| [Modelplane checkpoint recovery](gpu-cold-start.md) | Restore only on compatible nodes. A failed key does not loop, and serving resumes or starts cold. | [Proposed TLA+ lifecycle, TLC over 2.6 million states](https://github.com/modelplaneai/modelplane/pull/747) |
| [OutcomeRouter escrow settlement](agent-evals.md) | A leaked secret is never paid, each run settles at most once and the daily budget is never breached. Every reservation is eventually released. | [SettlementEscrow.tla](https://github.com/OutcomeRouter/open/blob/main/formal/SettlementEscrow.tla) and [checker](https://github.com/OutcomeRouter/open/blob/main/formal/check_escrow.py): 17,846 distinct states and a 5-step counterexample without the secret-veto and reservation guards. |
| OutcomeRouter pricing and balance proofs | Split conservation, exact-change settlement, nonnegative credit balances, and bounded fee monotonicity hold over unbounded integers. | [OutcomeRouterPricing.lean](https://github.com/OutcomeRouter/open/blob/main/formal/OutcomeRouterPricing.lean): 42 machine-checked Lean 4 theorems (0 `sorry`). |
| OutcomeRouter clarification | Evidence must match tenant scope and current revision, and effects occur at most once. | [TLA+ model](https://github.com/OutcomeRouter/open/blob/main/formal/Clarification.tla) and [guard-removal checks](https://github.com/OutcomeRouter/open/blob/main/formal/check_clarification.py): 121 distinct states with all guards. |

## Counterexamples from guard removal

In OutcomeRouter, an approval on version one can become stale after a user revises a contract. If settlement reuses the old approval, it pays against a contract the user did not approve. In `Settlement.tla`, removing the version guard (`SettlementNoGuard.cfg`) produces that counterexample. In `SettlementEscrow.tla`, TLC checked safety and liveness (`Liveness_ReservationsFinalize`) across 17,846 distinct states. Removing the secret-veto and atomic reservation guards in `SettlementEscrowNoGuard.tla` produces a 5-step counterexample. A separate clarification model checks scope, revision, and repeat effects over 121 distinct states, producing counterexamples after 13, 23, and 26 states when you drop each guard.

For Modelplane, checkpoint recovery is a full lifecycle rather than a faster loader. The design checks node compatibility and records failed restore keys before falling back to a normal cold start. The model checks safety and eventual service properties. That integration PR remained open at the time of writing. Independently, the workshop measured three successful restores.

## Lean 4 proofs and formal planning for AI agents

Beyond bounded state-space checking in TLA+, `OutcomeRouterPricing.lean` proves 42 pricing, split, and balance-conservation theorems in Lean 4 across unbounded integers rather than within TLC's finite bounds.

I am also building a planning skill for AI coding agents (in progress, not yet publicly released). Before editing production code, the workflow verifies state machines, concurrency boundaries, and migrations with finite-state checks, TLA+ (TLC), and Lean 4.

## Evidence and scope

The TLA+ models and Lean 4 theorems verify the written models and arithmetic contracts. Production code still requires runtime tests against the same invariants. The formal planning skill for agents remains unpublished work in progress.

- [OutcomeRouter formal specifications and Lean 4 proofs](https://github.com/OutcomeRouter/open/tree/main/formal)
- [Modelplane checkpoint integration proposal](https://github.com/modelplaneai/modelplane/pull/747)
- [Modelplane experiment and engineering notes](../engineering/gpu-cold-start.md)
- [OutcomeRouter engineering notes](../engineering/agent-evals.md)
