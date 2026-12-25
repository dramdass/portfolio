/* Deterministic, local engineering illustrations. No network calls or user records. */
const EngineeringReplays=(()=>{
'use strict'
const E=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c])
const C=(id,label,options)=>({id,label,options:options.map(([value,text])=>({value,text}))})
const M=(label,value)=>({label,value})
const S=(title,message,outcome,tone,metrics,visual=null)=>({title,message,outcome,tone,metrics,visual})
const CASE='https://github.com/dramdass/portfolio/blob/main/case-studies/'
const caseLink=(file,label='Case study and engineering evidence')=>[label,CASE+file+'.md']
const bar=(title,max,segments,mark=null)=>({kind:'bar',title,max,segments,mark})
const events=(title,items)=>({kind:'events',title,items})
const table=(title,heads,rows)=>({kind:'table',title,heads,rows})
const definitions={
  modelplane:{
    title:'Modelplane: the immutable GPU claim',
    kind:'Synthetic illustration',question:'Can one eight-GPU copy become two four-GPU copies without mistaking an old ready pod for a converged deployment?',
    evidence:'A real rollout exposed an immutable ResourceClaimTemplate. The merged change keyed the composed resource and template by the claim-specification hash; serving and current-generation readiness remain distinct.',
    limits:'Illustrative accelerator pool and reconciliation sequence, not a replay of a cluster. Real placement, replacement and cleanup are more complex. With no spare capacity, a replacement policy may need to sacrifice availability.',
    sources:[caseLink('modelplane'),['Merged identity fix #717','https://github.com/modelplaneai/modelplane/pull/717'],['Readiness fix #570','https://github.com/modelplaneai/modelplane/pull/570']],
    controls:[C('identity','Claim identity',[['hash','New name keyed by spec hash'],['reuse','Reuse the immutable old name']]),C('capacity','Illustrative GPU pool',[['16','16 GPU slots'],['8','8 GPU slots (full)']])],
    steps:['Old copy','Desired change','Reconcile claim','Observe readiness','Cutover'],
    run(c,i){
      const pool=Number(c.capacity),fixed=c.identity==='hash',newWant=fixed?4:8
      const canConverge=fixed&&pool>=16,old=i===4&&canConverge?0:8
      const newCopies=i>=2?Math.min(2,Math.floor((pool-old)/newWant)):0
      const converged=i>=3&&canConverge
      const metrics=[M('Desired shape',i===0?'1 × 8':'2 × 4'),M('Serving copies',i===4&&canConverge?'2 × 4':'1 × 8 (old)'),M('New claim requests',i>=2?'2 × '+newWant:'Not created'),M('Current generation',i===0?'Ready':converged?'Ready':'Not ready')]
      const v=bar('Illustrative accelerator slots',pool,[{label:'Old claim',value:old,tone:'neutral'},{label:'Replacement claims allocated',value:newCopies*newWant,tone:fixed?'good':'warn'}])
      const stages=[
        S('Existing deployment','The old eight-device copy serves traffic.','Old shape ready','info',metrics,v),
        S('Change the desired spec','The application declares two four-device copies. A declaration is not an observed rollout.','Desired shape changed','info',metrics,v),
        S('Reconcile the claim',fixed?'A changed claim specification gets a new identity.':'The existing name points to an immutable eight-device template. The changed spec cannot replace it in place.',fixed?'New claim identity':'Old immutable claim retained',fixed?'info':'warn',metrics,v),
        S('Observe the replacements',canConverge?'Both replacement copies can obtain four slots; the desired generation can become ready.':fixed?'The new template is correct, but keeping the old copy consumes the illustrative pool.':'A new pod can obtain eight slots, but that is the wrong claim. The current desired state has not converged.',canConverge?'Current generation ready':'Current generation not ready',canConverge?'good':'warn',metrics,v),
        S('Cutover decision',canConverge?'Only after observing both desired copies ready does the illustration retire the old claim.':fixed?'No safe cutover under this keep-old-serving policy. Investigate capacity or an explicit availability trade-off.':'A healthy old pod does not prove the new shape is ready. The stale claim must not be treated as convergence.',canConverge?'New shape converged':fixed?'Replacement pending':'Immutable claim mismatch',canConverge?'good':'stop',metrics,v)
      ]
      return stages[i]
    }
  },
  'tako-search':{
    title:'Tako: search under a hard deadline',
    kind:'Synthetic illustration',question:'A grounded answer that arrives after the proxy cutoff is not a useful answer. What happens if time or evidence changes?',
    evidence:'The historical search integration had a one-second hard proxy cutoff, sub-second p90 latency and a 99.9% uptime SLA. The SLA is a commitment, not an independently audited availability measurement.',
    limits:'All per-stage durations, alternative deadlines and evidence names below are invented for the illustration, not historical optimization timings or customer data. The exact internal call path is not public.',
    sources:[caseLink('tako-search-api'),['Public search API','https://docs.tako.com/api-reference/search-v3']],
    controls:[C('path','Illustrative request',[['fast','Short, grounded request'],['slow','Slow, grounded request'],['invalid','Short, wrong evidence']]),C('deadline','Illustrative deadline',[['1000','1,000 ms (historical cutoff scale)'],['700','700 ms (hypothetical)'],['1300','1,300 ms (hypothetical)']])],
    steps:['Request','Understand','Retrieve','Validate & respond'],
    run(c,i){
      const times=c.path==='slow'?[110,620,220,100]:[90,260,190,90],limit=Number(c.deadline),elapsed=times.slice(0,i+1).reduce((a,b)=>a+b,0)
      const invalid=c.path==='invalid',late=elapsed>limit
      const metrics=[M('Elapsed',elapsed+' ms'),M('Deadline',limit+' ms'),M('Budget left',Math.max(0,limit-elapsed)+' ms'),M('Evidence',i<3?'Not checked':invalid?'Wrong entity':'Grounded toy record')]
      const v=bar('Toy elapsed request time',Math.max(limit,elapsed),[{label:'Elapsed inside deadline',value:Math.min(elapsed,limit),tone:'good'},{label:'Beyond cutoff',value:Math.max(0,elapsed-limit),tone:'stop'}],limit)
      const titles=['Accept request','Understand query','Retrieve evidence','Validate and respond']
      const words=['The proxy clock starts before query understanding.', 'Resolve what the request asks for; this consumes the same deadline budget.', 'Look up candidate data; the response still has to arrive before the cutoff.', 'Check entity and evidence validity, then compare the complete elapsed time with the deadline.']
      const outcome=i<3?(late?'Deadline already exceeded':'Still in progress'):late?'Deadline exceeded':invalid?'Invalid evidence':'Useful under toy contract'
      return S(titles[i],words[i],outcome,i<3?(late?'warn':'info'):late||invalid?'stop':'good',metrics,v)
    }
  },
  'tako-semantic':{
    title:'Tako: semantic graph resolution',
    kind:'Synthetic illustration',question:'Why is the most similar answer sometimes the wrong observation?',
    evidence:'The agent used an OpenSearch-backed semantic knowledge graph and classifiers to resolve entities, measures and periods. Exact ranking algorithms and private data are not disclosed.',
    limits:'Fictional entities, values and candidate order. The filter below is a transparent toy interpretation of graph resolution, not the actual graph, classifier or ranking implementation.',
    sources:[caseLink('tako-search-agent'),['Public data graph documentation','https://docs.tako.com/documentation/integrating-tako/data-graph/overview']],
    controls:[C('resolver','Resolution strategy',[['graph','Resolve entity, metric and period'],['similar','Take first similar candidate']]),C('query','Fictional query',[['explicit','North Atlas revenue in 2025'],['ambiguous','Atlas revenue in 2025']])],
    steps:['Query','Retrieve','Resolve','Answer'],
    run(c,i){
      const rows=[['South Atlas','Revenue','2025','190'],['North Atlas','Revenue','2024','100'],['North Atlas','Order count','2025','240'],['North Atlas','Revenue','2025','120']]
      const clear=c.query==='explicit',resolved=c.resolver==='graph'&&clear,ambiguous=c.resolver==='graph'&&!clear
      const chosen=resolved?rows[3]:rows[0]
      const metrics=[M('Query',clear?'North Atlas revenue, 2025':'Atlas revenue, 2025'),M('Candidate count',i<1?'Not retrieved':'4'),M('Entity',i<2?'Unresolved':ambiguous?'Ambiguous':chosen[0]),M('Result',i<3?'Not returned':ambiguous?'Ask for region':chosen[3]+' (toy)')]
      const v=table('Fictional matching records',['Entity','Measure','Period','Value'],i===0?[]:rows.map((r,j)=>({cells:r,tone:i>=2&&!ambiguous&&j===(resolved?3:0)?(resolved?'good':'warn'):'neutral'})))
      const outcome=i<3?'Inspect candidates':ambiguous?'Clarification needed':resolved?'Grounded toy observation':'Wrong or unresolved entity'
      return S(['Interpret the query','Retrieve similar candidates','Resolve structured objects','Return evidence'][i],['An entity name, measure and period determine the answer.','Semantic similarity finds several plausible but incompatible observations.','The toy graph enforces explicit entity, metric and period constraints.','Only a unique, compatible evidence record is a grounded answer.'][i],outcome,i<3?'info':resolved?'good':ambiguous?'warn':'stop',metrics,v)
    }
  },
  'tako-analyst':{
    title:'Tako: warehouse analysis and period alignment',
    kind:'Synthetic illustration',question:'The calculation can run and still be wrong when its source periods are incomparable.',
    evidence:'The analyst agent generated and executed code against warehouse data in a sandbox, with sources and code as analytical artifacts.',
    limits:'Fictional measurements and a simple arithmetic check. Not the actual warehouse, code-generation model, execution sandbox, or historical task-success result.',
    sources:[caseLink('tako-business-analyst'),['Public analytical product','https://tako.com/tako-connect/']],
    controls:[C('data','Toy dataset',[['complete','Both periods complete'],['partial','Current period A incomplete']]),C('policy','Verification policy',[['strict','Check periods before computing'],['naive','Arithmetic only']])],
    steps:['Question','Fetch rows','Check periods','Compare'],
    run(c,i){
      const partial=c.data==='partial',blocked=partial&&c.policy==='strict',a=partial?60:120
      const fmt=n=>(n>=0?'+':'')+n+'%'
      const growthA=i<3?'Not computed':blocked?'Withheld':fmt(a-100)
      const metrics=[M('Analysis','Compare growth A and B'),M('Period alignment',i<2?'Not checked':partial?'Incomplete A':'Compatible'),M('Growth A',growthA),M('Growth B',i<3?'Not computed':blocked?'Withheld':'+10%')]
      const v=table('Fictional warehouse rows',['Metric','Prior complete','Current','Status'],i===0?[]:[{cells:['A','100',String(a),partial?'Partial period':'Complete'],tone:partial?'warn':'neutral'},{cells:['B','100','110','Complete'],tone:'neutral'}])
      const outcome=i<3?'Prepare inspectable computation':blocked?'Incomparable periods blocked':partial?'Calculation ran; comparison invalid':'Valid toy comparison'
      return S(['Define comparison','Retrieve source rows','Validate observation periods','Compute growth'][i],['Agree on the prior and current period before comparing rates.','The toy source table contains values and period-completeness markers.','Arithmetic alone does not test whether the rows refer to equivalent periods.','Use percent change only when inputs are comparable; an executable result need not be valid.'][i],outcome,i<3?'info':blocked?'warn':partial?'stop':'good',metrics,v)
    }
  },
  'tako-proactive':{
    title:'Tako: proactive intelligence, including staying quiet',
    kind:'Synthetic illustration',question:'A continuous agent must decide when a change warrants investigation or notification, not just produce an answer.',
    evidence:'After the analyst, Tako built an always-on agent to investigate changes without waiting for a prompt. Event sources, runtime and alert-quality measurements are unpublished.',
    limits:'Fictional readings, thresholds, deduplication and freshness checks; these are illustrative design choices, not claims about actual Tako triggers or notification logic.',
    sources:[caseLink('tako-proactive-agent'),caseLink('tako','Tako overview')],
    controls:[C('event','Illustrative change',[['material','Fresh material change: 100 → 130'],['benign','Small fluctuation: 100 → 102'],['stale','Stale or incomplete reading'],['duplicate','Already-notified change']]),C('threshold','Toy materiality threshold',[['10','10% change'],['25','25% change'],['40','40% change']])],
    steps:['Observe','Evaluate','Decide','Record'],
    run(c,i){
      const stale=c.event==='stale',duplicate=c.event==='duplicate',latest=stale?'Unknown':c.event==='benign'?102:130,change=typeof latest==='number'?latest-100:null
      const act=!stale&&!duplicate&&change>=Number(c.threshold)
      const metrics=[M('Prior reading','100 (toy)'),M('Current reading',String(latest)),M('Change',change===null?'Unknown':'+'+change+'%'),M('Threshold',c.threshold+'%')]
      const v=events('Toy decision gates',[{label:'Fresh observation',status:i===0?'Pending':stale?'Missing / stale':'Available',tone:i===0?'neutral':stale?'warn':'good'},{label:'Material change',status:i<2?'Pending':stale?'Unknown':change>=Number(c.threshold)?'Meets threshold':'Below threshold',tone:i<2||stale?'neutral':change>=Number(c.threshold)?'good':'neutral'},{label:'Duplicate?',status:i<2?'Pending':duplicate?'Already notified':'Not seen',tone:i<2?'neutral':duplicate?'warn':'good'}])
      const outcome=i<2?'Gather evidence':stale?'Quiet: insufficient data':duplicate?'Quiet: duplicate':act?'Candidate notification':'Quiet: below threshold'
      return S(['Observe new reading','Check data freshness','Evaluate materiality and repeat state','Record a toy decision'][i],['A new observation is not itself a useful alert.','Missing, stale or incomplete input must not be mistaken for a consequential event.','Evaluate the toy change threshold and prior notification state.','Deciding not to interrupt someone is a meaningful outcome. No notification is actually sent.'][i],outcome,i<2?'info':act?'good':stale?'warn':'neutral',metrics,v)
    }
  },
  trinidad:{
    title:'VMware Project Trinidad: observing the sequence',
    kind:'Synthetic illustration',question:'An individually plausible call can be unexpected in context. What can a detector conclude if internal events are missing?',
    evidence:'I built the eBPF telemetry sensor and led technical delivery. Published designs separate trace collection, individual and sequence analysis, validation and research into learning.',
    limits:'Fictional services and a simple sequence comparator, not sensor implementation, trained detector, security rule or measured alert precision. The ML team conducted the separate public OpenFL experiments.',
    sources:[caseLink('project-trinidad'),['Published research by Yujing Chen','https://blogs.vmware.com/opensource/2022/08/31/federated-learning-with-openfl-for-microservices-applications-2/']],
    controls:[C('capture','Illustrative observation boundary',[['internal','Edge + internal events visible'],['edge','Edge only']]),C('pattern','Fictional call sequence',[['normal','Expected call order'],['unusual','Individually plausible, unusual order']])],
    steps:['Workload','Observe','Compare','Validate'],
    run(c,i){
      const full=c.capture==='internal',normal=c.pattern==='normal',seq=normal?['Gateway → A','A → B','A → C']:['Gateway → A','A → C','A → B']
      const visible=i===0?0:full?3:1,complete=full&&i>=1
      const metrics=[M('Captured events',visible+' / 3'),M('Point check',i<2?'Not checked':'All calls plausible'),M('Sequence check',i<2?'Not compared':!complete?'Insufficient visibility':normal?'Matches expected order':'Unexpected order'),M('Alert decision',i<3?'Not validated':!complete?'Inconclusive':normal?'No candidate':'Review candidate')]
      const v=events('Fictional event positions',seq.map((label,j)=>({label,status:j<visible?'Observed':'Not observed',tone:j<visible?'good':'neutral'})))
      const outcome=i<3?'Observe before detection':!complete?'Inconclusive: missing events':normal?'Expected toy sequence':'Candidate anomaly'
      return S(['Generate illustrative calls','Observe permitted events','Compare complete sequences','Review the candidate'][i],['The workload generates three individually plausible interaction events.','Edge-only capture cannot establish the internal call order.','A point-level acceptance does not establish expected sequence behavior.','A deviation with adequate observation is a candidate for validation, not a proven incident.'][i],outcome,i<3?'info':!complete?'warn':normal?'good':'warn',metrics,v)
    }
  },
  'serving-capacity':{
    title:'Serving capacity: cost per passing session-hour',
    kind:'Published measurement',question:'Does a more expensive fleet necessarily cost more per useful engineering session?',
    evidence:'In the published replay, a 16-GPU baseline passed about ten concurrent sessions; two SGLang replicas on 32 GPUs passed at least twenty. These were repeated public AgentX-shaped sessions and predefined service targets.',
    limits:'Discrete published operating points, not simulated extrapolation. Twenty was the last tested stress step, not maximum capacity or actual onboarded users. This is not a model-accuracy score.',
    sources:[caseLink('serving-capacity'),['Original experiment','https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team']],
    controls:[C('recipe','Published configuration',[['candidate','32 GPU SGLang replicas'],['baseline','16 GPU baseline']])],
    steps:['GPU allocation','Passing sessions','Cost per hour','Normalize cost'],
    run(c,i){
      const base=c.recipe==='baseline',gpu=base?16:32,hour=base?28.8:57.6,pass=base?'≈ 10':'≥ 20 tested'
      const metrics=[M('GPU allocation',String(gpu)),M('Passing sessions',i>=1?pass:'Not compared'),M('GPU cost per hour',i>=2?'$'+hour.toFixed(2):'Not computed'),M('GPU cost / passing session-hour',i>=3?'≈ $2.88':'Not normalized')]
      const v=bar(i===0?'GPU allocation (32-slot scale)':i===1?'Published passing session counts (20-session test scale)':i===2?'GPU hourly cost ($57.60 scale)':'Approximate GPU cost per passing session-hour ($2.88 scale)',i===0?32:i===1?20:i===2?57.6:2.88,[{label:base?'Baseline':'Candidate',value:i===0?gpu:i===1?(base?10:20):i===2?hour:2.88,tone:'good'}])
      return S(['Compare allocation','Apply the service bar','Compare fleet hourly cost','Normalize by useful sessions'][i],['The candidate uses twice as many GPUs as the baseline.','A sustained session must pass the predefined service criteria. Rejected turns are not a performance win.','The candidate doubles the hourly GPU cost.','Dividing by the observed passing-session counts yields roughly $2.88 per passing session-hour in either configuration.'][i],i===3?'Similar normalized cost at tested points':'Measured operating point','info',metrics,v)
    }
  },
  checkpoint:{
    title:'GPU checkpoint restore: readiness, not just weight loading',
    kind:'Published measurement',question:'How large is the part of startup that a faster weight loader cannot remove?',
    evidence:'On one L4 with Qwen3-8B, cold readiness was 110 s (16 s weights, 43 s compilation/cache setup, 51 s other startup); three restore runs were 21, 21 and 22 s. Capture took 163 s and about 20 GB.',
    limits:'Workshop observations on one EKS node, not fleet performance or a released restore feature. Restore compatibility is a precondition, and capture cost is separate from restoration time.',
    sources:[caseLink('gpu-cold-start'),['Workshop results','https://modelplane.ai/blog/run-ai-workshop'],['Snapshot design PR #747','https://github.com/modelplaneai/modelplane/pull/747']],
    controls:[C('run','Published recorded run',[['restore1','Restore run 1'],['restore2','Restore run 2'],['restore3','Restore run 3'],['cold','Cold readiness']])],
    steps:['Setup','Readiness','Separate capture','Interpret'],
    run(c,i){
      const cold=c.run==='cold',seconds=cold?110:c.run==='restore3'?22:21
      const metrics=[M('Hardware / model','1 L4 / Qwen3-8B'),M('Readiness',i>=1?seconds+' s':'Not shown yet'),M('Capture cost',i>=2?'163 s; ~20 GB':'Separate measurement'),M('Scope','Workshop run only')]
      const v=bar('Recorded readiness on a shared 110 s scale',110,i===0?[]:cold?[{label:'Weights',value:16,tone:'neutral'},{label:'Compilation / cache',value:43,tone:'warn'},{label:'Other startup',value:51,tone:'good'}]:[{label:'Complete restore readiness',value:seconds,tone:'good'}])
      return S(['Fixed workshop setup','Record readiness','Count capture separately','Interpret the bottleneck'][i],['Compare the documented single-node experiment, not a fleet-wide estimate.','The cold components total 110 seconds; the restore is measured end-to-end rather than as a stage breakdown.','Creating a checkpoint is a separate one-time cost and requires storage.','Compatibility must be checked before selecting a restore target. The snapshot design was an open PR, not a deployed guarantee.'][i],i===3?'Scoped workshop observation':'Recorded measurement','info',metrics,v)
    }
  },
  'harness-selection':{
    title:'Open Harness Bench: visible examples vs an independent check',
    kind:'Synthetic illustration',question:'Can two candidates pass the visible examples while only one passes a discriminating test?',
    evidence:'The public benchmark demonstrates fixed cases and independent verifiers, including a FizzBuzz demonstration and a paired 90-task synthetic selection experiment.',
    limits:'Two deterministic toy functions, no model calls or actual benchmark trial. The published branch and fixture-quality audits are experimental, not a mature benchmark or model ranking.',
    sources:[caseLink('open-harness-bench'),['Public benchmark and runnable demo','https://github.com/OutcomeRouter/open/tree/0897cbbedc8a486c2aeae305699ecf2589f5c7ec/benchmarks/open-harness-bench']],
    controls:[C('check','Selection evidence',[['fresh','Use fresh independent input'],['visible','Use visible examples only']])],
    steps:['Candidates','Visible examples','Select','Independent check'],
    run(c,i){
      const a=n=>n%3===0?'Fizz':n%5===0?'Buzz':String(n)
      const b=n=>n%15===0?'FizzBuzz':a(n)
      const oracle=n=>n%15===0?'FizzBuzz':n%3===0?'Fizz':n%5===0?'Buzz':String(n)
      const visible=[3,5,7],fresh=c.check==='fresh',selected=fresh?'B':'A',actual=selected==='B'?b(30):a(30),pass=actual===oracle(30)
      const rows=i===0?[]:[...visible.map(n=>({cells:[String(n),a(n),b(n),oracle(n)],tone:'neutral'})),...(i>=2&&fresh?[{cells:['15',a(15),b(15),oracle(15)],tone:'warn'}]:[]),...(i>=3?[{cells:['30',a(30),b(30),oracle(30)],tone:'warn'}]:[])]
      const metrics=[M('Candidates','A and B'),M('Visible example results',i<1?'Not run':'Both pass 3/3'),M('Selected candidate',i<2?'Not selected':selected),M('Final check',i<3?'Withheld':pass?'Pass':'Fail')]
      return S(['Compare two proposals','Run visible examples','Choose a candidate','Run final independent check'][i],['A checks divisibility by three first; B handles multiples of both first.','The shown inputs do not distinguish the two implementations.','The fresh input 15 disambiguates the candidates. Without it, this toy selector accepts the first visible-example pass.','The separate final check expects FizzBuzz for 30. A visible example pass is not proof of the whole behavior.'][i],i<3?'Selection in progress':pass?'Independent check passes in toy':'Visible examples pass; final check fails',i<3?'info':pass?'good':'stop',metrics,table('Toy check outputs',['Input','Candidate A','Candidate B','Expected'],rows))
    }
  },
}
const ids=Object.keys(definitions)
const groups=[
  {id:'production',title:'Production work',replays:['modelplane']},
  {id:'tako',title:'Tako: four successive capabilities',replays:['tako-search','tako-semantic','tako-analyst','tako-proactive']},
  {id:'vmware',title:'VMware: engineering and observability',replays:['trinidad']},
  {id:'measurements',title:'Published serving measurements',replays:['serving-capacity','checkpoint']},
  {id:'experiments',title:'Experimental tools and harnesses',replays:['harness-selection']},
]
function configFor(id,config){
  const def=definitions[id];if(!def||!Object.hasOwn(definitions,id))throw new TypeError('Unknown replay')
  return Object.fromEntries(def.controls.map(c=>[c.id,c.options.some(o=>o.value===config?.[c.id])?config[c.id]:c.options[0].value]))
}
function compute(id,config={},step=999){
  const c=configFor(id,config),d=definitions[id],i=Number.isInteger(step)?Math.max(0,Math.min(step,d.steps.length-1)):d.steps.length-1
  return {...d.run(c,i),step:i,steps:[...d.steps],config:c}
}
const palette={neutral:'#b9b4aa',good:'#365a57',warn:'#a18d60',stop:'#a94a27',info:'#667ea3'}
const tone=t=>Object.hasOwn(palette,t)?t:'neutral'
function renderVisual(v){
  if(!v)return ''
  if(v.kind==='bar'){
    const max=Number(v.max)||1;let x=0
    const parts=v.segments.map(s=>{const width=Math.max(0,Math.min(1000-x,Number(s.value)/max*1000));const out='<rect x="'+x.toFixed(3)+'" y="0" width="'+width.toFixed(3)+'" height="28" fill="'+palette[tone(s.tone)]+'"/>';x+=width;return out}).join('')
    const mark=v.mark!==null&&v.mark!==undefined?'<line x1="'+(v.mark/max*1000).toFixed(3)+'" x2="'+(v.mark/max*1000).toFixed(3)+'" y1="0" y2="28" stroke="#201e1a" stroke-width="3"/>':''
    return '<figure class="replay-visual"><figcaption>'+E(v.title)+'</figcaption><svg viewBox="0 0 1000 28" preserveAspectRatio="none" role="img" aria-label="'+E(v.title+': '+v.segments.map(s=>s.label+' '+s.value).join(', '))+'"><rect width="1000" height="28" fill="#e8e4dc"/>'+parts+mark+'</svg><ul class="replay-legend">'+v.segments.map(s=>'<li><span class="replay-dot replay-'+tone(s.tone)+'" aria-hidden="true"></span>'+E(s.label)+' · '+E(s.value)+'</li>').join('')+(v.mark!==null&&v.mark!==undefined?'<li>Deadline marker · '+E(v.mark)+'</li>':'')+'</ul></figure>'
  }
  if(v.kind==='events')return '<figure class="replay-visual"><figcaption>'+E(v.title)+'</figcaption><ol class="replay-events">'+v.items.map(s=>'<li class="replay-event replay-event-'+tone(s.tone)+'"><strong>'+E(s.label)+'</strong><span>'+E(s.status)+'</span></li>').join('')+'</ol></figure>'
  if(v.kind==='table')return '<figure class="replay-visual"><figcaption>'+E(v.title)+'</figcaption>'+(v.rows.length?'<div class="replay-table-scroll" tabindex="0" aria-label="'+E(v.title+' table, scroll horizontally if needed')+'"><table><thead><tr>'+v.heads.map(h=>'<th scope="col">'+E(h)+'</th>').join('')+'</tr></thead><tbody>'+v.rows.map(r=>'<tr class="replay-row-'+tone(r.tone)+'">'+r.cells.map(x=>'<td>'+E(x)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>':'<p class="replay-small">No rows yet in this step.</p>')+'</figure>'
  return ''
}
function renderFrame(frame){
  return '<ol class="replay-track" aria-label="Replay progression">'+frame.steps.map((s,i)=>'<li class="'+(i===frame.step?'replay-current':i<frame.step?'replay-done':'replay-pending')+'"'+(i===frame.step?' aria-current="step"':'')+'><span>'+String(i+1)+'</span>'+E(s)+'</li>').join('')+'</ol>'+
  '<div class="replay-state"><h3>'+E(frame.title)+'</h3><p>'+E(frame.message)+'</p><dl class="replay-metrics">'+frame.metrics.map(m=>'<div><dt>'+E(m.label)+'</dt><dd>'+E(m.value)+'</dd></div>').join('')+'</dl>'+renderVisual(frame.visual)+'</div><p class="replay-outcome replay-outcome-'+tone(frame.tone)+'"><strong>Recorded decision in this demonstration:</strong> '+E(frame.outcome)+'</p>'
}
function replayCard(id,open=false){
  const d=definitions[id],f=compute(id)
  return '<details id="'+id+'" class="replay-card" data-replay="'+id+'"'+(open?' open':'')+'><summary><span class="replay-badge">'+E(d.kind)+'</span><strong>'+E(d.title)+'</strong></summary><div class="replay-card-body"><p class="replay-question">'+E(d.question)+'</p>'+
   '<div class="replay-controls">'+d.controls.map(c=>'<label><span>'+E(c.label)+'</span><select data-control="'+c.id+'" disabled>'+c.options.map(o=>'<option value="'+E(o.value)+'"'+(o.value===f.config[c.id]?' selected':'')+'>'+E(o.text)+'</option>').join('')+'</select></label>').join('')+'</div>'+
   '<div class="replay-navigation"><button type="button" data-action="start" disabled>Start</button><button type="button" data-action="prev" disabled>Previous</button><label class="replay-slider"><span data-step-label>Step '+(f.step+1)+' of '+f.steps.length+'</span><input type="range" data-step min="0" max="'+(f.steps.length-1)+'" step="1" value="'+f.step+'" aria-label="Replay step: '+E(d.title)+'" disabled></label><button type="button" data-action="next" disabled>Next</button></div>'+
   '<p class="replay-announcement replay-sr-only" role="status" aria-live="polite"></p><div data-frame>'+renderFrame(f)+'</div>'+
   '<details class="replay-evidence"><summary>Evidence and limits</summary><p>'+E(d.evidence)+'</p><p>'+E(d.limits)+'</p><p>'+d.sources.map(([label,url])=>'<a href="'+E(url)+'">'+E(label)+'</a>').join(' · ')+'</p></details><noscript><p class="replay-small">JavaScript is disabled. The final default example and evidence remain readable; enable scripts to compare scenarios and steps.</p></noscript></div></details>'
}
function render(atifReplayHtml=''){
  const cohort='https://github.com/dramdass/atif-evals/blob/c037660b3e0cf525b0cbbe7a9a914dd751fcb8b8/examples/tb2-audit/results/terminus2-glm5-public-replay.md'
  return '<article class="engineering-replays"><header class="replay-header"><p class="replay-kicker">Engineering portfolio · interactive evidence</p><h1>Engineering replays</h1><p>Change a constraint, replay the decision, and inspect the result. Synthetic illustrations are not actual runs; the measurement cards show only published discrete observations. No customer datasets, private traces or model calls are used here.</p><p><a href="/portfolio/">Full engineering portfolio</a> · <a href="/chat-analytics/#run-your-own">Run an ATIF audit locally</a></p><nav class="replay-jump" aria-label="Replay sections">'+groups.map(g=>'<a href="#'+g.id+'">'+E(g.title.split(':')[0])+'</a>').join(' ')+' <a href="#atif">ATIF and evaluation</a> <a href="#further-evidence">Further evidence</a></nav></header>'+
  groups.map((g,index)=>'<section class="replay-group" aria-labelledby="'+g.id+'"><h2 id="'+g.id+'">'+E(g.title)+'</h2>'+g.replays.map((id,j)=>replayCard(id,index===0&&j===0)).join('')+'</section>').join('')+
  '<section id="atif" class="replay-group"><h2>ATIF: observe collaboration, then verify outcomes</h2><p><a href="/chat-analytics/">Live privacy-bounded collaboration atlas</a> · <a href="/chat-analytics/#run-your-own">Local synthetic diagnosis and independent-check workflow</a>.</p>'+(atifReplayHtml?'<details id="atif-replay" class="replay-card"><summary><span class="replay-badge">Synthetic illustration</span><strong>ATIF: capture coverage and independent verification</strong></summary><div class="replay-card-body">'+atifReplayHtml+'<p><a href="https://github.com/dramdass/atif-visuals/tree/v0.1.4/examples/replay">Reproduce this synthetic fixture and viewer</a></p></div></details>':'')+'<div class="replay-source-panel"><span class="replay-badge">Published historical cohort</span><h3>When an agent says it is done</h3><p><strong>113 of 334</strong> explicit-completion runs across 78 tasks failed the independent verifier (33.8%; 95% task-resampled interval 24.7–43.2%). The pinned Terminus2 + GLM-5 cohort has 445 converted runs, 428 verifier-labeled runs and 231 passes; 17 runs without verifier labels are excluded. This is one selected historical submission, not a ranking or a new model run.</p><p><a href="'+cohort+'">Reproduce the recorded outcome audit and inspect the aggregate evidence</a></p></div></section>'+
  '<section id="further-evidence" class="replay-group"><h2>Further engineering evidence</h2><p>Some projects have published figures, bounded checks or architecture artifacts rather than a defensible interactive reproduction. Read their actual scope instead of treating a toy as a result.</p><ul class="replay-further">'+[['formal-verification','Formal verification and counterexamples'],['build-security-agent','Build-security agent evaluation'],['decision-models','Decision-model comparison'],['speech-pipeline','Speech inference experiments'],['model-adaptation','Historical model-adaptation programs'],['new-models','Muse / Ergo model serving measurements'],['pickllm','PickLLM trade-off studies'],['agent-evals','OutcomeRouter and independent evaluation'],['world-models','World-model research (in progress)']].map(([file,label])=>'<li><a href="'+CASE+file+'.md">'+E(label)+'</a></li>').join('')+'</ul><p><a href="https://github.com/dramdass/portfolio#full-case-study-archive">Browse the full case-study archive</a>.</p></section></article><script src="/assets/engineering-replays.js" defer></script><script src="/assets/atif-replay-v0.1.4/atif-replay.js" defer></script>'
}
function bind(root){
  for(const card of root.querySelectorAll('[data-replay]')){
    if(card.dataset.replayBound==='true')continue
    const id=card.dataset.replay,d=definitions[id];if(!d)continue
    card.dataset.replayBound='true'
    const controls=[...card.querySelectorAll('[data-control]')],slider=card.querySelector('[data-step]'),label=card.querySelector('[data-step-label]'),frame=card.querySelector('[data-frame]'),announcement=card.querySelector('[role=status]')
    const buttons=Object.fromEntries([...card.querySelectorAll('[data-action]')].map(b=>[b.dataset.action,b]))
    const update=(announce=true)=>{
      const c=Object.fromEntries(controls.map(el=>[el.dataset.control,el.value])),f=compute(id,c,Number(slider.value))
      slider.value=String(f.step);label.textContent='Step '+(f.step+1)+' of '+f.steps.length
      slider.setAttribute('aria-valuetext',f.steps[f.step]+', step '+(f.step+1)+' of '+f.steps.length)
      buttons.start.disabled=f.step===0;buttons.prev.disabled=f.step===0;buttons.next.disabled=f.step===f.steps.length-1
      frame.innerHTML=renderFrame(f)
      if(announce)announcement.textContent='Step '+(f.step+1)+': '+f.title+'. '+f.outcome
    }
    for(const el of controls){el.disabled=false;el.addEventListener('change',()=>update())}
    slider.disabled=false;slider.addEventListener('input',()=>update())
    buttons.start.addEventListener('click',()=>{slider.value='0';update()})
    buttons.prev.addEventListener('click',()=>{slider.value=String(Number(slider.value)-1);update()})
    buttons.next.addEventListener('click',()=>{slider.value=String(Number(slider.value)+1);update()})
    update(false)
  }
  function revealHash(){
    if(!globalThis.location)return
    const id=globalThis.location.hash.slice(1)
    const target=root.getElementById(id);if(!target)return
    const card=target.matches('details.replay-card')?target:target.closest('.replay-group')?.querySelector('details.replay-card')
    if(card){card.open=true;target.scrollIntoView({block:'start'})}
  }
  revealHash()
  if(typeof globalThis.addEventListener==='function')globalThis.addEventListener('hashchange',revealHash)
}
if(typeof document!=='undefined'){
  const ready=()=>bind(document)
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ready,{once:true});else ready()
}
return Object.freeze({ids:Object.freeze(ids),compute,render,renderFrame,bind})
})()
