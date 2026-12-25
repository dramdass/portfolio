import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {runInNewContext} from 'node:vm'
const source=readFileSync(new URL('../static/assets/engineering-replays.js',import.meta.url),'utf8')
const replays=runInNewContext(source+';EngineeringReplays')
const final=(id,config={})=>replays.compute(id,config,999)
const metric=(frame,name)=>frame.metrics.find(m=>m.label===name)?.value

test('claim identity and capacity distinguish serving from desired readiness',()=>{
 assert.equal(final('modelplane',{identity:'hash',capacity:'16'}).outcome,'New shape converged')
 assert.equal(metric(final('modelplane',{identity:'hash',capacity:'16'}),'Serving copies'),'2 × 4')
 assert.equal(final('modelplane',{identity:'reuse',capacity:'16'}).outcome,'Immutable claim mismatch')
 assert.equal(metric(final('modelplane',{identity:'reuse',capacity:'16'}),'Current generation'),'Not ready')
 assert.equal(final('modelplane',{identity:'hash',capacity:'8'}).outcome,'Replacement pending')
 assert.equal(metric(final('modelplane',{identity:'hash',capacity:'8'}),'Serving copies'),'1 × 8 (old)')
})
test('search deadline and evidence validity are independent conditions',()=>{
 assert.equal(final('tako-search',{path:'fast',deadline:'1000'}).outcome,'Useful under toy contract')
 assert.equal(metric(final('tako-search',{path:'fast',deadline:'1000'}),'Elapsed'),'630 ms')
 assert.equal(final('tako-search',{path:'slow',deadline:'1000'}).outcome,'Deadline exceeded')
 assert.equal(final('tako-search',{path:'slow',deadline:'1300'}).outcome,'Useful under toy contract')
 assert.equal(final('tako-search',{path:'invalid',deadline:'1000'}).outcome,'Invalid evidence')
})
test('analyst rejects incomparable periods rather than inventing a result',()=>{
 assert.equal(final('tako-analyst',{data:'complete',policy:'strict'}).outcome,'Valid toy comparison')
 assert.equal(metric(final('tako-analyst',{data:'complete',policy:'strict'}),'Growth A'),'+20%')
 assert.equal(final('tako-analyst',{data:'partial',policy:'strict'}).outcome,'Incomparable periods blocked')
 assert.equal(final('tako-analyst',{data:'partial',policy:'naive'}).outcome,'Calculation ran; comparison invalid')
})
test('sensor coverage is not equivalent to anomaly detection',()=>{
 assert.equal(final('trinidad',{capture:'edge',pattern:'unusual'}).outcome,'Inconclusive: missing events')
 assert.equal(final('trinidad',{capture:'internal',pattern:'normal'}).outcome,'Expected toy sequence')
 assert.equal(final('trinidad',{capture:'internal',pattern:'unusual'}).outcome,'Candidate anomaly')
 assert.equal(metric(final('trinidad',{capture:'internal',pattern:'unusual'}),'Point check'),'All calls plausible')
})
test('published measurements are discrete and preserve source qualifiers',()=>{
 assert.equal(metric(final('serving-capacity',{recipe:'baseline'}),'GPU cost / passing session-hour'),'≈ $2.88')
 assert.equal(metric(final('serving-capacity',{recipe:'candidate'}),'Passing sessions'),'≥ 20 tested')
 assert.equal(metric(final('checkpoint',{run:'cold'}),'Readiness'),'110 s')
 assert.equal(metric(final('checkpoint',{run:'restore3'}),'Readiness'),'22 s')
 assert.equal(metric(final('checkpoint',{run:'restore3'}),'Capture cost'),'163 s; ~20 GB')
})
test('independent check separates two candidates that pass visible examples',()=>{
 assert.equal(final('harness-selection',{check:'visible'}).outcome,'Visible examples pass; final check fails')
 assert.equal(final('harness-selection',{check:'fresh'}).outcome,'Independent check passes in toy')
})
test('models are deterministic, bounded and all public sections render',()=>{
 const ids=replays.ids
 assert.equal(ids.length,9)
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
 assert.match(html,/not actual runs/)
 assert.doesNotMatch(html,/\/Users\/dramdass|project-champagne|\$500\/hr/)
 assert.match(html,/aria-label="Replay step/)
})

test('semantic graph resolution abstains on an ambiguous entity and rejects similarity-only selection',()=>{
 assert.equal(final('tako-semantic',{resolver:'graph',query:'explicit'}).outcome,'Grounded toy observation')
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
