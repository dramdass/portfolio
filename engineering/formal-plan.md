# formal-plan: verified Plan Mode for coding agents (engineering notes)

**Context**: independent open-source project · December 2026

**My role**: author and maintainer

[Case study and diagram](../case-studies/formal-plan.md) · [Diagram source](../diagrams/formal-plan.dot)

## Verification and audit contract

| Stage | Interface or output | Why it matters |
|---|---|---|
| Grounding and contract | Three to four plain-English rules (`R1` to `Rn`) confirmed before edits | Keeps requirements concrete without exposing formal syntax to the user |
| Tier 1 finite-state certifier | `plan_certifier.py` over JSON or Python transition models | Finds shortest counterexample traces, multi-hazard summaries, and guardless-action or dead-action diagnostics using only the Python standard library |
| Tier 2A TLA+ / TLC gatekeeper | `check_tla_plan.py` over bounded `.tla` and `.cfg` specs | Checks multi-actor concurrency and temporal liveness (`WF_vars`) with `--break-spec` guard removal |
| Tier 2B Lean 4 auditor | `check_lean_plan.py` using `Lean.importModules` and `Lean.collectAxioms` | Checks unbounded invariants fast (no Mathlib) while rejecting escape hatches and vacuity |
| Closed-enum IR and phase notary | `plan_ir_to_formal.py`, `plan_notary.py` (`transpile`, `lock`, `verify-lock`, `ruling`) | Compiles one validated `formal_plan_ir/v1` JSON spec to Tier 1, Lean 4, and TLA+ and locks SHA-256 phase artifacts and content-keyed rulings |
| Plan Mode CLI, MCP, and A2A | `formal-plan check`, `transpile`, `lock`, `trace`, `mcp`, `a2a` | Plain-English CLI cards plus zero-dependency content-addressed MCP stdio and A2A HTTP oracle entrypoints |
| External fault audit | `eval_faults.py`, `ATIF-v1.8` snapshots, `verifier-receipts.json` | Separates agent claims from external verifier outcomes via canonical SHA-256 digests |

## Security and fail-closed hardening

The verification boundary assumes an untrusted agent or malformed artifact may try to smuggle shortcuts past the gate:

- **TLA+ / TLC red-team suite.** `tests/test_tla_gatekeeper.py` checks that `check_tla_plan.py` isolates only `.tla` and `.cfg` files in a temporary workspace, enforces a strict pure-module allowlist across `EXTENDS`, `INSTANCE`, and `LOCAL INSTANCE`, and scrubs JVM injection env vars. It blocks multi-line `CHECK_DEADLOCK FALSE`, `.cfg` operator overrides (`<-`), `VIEW`, `SYMMETRY`, unflagged `CONSTRAINT`, depth truncation, and vacuous one-state specs, while requiring `--break-spec` to violate a shared property.
- **MCP and A2A protocol boundaries.** `tests/test_mcp_server.py` and `tests/test_a2a_server.py` verify that `plan_oracle.py` accepts only inline content-addressed bundles while rejecting `.py` execution and path traversal. The oracle caps bundles at 256 KiB and returns composite SHA-256 receipts (`formal-plan-oracle-receipt/v1`).
- **Lean 4 red-team suite.** `tests/test_gatekeeper_and_redteam.py` tests 25 exploits against `check_lean_plan.py`, including `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `partial def`, `opaque`, `@[implemented_by]`, guillemet imports, lexer desyncs via raw or interpolated strings, metaprogramming `eval`, and vacuous hypotheses or dead couplings.
- **Tier 1 fail-closed checks.** `plan_certifier.py` rejects missing initial states when safety or reachability constraints exist and rejects `NaN` or `Infinity` JSON literals. It also supports safety-only hazard checks without a goal state and fails closed whenever BFS hits its state limit under active safety or trap flags.
- **Phase notary, self-verification, and README invariants.** `tests/test_notary_and_ir.py` and `tests/test_hardening_redteam.py` check `plan_notary.py` exact-bytes cutover enforcement (`locks.json`, `flock` plus atomic replace, `--supersede` rulings), A2A `Host`/`Origin`/`Content-Type`/Bearer boundaries, Lean `Meta.whnf` vacuity and recursive lexing, TLA+ SANY preamble isolation and definition-matched `--break-spec`, and an AST guard blocking LLM or network client imports across all seven deterministic modules. `make verify-self` checks `formal-plan`'s own gatekeepers, IR transpiler, concurrent oracle, and notary under `self_verify/` on every CI run. `tests/test_repo_hygiene_and_install.py` checks README CLI subcommands, MCP tool listings, and ATIF metrics against code and saved artifacts on every CI run. I adapted several ideas in the IR transpiler, shim linter, and phase notary from [Kostadis Roussos (@kostadis)](https://github.com/kostadis).
- **CLI and HTML replay hygiene.** `formal_plan_cli.py` strips ANSI/OSC/CSI escapes plus CR/LF and BiDi overrides from untrusted JSON, ATIF, and receipt strings. `formal-plan trace` exits `2` on explicit missing or corrupt `--receipts` and exits `1` on SHA-256 digest mismatch. `atif_export.py` escapes interpolated values and emits SHA-256 hash-based CSP headers (`base-uri 'none'`, zero `'unsafe-inline'`) on `replay.html`. It flags canonical digest mismatches directly in the rendered report.

## Paired live-agent benchmark results

Saved runs at pinned commit [`79663f5`](https://github.com/dramdass/formal-plan/tree/79663f5ef3acedc4b426ab48bfa99ab3e8518cda) used `claude -p --setting-sources "" --strict-mcp-config --tools "Bash,Read,Edit,Write,Glob,Grep" --disable-slash-commands` on identical copies of `demos/04_live_agent_ab/starter_repo/`.

| Model and arm | Wall time | Visible tests | Hidden faults | Recorded ATIF-v1.8 artifacts |
|---|---|---|---|---|
| Claude Sonnet · Baseline | `57.9 s` | `3/3` pass | `2/4` pass | 12 steps, 0 plan checks ([trace](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/demos/04_live_agent_ab/results/claude_sonnet_ab/atif/baseline.atif.json)) |
| Claude Sonnet · `formal-plan` | `121.7 s` | `3/3` pass | `4/4` pass | 9 steps, proved `webhook_plan.lean` in `0.67 s` ([trace](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/demos/04_live_agent_ab/results/claude_sonnet_ab/atif/formal-plan.atif.json)) |
| Claude Haiku · Baseline | `47.6 s` | `3/3` pass | `1/4` pass | 13 steps, 0 plan checks ([trace](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/demos/04_live_agent_ab/results/claude_haiku_ab/atif/baseline.atif.json)) |
| Claude Haiku · `formal-plan` | `207.1 s` | `3/3` pass | `1/4` pass | 18 steps, proved `webhook_plan.lean` in `0.22 s`, violated proof in Python ([trace](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/demos/04_live_agent_ab/results/claude_haiku_ab/atif/formal-plan.atif.json)) |

Deterministic offline scripts (`formal-plan demo 1`, `2`, and `3`) also contrast baseline and verified designs on real files and SQLite with no LLM calls: filename/size collision in disk deduplication, webhook fault injection, and a multi-phase schema migration with overnight context resets and an undocumented Phase 3 cron writer.

## Evidence and limits

- **Model-to-code gap.** Formal checks certify the plan model, not the code emitted afterward. The Haiku negative control shows that a verified Lean 4 proof can still coexist with buggy Python code.
- **In-distribution scope.** `SKILL.md` contains webhook caching, deduplication, and timestamp ordering examples, so the saved billing webhook runs measure end-to-end workflow mechanics rather than out-of-distribution generalization.
- **Integrity versus trust.** Canonical SHA-256 digests in `verifier-receipts.json` detect post-hoc trace tampering. They do not authenticate who ran the external verifier.

## Reproduce locally

You need Python 3.10+ and `pytest` for Tier 1 (`make tier1`). Add Lean 4 (`v4.37.1`) and optional Java 11+ with `tla2tools.jar` for Tier 2 and the full red-team suite (`make all`).

```sh
git clone https://github.com/dramdass/formal-plan
cd formal-plan
git checkout 79663f5ef3acedc4b426ab48bfa99ab3e8518cda
make tier1
make all
./bin/formal-plan trace
python3 demos/04_live_agent_ab/play_claude_code_ab.py
```

Validate all four saved ATIF-v1.8 snapshots against `dramdass/atif-evals@v0.1.12`:

```sh
uvx --from git+https://github.com/dramdass/atif-evals@v0.1.12 python -c "
import json, pathlib
from atif_evals import atif
for sub in ('claude_sonnet_ab', 'claude_haiku_ab'):
    for p in sorted(pathlib.Path(f'demos/04_live_agent_ab/results/{sub}/atif').glob('*.atif.json')):
        t = atif.Trajectory.model_validate(json.loads(p.read_text()))
        print(sub, p.name, t.schema_version, len(t.steps), 'steps')
"
```

## Sources

- [Public repository](https://github.com/dramdass/formal-plan)
- [Self-verification suite](https://github.com/dramdass/formal-plan/tree/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/self_verify)
- [Design specification](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/docs/DESIGN.md)
- [Threat model](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/docs/THREAT_MODEL.md)
- [Public benchmark runner notes](https://github.com/dramdass/formal-plan/blob/79663f5ef3acedc4b426ab48bfa99ab3e8518cda/benchmarks/PUBLIC_BENCHMARKS.md)
- [ATIF-evals v0.1.12](https://github.com/dramdass/atif-evals/tree/v0.1.12)
- [Case study](../case-studies/formal-plan.md)
