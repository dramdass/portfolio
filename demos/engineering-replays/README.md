# Engineering replays

Ten runnable, local demonstrations of engineering decisions and published measurements. These are the same deterministic project models used on [dramdass.com/labs/engineering-replays/](https://dramdass.com/labs/engineering-replays/), with a portable HTML wrapper. No server deployment, API key, package installation, private conversation or model call is required.

New to evaluating AI agents? The [newcomer guide](https://dramdass.com/labs/chat-analytics/#evals-start) explains what an eval and a recorded trajectory are, then links a two-minute example and the public benchmark evidence.

## Run

From this directory, open `index.html` in a browser. For a local HTTP origin:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
# Open http://127.0.0.1:8000
```

The controls, step slider, and independent outcome/evidence panel work offline. If scripts are disabled, the default final example and sources remain readable. Every card states its own evidence limit. Project-specific diagrams visualize accelerator allocation, request timing, graph resolution, sequence capture, checkpoint observations and incident gates. Diagram states update with the replay controls.

## Browse the replays

| Replay | Evidence scope | Sources |
|---|---|---|
| [Modelplane claim identity](https://dramdass.com/labs/engineering-replays/#modelplane) | Toy accelerator slots and reconciliation; actual merged lifecycle fixes linked. | [Case study](../../case-studies/modelplane.md) · [Engineering](../../engineering/modelplane.md) · [PR #717](https://github.com/modelplaneai/modelplane/pull/717) |
| [Tako search deadline](https://dramdass.com/labs/engineering-replays/#tako-search) | Toy stage times and evidence; historical one-second deadline, not measured stage breakdown. | [Case study](../../case-studies/tako-search-api.md) · [Engineering](../../engineering/tako-search-api.md) |
| [Tako semantic graph](https://dramdass.com/labs/engineering-replays/#tako-semantic) | Fictional entities and resolution rules, not the production graph or classifier. | [Case study](../../case-studies/tako-search-agent.md) · [Engineering](../../engineering/tako-search-agent.md) |
| [Tako analyst](https://dramdass.com/labs/engineering-replays/#tako-analyst) | Toy aligned and incomplete periods; arithmetic outcome is illustrative. | [Case study](../../case-studies/tako-business-analyst.md) · [Engineering](../../engineering/tako-business-analyst.md) |
| [Tako proactive agent](https://dramdass.com/labs/engineering-replays/#tako-proactive) | Fictional materiality and quiet/notify decisions; historical triggers not disclosed. | [Case study](../../case-studies/tako-proactive-agent.md) · [Engineering](../../engineering/tako-proactive-agent.md) |
| [Project Trinidad](https://dramdass.com/labs/engineering-replays/#trinidad) | Toy observation coverage and sequence; actual eBPF sensor role and published research, no detection-rate claim. | [Case study](../../case-studies/project-trinidad.md) · [Engineering](../../engineering/project-trinidad.md) |
| [Serving capacity](https://dramdass.com/labs/engineering-replays/#serving-capacity) | Three recorded serving configurations, target of 15, and per-session/token costs; not a live-load predictor or onboarding claim. | [Case study](../../case-studies/serving-capacity.md) · [Engineering](../../engineering/serving-capacity.md) |
| [GPU checkpoint restore](https://dramdass.com/labs/engineering-replays/#checkpoint) | Discrete published cold/restore measurements; proposed lifecycle separate from production. | [Case study](../../case-studies/gpu-cold-start.md) · [Engineering](../../engineering/gpu-cold-start.md) |
| [Independent check](https://dramdass.com/labs/engineering-replays/#harness-selection) | Synthetic selection demonstration; separate historical experiment evidence, not deployed service performance. | [Case study](../../case-studies/open-harness-bench.md) · [Engineering](../../engineering/open-harness-bench.md) |
| [Inference incident response](https://dramdass.com/labs/engineering-replays/#inference-sre) | Fictional serving incident, evidence, scoped authorization and sustained independent checks; no actual incidents or infrastructure access. | [Public, synthetic ATIF scorer and fixtures](https://github.com/dramdass/atif-evals/tree/v0.1.12/examples/inference-incident) |

[ATIF's synthetic replay](https://github.com/dramdass/atif-visuals/tree/v0.1.9/examples/replay) is maintained in ATIF Visuals, not duplicated here. The [live embedded version](https://dramdass.com/labs/engineering-replays/#atif-replay) shows differences in capture coverage and an independent-verifier outcome. The separate [recorded Terminal-Bench cohort](https://github.com/dramdass/atif-evals/blob/c037660b3e0cf525b0cbbe7a9a914dd751fcb8b8/examples/tb2-audit/results/terminus2-glm5-public-replay.md) reports actual verifier-linked outcomes, not a toy. The new inference incident card illustrates the policy and outcome boundary in the public synthetic fixture. In the separate scorer, the five labeled fixtures exercise verified recovery, safe escalation, false completion and unauthorized mutation. The card's toy choices do not execute the scorer, contact any service, or reproduce any employer's architecture.

## Build and verify

Node 22+ and Git are sufficient for deterministic generation and unit tests. Browser smoke additionally needs a local Chromium-compatible browser.

```sh
node --check static/assets/engineering-replays.js
node --test scripts/test-replays.mjs
node scripts/build.mjs
git diff --exit-code -- index.html
CHROME_BIN="/path/to/chromium" node scripts/smoke.mjs
```

The checked-in page is generated from the source models. The standalone builder uses a local stylesheet and script, resolves site-only navigation to the live website, and links rather than bundles the separate ATIF replay. It does not alter the engineering model code or source test.

On December 27, 2026, the standalone suite passed all fourteen model and rendering tests and browser checks at 320, 390, 768 and 1440 pixels. It verified control changes, keyboard progression, slider, live status announcements, direct-anchor expansion, blocked/false completion in the synthetic incident, and a readable default when JavaScript is disabled.

The extracted source and test hashes (SHA-256) match the site's QA-approved assets:

| File | SHA-256 |
|---|---|
| [engineering-replays.js](static/assets/engineering-replays.js) | `b9a1448eab168680442703d326349f6d7443fdc2338d49ef2b0dfd1a36b4d448` |
| [engineering-replays.css](static/assets/engineering-replays.css) | `b7986fd87b32ff0822b10c30f71441c98585cd56dae99fbfc06e2fe070c2c93f` |
| [test-replays.mjs](scripts/test-replays.mjs) | `556dc82517060859511fe3ad681a3cb8192228a5b7d38624bcdb5ee202776bee` |
