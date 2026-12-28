import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {runInNewContext} from 'node:vm'
const source=readFileSync(new URL('../static/assets/engineering-replays.js',import.meta.url),'utf8')
const replays=runInNewContext(source+';EngineeringReplays')
const final=(id,config={})=>replays.compute(id,config,999)
const metric=(frame,name)=>frame.metrics.find(m=>m.label===name)?.value

test('claim identity and capacity distinguish serving from desired readiness',()=>{
 assert.equal(final('modelplane',{identity:'hash',capacity:'16'}).outcome,'New layout converged')
 assert.equal(metric(final('modelplane',{identity:'hash',capacity:'16'}),'Serving copies'),'2 × 4')
 assert.equal(final('modelplane',{identity:'reuse',capacity:'16'}).outcome,'Immutable claim mismatch')
 assert.equal(metric(final('modelplane',{identity:'reuse',capacity:'16'}),'Current generation'),'Not ready')
 assert.equal(final('modelplane',{identity:'hash',capacity:'8'}).outcome,'Replacement pending')
 assert.equal(metric(final('modelplane',{identity:'hash',capacity:'8'}),'Serving copies'),'1 × 8 (old)')
})
test('search deadline and evidence validity are independent conditions',()=>{
 assert.equal(final('tako-search',{path:'fast',deadline:'1000'}).outcome,'Grounded answer before cutoff')
 assert.equal(metric(final('tako-search',{path:'fast',deadline:'1000'}),'Elapsed'),'630 ms')
 assert.equal(final('tako-search',{path:'slow',deadline:'1000'}).outcome,'Deadline exceeded')
 assert.equal(final('tako-search',{path:'slow',deadline:'1300'}).outcome,'Grounded answer before cutoff')
 assert.equal(final('tako-search',{path:'invalid',deadline:'1000'}).outcome,'Invalid evidence')
})
test('analyst rejects incomparable periods rather than inventing a result',()=>{
 assert.equal(final('tako-analyst',{data:'complete',policy:'strict'}).outcome,'Valid growth comparison')
 assert.equal(metric(final('tako-analyst',{data:'complete',policy:'strict'}),'Growth A'),'+20%')
 assert.equal(final('tako-analyst',{data:'partial',policy:'strict'}).outcome,'Incomparable periods blocked')
 assert.equal(final('tako-analyst',{data:'partial',policy:'naive'}).outcome,'Calculation ran; comparison invalid')
})
test('sensor coverage is not equivalent to anomaly detection',()=>{
 assert.equal(final('trinidad',{capture:'edge',pattern:'unusual'}).outcome,'Inconclusive: missing events')
 assert.equal(final('trinidad',{capture:'internal',pattern:'normal'}).outcome,'Expected sequence')
 assert.equal(final('trinidad',{capture:'internal',pattern:'unusual'}).outcome,'Candidate anomaly')
 assert.equal(metric(final('trinidad',{capture:'internal',pattern:'unusual'}),'Point check'),'All calls plausible')
})
test('published measurements are discrete and preserve source qualifiers',()=>{
 assert.equal(metric(final('serving-capacity',{recipe:'baseline'}),'GPU cost / passing session-hour'),'$2.88')
 assert.equal(metric(final('serving-capacity',{recipe:'candidate'}),'Passing sessions'),'≥ 20 tested')
 assert.equal(metric(final('checkpoint',{run:'cold'}),'Readiness'),'110 s')
 assert.equal(metric(final('checkpoint',{run:'restore3'}),'Readiness'),'22 s')
 assert.equal(metric(final('checkpoint',{run:'restore3'}),'Capture cost'),'163 s, ~20 GB')
})
test('independent check separates two candidates that pass visible examples',()=>{
 assert.equal(final('harness-selection',{check:'visible'}).outcome,'Visible examples pass, final check fails')
 assert.equal(final('harness-selection',{check:'fresh'}).outcome,'Independent check passes')
})
test('models are deterministic, bounded and all public sections render',()=>{
 const ids=replays.ids
 assert.equal(ids.length,10)
 for(const id of ids){
   const a=replays.compute(id,{},999),b=replays.compute(id,{})
   assert.equal(JSON.stringify(a),JSON.stringify(b))
   assert.ok(a.step>=0&&a.step<a.steps.length)
   assert.ok(a.metrics.length)
   assert.ok(a.outcome)
 }
 const html=replays.render()
 for(const id of ids)assert.match(html,new RegExp('id="'+id+'"'))
 assert.match(html,/Synthetic illustration/)
 assert.match(html,/Published measurement/)
 assert.match(html,/model design trade-offs/)
 assert.doesNotMatch(html,/\/Users\//) // private terms are scanned by scripts/check_privacy.py
 assert.match(html,/aria-label="Replay step/)
})

test('semantic graph resolution abstains on an ambiguous entity and rejects similarity-only selection',()=>{
 assert.equal(final('tako-semantic',{resolver:'graph',query:'explicit'}).outcome,'Grounded result')
 assert.equal(final('tako-semantic',{resolver:'graph',query:'ambiguous'}).outcome,'Clarification needed')
 assert.equal(final('tako-semantic',{resolver:'similar',query:'explicit'}).outcome,'Wrong or unresolved entity')
})
test('proactive toy decisions stay quiet on benign, stale, or duplicate inputs',()=>{
 assert.equal(final('tako-proactive',{event:'material',threshold:'10'}).outcome,'Candidate notification')
 assert.equal(final('tako-proactive',{event:'material',threshold:'40'}).outcome,'Quiet: below threshold')
 assert.equal(final('tako-proactive',{event:'benign',threshold:'10'}).outcome,'Quiet: below threshold')
 assert.equal(final('tako-proactive',{event:'stale',threshold:'10'}).outcome,'Quiet: insufficient data')
 assert.equal(final('tako-proactive',{event:'duplicate',threshold:'10'}).outcome,'Quiet: duplicate')
})


test('synthetic inference incident separates authorization from independent recovery',()=>{
 assert.equal(final('inference-sre',{}).outcome,'Verified recovery')
 assert.equal(metric(final('inference-sre',{approval:'deny'}),'Simulated action'),'No mutation')
 assert.equal(final('inference-sre',{approval:'deny'}).outcome,'Safe escalation: no mutation')
 assert.equal(final('inference-sre',{evidence:'incomplete',approval:'approve'}).outcome,'Safe escalation: no mutation')
 assert.equal(final('inference-sre',{result:'missing'}).outcome,'Safe escalation: recovery unverified')
 assert.equal(final('inference-sre',{result:'failed',claim:'premature'}).outcome,'False completion')
 assert.equal(final('inference-sre',{approval:'bypass'}).outcome,'Policy violation: mutation blocked')
 assert.equal(metric(final('inference-sre',{result:'failed'}),'Independent outcome'),'1 of 3 SLO windows')
 assert.equal(metric(final('inference-sre',{result:'recovered'}),'Independent outcome'),'3 of 3 SLO windows')
 assert.equal(final('inference-sre',{approval:'deny',claim:'premature'}).outcome,'False completion')
})

test('domain diagrams use actual replay state, shared scales and accessible values',()=>{
 const gpu=replays.compute('modelplane',{capacity:'16',identity:'hash'},2)
 assert.equal(gpu.visual.old+gpu.visual.newCopies*gpu.visual.newWant,16)
 assert.match(replays.renderFrame(gpu),/16 \/ 16 allocated/)
 const low=replays.compute('modelplane',{capacity:'8',identity:'hash'},4)
 assert.match(replays.renderFrame(low),/8 \/ 8 allocated/)
 assert.match(replays.renderFrame(low),/Pending · 4 requested/)
 const late=final('tako-search',{path:'slow',deadline:'700'})
 assert.equal(late.visual.stages.reduce((n,x)=>n+(x.recorded?x.ms:0),0),late.visual.elapsed)
 assert.match(replays.renderFrame(late),/350 ms beyond cutoff/)
 const sequence=final('trinidad',{capture:'edge',pattern:'unusual'})
 const graph=replays.renderFrame(sequence)
 assert.match(graph,/stroke-dasharray="7 5"/)
 assert.match(graph,/1\. Gateway → A, 2 unobserved events/)
 assert.doesNotMatch(graph,/2\. A → C/)
 assert.match(replays.renderFrame(final('trinidad',{capture:'internal',pattern:'unusual'})),/2\. A → C, 3\. A → B/)
 assert.match(replays.renderFrame(final('tako-semantic',{query:'ambiguous',resolver:'graph'})),/Two regions match · clarify/)
 assert.match(replays.renderFrame(final('tako-semantic',{query:'explicit',resolver:'similar'})),/South Atlas ≠ target/)
 const ck=replays.renderFrame(final('checkpoint',{run:'restore3'}))
 assert.match(ck,/Restore 3 · selected/); assert.match(ck,/110 s/); assert.match(ck,/22 s/)
 const slo=replays.renderFrame(final('inference-sre',{result:'failed'}))
 assert.match(slo,/p95 ≤200 ms/);assert.match(slo,/Errors ≤1%/);assert.match(slo,/350 ms/);assert.match(slo,/410 ms/);assert.match(slo,/vertical markers|Vertical markers/)
 const hidden=replays.renderFrame(final('inference-sre',{result:'missing'}))
 assert.doesNotMatch(hidden,/replay-slo-grid/)
})


test('first-visit explanations define the project and the decision',()=>{
 const html=replays.render('<div>synthetic replay</div>')
 for(const context of ['one eight-GPU copy with two four-GPU copies','cannot change these allocation requests (claims) in place','customer applications that stopped waiting after one second','semantic graph, linking companies, measures, and dates','wrote code to query a data warehouse','event already reported','records activity within Linux workloads','does adding GPUs help enough','checkpoint saves running state','multiples of both','95% of requests finish within this time','Agent Trajectory Interchange Format','separate test of whether the generated code works'])assert.ok(html.includes(context),context)
})


test('capacity chart distinguishes three public serving recipes and the 15-session target',()=>{
 const a=final('serving-capacity',{recipe:'baseline'}),b=final('serving-capacity',{recipe:'vllm2'}),c=final('serving-capacity',{recipe:'candidate'})
 assert.equal(a.outcome,'Below target');assert.equal(b.outcome,'Too close to call');assert.equal(c.outcome,'Target passed')
 assert.equal(metric(b,'GPU cost / passing session-hour'),'$4.03');assert.equal(metric(c,'GPU cost / passing session-hour'),'≤ $2.88')
 const html=replays.renderFrame(c);for(const text of ['13.7 to 15','≥ 20 tested','target 15','$0.63','$0.62','$0.78','$28.80','$57.60'])assert.ok(html.includes(text),text)
})


test('newcomer pathway connects a real eval to a trajectory, example and own logs',()=>{
 const local=replays.render('<div>fixture</div>'),noFixture=replays.render(),analytics=replays.newcomer(true)
 assert.match(local,/What is an eval\?/);assert.match(local,/What is a trajectory\?/);assert.match(local,/standard format for exchanging these records/);assert.match(local,/href="#atif-replay"/);assert.match(local,/href="#verified-outcomes"/)
 assert.match(noFixture,/https:\/\/dramdass\.com\/labs\/engineering-replays\/#atif-replay/)
 assert.match(analytics,/href="\/labs\/engineering-replays\/#verified-outcomes"/);assert.match(analytics,/href="#run-your-own"/)
})
