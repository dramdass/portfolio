# Formal verification of AI system contracts

I use executable specifications to check system behavior that is difficult to
cover with example-based tests: concurrent changes, retries, stale approvals
and recovery. These two public projects show what the models establish and
where the implementation still needs testing.

| System | Property | Evidence |
|---|---|---|
| [Modelplane checkpoint recovery](gpu-cold-start.md) | Restore only on compatible nodes; a failed key does not loop; serving eventually resumes or starts cold | [Proposed TLA+ lifecycle, TLC over 2.6 million states](https://github.com/modelplaneai/modelplane/pull/747) |
| [OutcomeRouter settlement](agent-evals.md) | Payment follows passing checks, approval binds to the current contract version, and settlement occurs at most once | [TLC result: 90 distinct states; counterexample without version guard](https://github.com/OutcomeRouter/open/blob/main/formal/results.txt) |
| OutcomeRouter clarification | Evidence must match tenant scope and current revision; effects occur at most once | [TLA+ model](https://github.com/OutcomeRouter/open/blob/main/formal/Clarification.tla) and [guard-removal checks](https://github.com/OutcomeRouter/open/blob/main/formal/check_clarification.py), reproduced Dec 24: 121 distinct states with all guards |

## What the counterexamples reveal

For OutcomeRouter, approval on version one can become stale after a user revises
a contract. If settlement uses the old approval, it can pay against a contract
the user did not approve. Remove the version check from the bounded model and
TLC produces that sequence. With the guard in place, TLC found no invariant
violation across the stated bounds. A related clarification model checks scope,
revision and repeat effects separately, with a script that tests removal of
each guard. I reran the public checker on Dec 24, 2026 with TLC 2.19: all guards held over 121 distinct states. Removing the scope, revision or at-most-once guard produced its corresponding counterexample after 13, 23 and 26 distinct states respectively.

For Modelplane, checkpoint recovery is a lifecycle rather than a faster loader.
The design checks node compatibility, remembers failed restore keys, and
allows a normal cold start. The model checks safety and eventual service
properties. The proposed integration was open when this case study was written;
the workshop also measured three successful restores independently.

## Evidence and scope

The models describe bounded designs, not the deployed code. State counts are
specific to the chosen model and bounds. The next engineering step is to test
implementation behavior against the same properties.

- [OutcomeRouter formal specifications](https://github.com/OutcomeRouter/open/tree/main/formal)
- [Modelplane checkpoint integration proposal](https://github.com/modelplaneai/modelplane/pull/747)
- [Modelplane experiment and engineering notes](../engineering/gpu-cold-start.md)
- [OutcomeRouter engineering notes](../engineering/agent-evals.md)
