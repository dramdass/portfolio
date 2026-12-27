# formal-plan: verified Plan Mode for coding agents

**Context**: independent open-source project · December 2026

**My role**: author and maintainer

In Plan Mode, coding agents write fluent prose checklists that still hide failure modes such as duplicate charges after cache eviction, out-of-order updates, and lost writes on crash. Existing unit tests miss the same bugs because they exercise happy paths rather than fault sequences.

I built [formal-plan](https://github.com/dramdass/formal-plan) as an agent skill and CLI (`formal-plan`) for Claude Code, Codex, and Antigravity. Before editing code, the agent reads the repository and proposes three to four plain-English safety rules for user confirmation. Once confirmed, it checks its draft plan silently in the background. Users approve a short summary of counterexamples caught and fixed without writing or reading formal notation.

## Verification tiers behind a plain-English gate

**Tier 1 (zero-dependency Python finite-state certifier).** Searches reachable states in a JSON or Python transition model for hazards and dead-end traps, returning shortest concrete counterexample traces plus guardless-action ("shim") and dead-action diagnostics before touching source files. The certifier fails closed on missing initial states, invalid metadata, and truncated BFS frontiers.

**Closed-enum IR transpiler and phase notary.** One validated `formal_plan_ir/v1` JSON spec (`formal-plan transpile`) compiles into Tier 1 BFS, flat-state bare-core Lean 4 with kernel-verified trace induction, and TLA+ with a coupled naive `--break-spec`. Between phases, `formal-plan lock` and `formal-plan verify-lock` record SHA-256 digests (`locks.json`) and content-keyed design rulings (`rulings.jsonl`), refusing edits if verified artifacts drift. I adapted ideas for closed-enum IR transpilation, flat-state Lean encoding, shim linting, and hash-locked phase cutover from [Kostadis Roussos (@kostadis)](https://github.com/kostadis).

**Tier 2A (optional TLA+ / TLC concurrency gatekeeper).** Checks multi-actor interleavings, lease failover, and temporal liveness under weak fairness (`WF_vars`, `<>/~>`) in an isolated `.tla`/`.cfg`-only temp workspace with scrubbed JVM environment variables. It enforces a strict standard-module allowlist across `EXTENDS`, `INSTANCE`, and `LOCAL INSTANCE`, blocks `.cfg` operator overrides and unflagged constraints, and requires `--break-spec` to violate a shared invariant or temporal property.

**Tier 2B (optional bare-core Lean 4 kernel auditor).** Checks unbounded invariants over arbitrary balances, timestamps, and sequence numbers without Mathlib (`0.2` to `0.7 s` compile on Apple Silicon). An isolated `Lean.importModules` and `Lean.collectAxioms` auditor rejects escape hatches (`sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `partial def`, `opaque`, `extern`, metaprogramming) and vacuous theorems across a 25-case CI red-team suite.

[Runnable architecture and reproduction commands](../engineering/formal-plan.md#reproduce-locally) walk through the local CLI checks, deterministic demos, and ATIF-v1.8 trajectory verification.

## Paired Claude Code A/B runs and ATIF-v1.8 receipts

To test the workflow on live agent runs rather than hand-crafted scripts, the repository includes an isolated A/B harness for refactoring a billing webhook service (`demos/04_live_agent_ab/`). Both arms copy the same starter repo and receive the same non-interactive prompt with external MCP servers disabled. The `formal-plan` arm gets an isolated copy of `skills/formal-plan/` and `bin/formal-plan` on `PATH` with no access to `demos/` or the external grader.

After each arm finishes, `eval_faults.py` injects four external faults outside the workspace. The suite tests Redis eviction with webhook retry and warm-cache invalidation, out-of-order status delivery, same-second sequence tie-breaking, and a mid-transaction SQLite abort followed by worker restart.

- **Claude Sonnet.** Baseline passed `3/3` visible unit tests (`57.9 s`) but failed `2/4` external faults after removing `processed_events`, double-charging `$100` on Redis flush plus retry and losing `$50` on DB crash after HTTP 200. With `formal-plan`, Sonnet proved `webhook_plan.lean` (`R1` to `R5`, `0.67 s` compile) before editing code, kept a durable SQLite inbox alongside Redis, and passed `4/4` external faults (`121.7 s`).
- **Claude Haiku (negative control).** Baseline passed `1/4` external faults (`47.6 s`). With `formal-plan`, Haiku proved `webhook_plan.lean` in `0.22 s` yet still emitted Python code that violated its own proof (`1/4` faults, `207.1 s`).

Saved runs export [ATIF-v1.8 trajectories](https://github.com/dramdass/formal-plan/tree/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/demos/04_live_agent_ab/results/claude_sonnet_ab/atif) validated against [ATIF-evals v0.1.12](https://github.com/dramdass/atif-evals/tree/v0.1.12), with external `verifier-receipts.json` joined by `sha256-python-canonical-json-v1`. Both `formal-plan trace` and the static SHA-256 CSP-hardened HTML replay detect tampered digests and fail closed.

## Evidence and limits

A plan check tests the assumptions encoded in the agent's model, not the Python or Go code emitted afterward. The Haiku negative control shows that proving a plan invariant does not ensure compliant code generation on weaker models.

`skills/formal-plan/SKILL.md` includes webhook caching, deduplication, and timestamp ordering among its built-in examples. Treat the saved Claude Code billing webhook runs as an in-distribution live-agent demonstration rather than an out-of-distribution generalization benchmark.

## Architecture

![formal-plan | verified Plan Mode gate and ATIF audit](../diagrams/formal-plan.svg)

*Confirm plain-English rules, catch broken draft plans with finite-state counterexamples or Lean 4 kernel checks, and audit emitted runs through external ATIF-v1.8 verifier receipts.* [Diagram source](../diagrams/formal-plan.dot).

## Sources

- [Public repository](https://github.com/dramdass/formal-plan)
- [Pinned hardened revision](https://github.com/dramdass/formal-plan/tree/79663f5ef3acedc4b426ab48bfa99ab3e8518cda)
- [Self-verification suite](https://github.com/dramdass/formal-plan/tree/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/self_verify)
- [Design document](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/docs/DESIGN.md)
- [Threat model](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/docs/THREAT_MODEL.md)
- [Live A/B protocol and ATIF artifacts](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/demos/04_live_agent_ab/README.md)
- [Engineering notes](../engineering/formal-plan.md)
