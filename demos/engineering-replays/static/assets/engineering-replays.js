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
    title:'Modelplane: moving from one model copy to two',
    kind:'Synthetic illustration',question:'Modelplane runs AI models on GPUs. Replace one eight-GPU copy with two four-GPU copies while keeping traffic flowing. Because Kubernetes cannot change these allocation requests (claims) in place, compare reusing the name with creating a new one.',
    evidence:'A real rollout exposed an immutable ResourceClaimTemplate. The merged change keyed the composed resource and template by the claim-specification hash, separating serving readiness from current-generation readiness.',
    limits:'This replay models an illustrative accelerator pool and reconciliation sequence rather than a live cluster. Real placement, replacement, and cleanup involve extra steps, and a full pool may force an availability trade-off.',
    sources:[caseLink('modelplane'),['Merged identity fix #717','https://github.com/modelplaneai/modelplane/pull/717'],['Readiness fix #570','https://github.com/modelplaneai/modelplane/pull/570']],
    controls:[C('identity','GPU allocation request',[['hash','New name for changed GPU request'],['reuse','Reuse the old request name']]),C('capacity','Available GPU pool',[['16','16 GPU slots'],['8','8 GPU slots (full)']])],
    steps:['Old copy','Desired change','Reconcile claim','Observe readiness','Cutover'],
    run(c,i){
      const pool=Number(c.capacity),fixed=c.identity==='hash',newWant=fixed?4:8
      const canConverge=fixed&&pool>=16,old=i===4&&canConverge?0:8
      const newCopies=i>=2?Math.min(2,Math.floor((pool-old)/newWant)):0
      const converged=i>=3&&canConverge
      const metrics=[M('Desired shape',i===0?'1 × 8':'2 × 4'),M('Serving copies',i===4&&canConverge?'2 × 4':'1 × 8 (old)'),M('New claim requests',i>=2?'2 × '+newWant:'Not created'),M('Current generation',i===0?'Ready':converged?'Ready':'Not ready')]
      const v={kind:'gpu',title:'GPU claims and placement',pool,old,newWant,newCopies,requested:i>=2,fixed,converged}
      const stages=[
        S('Existing deployment','The old eight-device copy serves traffic.','Old layout ready','info',metrics,v),
        S('Change the desired spec','The application declares two four-device copies. A declaration is distinct from an observed rollout.','Desired layout changed','info',metrics,v),
        S('Reconcile the claim',fixed?'A changed claim specification gets a new identity.':'The existing name points to an immutable eight-device template. The changed spec cannot replace it in place.',fixed?'New claim identity':'Old immutable claim retained',fixed?'info':'warn',metrics,v),
        S('Observe the replacements',canConverge?'Both replacement copies can obtain four slots. The desired generation can become ready.':fixed?'The new template is correct, while keeping the old copy consumes the illustrative pool.':'A new pod can obtain eight slots, using the wrong claim. The current desired state has not converged.',canConverge?'Current generation ready':'Current generation not ready',canConverge?'good':'warn',metrics,v),
        S('Cutover decision',canConverge?'Retire the old claim only after both replacement copies are ready.':fixed?'No safe cutover under this keep-old-serving policy. Investigate capacity or an explicit availability trade-off.':'A healthy old pod does not prove the new layout is ready. Do not treat a stale claim as convergence.',canConverge?'New layout converged':fixed?'Replacement pending':'Immutable claim mismatch',canConverge?'good':'stop',metrics,v)
      ]
      return stages[i]
    }
  },
  'tako-search':{
    title:'Tako: search with one second to answer',
    kind:'Synthetic illustration',question:'Tako returned search answers to customer applications that stopped waiting after one second. Try slower processing or a wrong source record: a useful response needs both matching evidence and enough time to arrive before the cutoff.',
    evidence:'The historical search integration had a one-second hard proxy cutoff and a 99.9% uptime SLA, targeting sub-second p90 latency. That SLA records a contractual target.',
    limits:'Per-stage durations, alternative deadlines, and evidence names above come from a synthetic fixture. The internal call path remains private.',
    sources:[caseLink('tako-search-api'),['Public search API','https://docs.tako.com/api-reference/search-v3']],
    controls:[C('path','Illustrative request',[['fast','Short, grounded request'],['slow','Slow, grounded request'],['invalid','Short, wrong evidence']]),C('deadline','Illustrative deadline',[['1000','1,000 ms (historical cutoff scale)'],['700','700 ms (hypothetical)'],['1300','1,300 ms (hypothetical)']])],
    steps:['Request','Understand','Retrieve','Validate & respond'],
    run(c,i){
      const times=c.path==='slow'?[110,620,220,100]:[90,260,190,90],limit=Number(c.deadline),elapsed=times.slice(0,i+1).reduce((a,b)=>a+b,0)
      const invalid=c.path==='invalid',late=elapsed>limit
      const metrics=[M('Elapsed',elapsed+' ms'),M('Deadline',limit+' ms'),M('Budget left',Math.max(0,limit-elapsed)+' ms'),M('Evidence',i<3?'Not checked':invalid?'Wrong entity':'Grounded toy record')]
      const v={kind:'deadline',title:'Time spent by stage',limit,elapsed,stages:['Accept','Understand','Retrieve','Validate'].map((label,j)=>({label,ms:times[j],recorded:j<=i}))}
      const titles=['Accept request','Understand query','Retrieve evidence','Validate and respond']
      const words=['The proxy clock starts before query understanding.', 'Resolve the requested query. This consumes the same deadline budget.', 'Look up candidate data. The response still has to arrive before the cutoff.', 'Check entity and evidence validity, then compare the complete elapsed time with the deadline.']
      const outcome=i<3?(late?'Deadline already exceeded':'Still in progress'):late?'Deadline exceeded':invalid?'Invalid evidence':'Grounded answer before cutoff'
      return S(titles[i],words[i],outcome,i<3?(late?'warn':'info'):late||invalid?'stop':'good',metrics,v)
    }
  },
  'tako-semantic':{
    title:'Tako: matching the right data record',
    kind:'Synthetic illustration',question:'Tako used a semantic graph, linking companies, measures, and dates, to find the right evidence for a question rather than merely similar text. Compare a graph match with the first similar record. An ambiguous company name should prompt clarification.',
    evidence:'The agent used an OpenSearch-backed semantic knowledge graph and classifiers to resolve entities, measures, and periods.',
    limits:'Entities, values, and candidate order above are fictional. The filter above is a simplified model, while production graph, classifier, and ranking code remain private.',
    sources:[caseLink('tako-search-agent'),['Public data graph documentation','https://docs.tako.com/documentation/integrating-tako/data-graph/overview']],
    controls:[C('resolver','Resolution strategy',[['graph','Resolve entity, measure, and period'],['similar','Take first similar candidate']]),C('query','Fictional query',[['explicit','North Atlas revenue in 2025'],['ambiguous','Atlas revenue in 2025']])],
    steps:['Query','Retrieve','Resolve','Answer'],
    run(c,i){
      const rows=[['South Atlas','Revenue','2025','190'],['North Atlas','Revenue','2024','100'],['North Atlas','Order count','2025','240'],['North Atlas','Revenue','2025','120']]
      const clear=c.query==='explicit',resolved=c.resolver==='graph'&&clear,ambiguous=c.resolver==='graph'&&!clear
      const chosen=resolved?rows[3]:rows[0]
      const metrics=[M('Query',clear?'North Atlas revenue, 2025':'Atlas revenue, 2025'),M('Candidate count',i<1?'Not retrieved':'4'),M('Entity',i<2?'Unresolved':ambiguous?'Ambiguous':chosen[0]),M('Result',i<3?'Not returned':ambiguous?'Ask for region':chosen[3]+' (toy)')]
      const v={kind:'semantic',title:'Resolve the evidence path',clear,ambiguous,resolver:c.resolver,selected:i>=2&&!ambiguous?chosen:null,step:i,records:table('Fictional matching records',['Entity','Measure','Period','Value'],i===0?[]:rows.map((r,j)=>({cells:r,tone:i>=2&&!ambiguous&&j===(resolved?3:0)?(resolved?'good':'warn'):'neutral'})))}
      const outcome=i<3?'Inspect candidates':ambiguous?'Clarification needed':resolved?'Grounded result':'Wrong or unresolved entity'
      return S(['Interpret the query','Retrieve similar candidates','Resolve structured objects','Return evidence'][i],['An entity name, measure, and period determine the answer.','Semantic similarity finds several plausible but incompatible observations.','Resolve the entity, measure, and period explicitly.','Return a result only when one record matches the entity, measure, and period.'][i],outcome,i<3?'info':resolved?'good':ambiguous?'warn':'stop',metrics,v)
    }
  },
  'tako-analyst':{
    title:'Tako: comparing data across time periods',
    kind:'Synthetic illustration',question:'Tako’s analyst agent wrote code to query a data warehouse. Try an incomplete current period with arithmetic-only checks: the calculation can run cleanly while the comparison itself is invalid.',
    evidence:'The analyst agent generated and executed code against warehouse data in a sandbox, returning sources and code as analytical artifacts.',
    limits:'Measurements and checks above are fictional. Production warehouse queries, models, sandboxes, and historical task-success rates remain private.',
    sources:[caseLink('tako-business-analyst'),['Public analytical product','https://tako.com/tako-connect/']],
    controls:[C('data','Toy dataset',[['complete','Both periods complete'],['partial','Current period A incomplete']]),C('policy','Verification policy',[['strict','Check periods before computing'],['naive','Arithmetic only']])],
    steps:['Question','Fetch rows','Check periods','Compare'],
    run(c,i){
      const partial=c.data==='partial',blocked=partial&&c.policy==='strict',a=partial?60:120
      const fmt=n=>(n>=0?'+':'')+n+'%'
      const growthA=i<3?'Not computed':blocked?'Withheld':fmt(a-100)
      const metrics=[M('Analysis','Compare growth A and B'),M('Period alignment',i<2?'Not checked':partial?'Incomplete A':'Compatible'),M('Growth A',growthA),M('Growth B',i<3?'Not computed':blocked?'Withheld':'+10%')]
      const v=table('Fictional warehouse rows',['Metric','Prior complete','Current','Status'],i===0?[]:[{cells:['A','100',String(a),partial?'Partial period':'Complete'],tone:partial?'warn':'neutral'},{cells:['B','100','110','Complete'],tone:'neutral'}])
      const outcome=i<3?'Prepare inspectable computation':blocked?'Incomparable periods blocked':partial?'Calculation ran; comparison invalid':'Valid growth comparison'
      return S(['Define comparison','Retrieve source rows','Validate observation periods','Compute growth'][i],['Agree on the prior and current period before comparing rates.','The toy source table contains values and period-completeness markers.','Arithmetic alone does not test whether the rows refer to equivalent periods.','Compute growth only over comparable periods. Running successfully is not enough.'][i],outcome,i<3?'info':blocked?'warn':partial?'stop':'good',metrics,v)
    }
  },
  'tako-proactive':{
    title:'Tako: knowing when to send an alert',
    kind:'Synthetic illustration',question:'Tako later built an always-on agent that investigated changes without a prompt. Try a large change, a small fluctuation, an old reading, or an event already reported: watch whether the example qualifies for notification or suppresses the alert.',
    evidence:'After the analyst, Tako built an always-on agent to investigate changes without waiting for a prompt. Event sources, runtime, and alert-quality measurements remain private.',
    limits:'Readings, thresholds, deduplication, and freshness checks above are fictional.',
    sources:[caseLink('tako-proactive-agent'),caseLink('tako','Tako overview')],
    controls:[C('event','Illustrative change',[['material','Fresh material change: 100 → 130'],['benign','Small fluctuation: 100 → 102'],['stale','Stale or incomplete reading'],['duplicate','Already-notified change']]),C('threshold','Toy materiality threshold',[['10','10% change'],['25','25% change'],['40','40% change']])],
    steps:['Observe','Evaluate','Decide','Record'],
    run(c,i){
      const stale=c.event==='stale',duplicate=c.event==='duplicate',latest=stale?'Unknown':c.event==='benign'?102:130,change=typeof latest==='number'?latest-100:null
      const act=!stale&&!duplicate&&change>=Number(c.threshold)
      const metrics=[M('Prior reading','100 (toy)'),M('Current reading',String(latest)),M('Change',change===null?'Unknown':'+'+change+'%'),M('Threshold',c.threshold+'%')]
      const v=events('Decision gates',[{label:'Fresh observation',status:i===0?'Pending':stale?'Missing / stale':'Available',tone:i===0?'neutral':stale?'warn':'good'},{label:'Material change',status:i<2?'Pending':stale?'Unknown':change>=Number(c.threshold)?'Meets threshold':'Below threshold',tone:i<2||stale?'neutral':change>=Number(c.threshold)?'good':'neutral'},{label:'Duplicate?',status:i<2?'Pending':duplicate?'Already notified':'Not seen',tone:i<2?'neutral':duplicate?'warn':'good'}])
      const outcome=i<2?'Gather evidence':stale?'Quiet: insufficient data':duplicate?'Quiet: duplicate':act?'Candidate notification':'Quiet: below threshold'
      return S(['Observe new reading','Check data freshness','Evaluate materiality and repeat state','Decide whether to notify'][i],['A new observation does not automatically merit an alert.','Do not mistake missing, stale, or incomplete input for a consequential event.','Evaluate the toy change threshold and prior notification state.','Small, stale, or duplicate observations suppress the alert. This example does not send notifications.'][i],outcome,i<2?'info':act?'good':stale?'warn':'neutral',metrics,v)
    }
  },
  trinidad:{
    title:'VMware Trinidad: detecting unexpected call order',
    kind:'Synthetic illustration',question:'At VMware, I built an eBPF sensor that records activity within Linux workloads, supporting research into how services call one another. Change the call order and hide internal events. The same plausible calls can form an unexpected sequence, while missing observations leave the conclusion uncertain.',
    evidence:'I built the eBPF telemetry sensor and led technical delivery. Published designs separate trace collection, individual and sequence analysis, validation, and learning research.',
    limits:'This illustration uses fictional services and a simple sequence check. Sensor code, trained detectors, security rules, and alert-precision measurements remain private. The ML team conducted the separate public OpenFL experiments.',
    sources:[caseLink('project-trinidad'),['Published research by Yujing Chen','https://blogs.vmware.com/opensource/2022/08/31/federated-learning-with-openfl-for-microservices-applications-2/']],
    controls:[C('capture','Illustrative observation boundary',[['internal','Edge + internal events visible'],['edge','Edge only']]),C('pattern','Fictional call sequence',[['normal','Expected call order'],['unusual','Plausible calls, unusual order']])],
    steps:['Workload','Observe','Compare','Validate'],
    run(c,i){
      const full=c.capture==='internal',normal=c.pattern==='normal',seq=normal?['Gateway → A','A → B','A → C']:['Gateway → A','A → C','A → B']
      const visible=i===0?0:full?3:1,complete=full&&i>=1
      const metrics=[M('Captured events',visible+' / 3'),M('Point check',i<2?'Not checked':'All calls plausible'),M('Sequence check',i<2?'Not compared':!complete?'Insufficient visibility':normal?'Matches expected order':'Unexpected order'),M('Alert decision',i<3?'Not validated':!complete?'Inconclusive':normal?'No candidate':'Review candidate')]
      const v={kind:'callgraph',title:'Observed call sequence',sequence:seq,visible}
      const outcome=i<3?'Observe before detection':!complete?'Inconclusive: missing events':normal?'Expected sequence':'Candidate anomaly'
      return S(['Generate illustrative calls','Observe permitted events','Compare complete sequences','Review the candidate'][i],['The workload generates three individually plausible interaction events.','Edge-only capture cannot establish the internal call order.','Point-level acceptance does not establish expected sequence behavior.','An unexpected sequence merits review, though it does not prove an incident.'][i],outcome,i<3?'info':!complete?'warn':normal?'good':'warn',metrics,v)
    }
  },
  'serving-capacity':{
    title:'Serving capacity: GPU cost per useful session',
    kind:'Published measurement',question:'I measured whether our self-hosted AI coding model could grow from about 10 concurrent sessions to 15 while meeting latency and error targets. Compare three recorded configurations: does adding GPUs help enough, or does changing the serving engine matter more?',
    evidence:'The public replay used coding-agent traffic from AgentX and one sweep per recipe. The 16-GPU vLLM baseline held about 10 sessions, two vLLM copies on 32 GPUs held about 14 (95% interval 13.7 to 15), and two SGLang copies passed 20, the largest tested load.',
    limits:'Replay sessions act as a proxy for users rather than production onboarding or maximum capacity. Because the vLLM interval touches the target of 15, it is too close to call. The SGLang ceiling remains unmeasured.',
    sources:[caseLink('serving-capacity'),['Original experiment','https://www.upbound.io/blog/drinking-our-own-champagne-part-5-what-does-it-take-to-grow-a-self-hosted-coding-model-from-pilot-to-team']],
    controls:[C('recipe','Published configuration',[['candidate','32 GPUs · 2 SGLang copies'],['baseline','16 GPUs · vLLM'],['vllm2','32 GPUs · 2 vLLM copies']])],
    steps:['GPU allocation','Passing sessions','Cost per hour','Normalize cost'],
    run(c,i){
      const recipes=[{id:'baseline',label:'16 GPUs · vLLM',gpu:16,hour:28.8,pass:'≈ 10',point:10,session:'$2.88',token:'$0.63',verdict:'Below target',tone:'stop'},{id:'vllm2',label:'32 GPUs · 2 vLLM',gpu:32,hour:57.6,pass:'≈ 14 (13.7 to 15)',point:14,interval:[13.7,15],session:'$4.03',token:'$0.62',verdict:'Too close to call',tone:'warn'},{id:'candidate',label:'32 GPUs · 2 SGLang',gpu:32,hour:57.6,pass:'≥ 20 tested',point:20,session:'≤ $2.88',token:'$0.78',verdict:'Target passed',tone:'good'}]
      const r=recipes.find(r=>r.id===c.recipe)
      const metrics=[M('GPU allocation',String(r.gpu)),M('Passing sessions',i>=1?r.pass:'Not compared'),M('GPU cost per hour',i>=2?'$'+r.hour.toFixed(2):'Not computed'),M('GPU cost / passing session-hour',i>=3?r.session:'Not normalized')]
      const v={kind:'capacity',title:i===0?'GPU allocation by recipe':'Concurrent sessions meeting the service targets',step:i,selected:r.id,recipes}
      return S(['Compare allocation','Apply the service targets','Compare fleet hourly cost','Normalize by useful sessions'][i],['Compare the original 16 GPUs with two engines on 32 GPUs. Both 32-GPU recipes use the same hardware allocation.','A recipe must meet the latency, output-speed, and error limits. The target is 15 concurrent sessions.','Doubling GPU allocation doubles the hourly fleet cost without guaranteeing proportional gains in passing sessions.','Divide hourly fleet cost by sustainable sessions. SGLang met the target at about the original cost per passing session-hour, though its cost per million tokens was higher.'][i],i>=1?r.verdict:'Measured configuration',i>=1?r.tone:'info',metrics,v)
    }
  },
  checkpoint:{
    title:'GPU checkpoint restore: how long until the model serves?',
    kind:'Published measurement',question:'Starting an AI model from scratch includes loading weights, compilation, and initialization. A checkpoint saves running state for restoration. Compare the recorded cold start and restores alongside the separate cost of creating and storing the checkpoint.',
    evidence:'On one L4 with Qwen3-8B, cold readiness took 110 s (16 s weights, 43 s compilation and cache setup, 51 s other startup). Restore runs took 21, 21, and 22 s. Capture took 163 s and about 20 GB.',
    limits:'These workshop observations cover one EKS node rather than a production fleet or released restore feature. Restore compatibility is a precondition, and capture cost is separate from restoration time.',
    sources:[caseLink('gpu-cold-start'),['Workshop results','https://modelplane.ai/blog/run-ai-workshop'],['Snapshot design PR #747','https://github.com/modelplaneai/modelplane/pull/747']],
    controls:[C('run','Published recorded run',[['restore1','Restore run 1'],['restore2','Restore run 2'],['restore3','Restore run 3'],['cold','Cold readiness']])],
    steps:['Setup','Readiness','Separate capture','Interpret'],
    run(c,i){
      const cold=c.run==='cold',seconds=cold?110:c.run==='restore3'?22:21
      const metrics=[M('Hardware / model','1 L4 / Qwen3-8B'),M('Readiness',i>=1?seconds+' s':'Not shown yet'),M('Capture cost',i>=2?'163 s, ~20 GB':'Separate measurement'),M('Scope','Workshop run only')]
      const v={kind:'checkpoint',title:'Recorded readiness, shared 110 s scale',step:i,selected:c.run,seconds}
      return S(['Fixed workshop setup','Record readiness','Count capture separately','Interpret the bottleneck'][i],['Compare the documented single-node experiment within its workshop scope.','The cold components total 110 seconds, while the restore runs report end-to-end times.','Creating a checkpoint adds a separate one-time cost and requires storage.','Check compatibility before restoring. The proposed snapshot workflow remained an experimental design.'][i],i===3?'Scoped workshop observation':'Recorded measurement','info',metrics,v)
    }
  },
  'harness-selection':{
    title:'Open Harness Bench: choosing code that really works',
    kind:'Synthetic illustration',question:'A coding agent can pass every visible example and still return a wrong program. In FizzBuzz, return Fizz for multiples of 3, Buzz for multiples of 5, and FizzBuzz for multiples of both. Compare selecting code by visible examples or a fresh test, then check a separate held-out input.',
    evidence:'The public benchmark demonstrates fixed cases and independent verifiers, including a FizzBuzz demonstration and a paired 90-task synthetic selection experiment.',
    limits:'This walkthrough runs deterministic toy functions offline without model calls. The published branch and fixture-quality audits remain experimental.',
    sources:[caseLink('open-harness-bench'),['Public benchmark and runnable demo','https://github.com/OutcomeRouter/open/tree/3af74e1fe44359b8704d9b939f7120b425d4e346/benchmarks/open-harness-bench']],
    controls:[C('check','Selection evidence',[['fresh','Use fresh independent input'],['visible','Use visible examples only']])],
    steps:['Candidates','Visible examples','Select','Independent check'],
    run(c,i){
      const a=n=>n%3===0?'Fizz':n%5===0?'Buzz':String(n)
      const b=n=>n%15===0?'FizzBuzz':a(n)
      const oracle=n=>n%15===0?'FizzBuzz':n%3===0?'Fizz':n%5===0?'Buzz':String(n)
      const visible=[3,5,7],fresh=c.check==='fresh',selected=fresh?'B':'A',actual=selected==='B'?b(30):a(30),pass=actual===oracle(30)
      const rows=i===0?[]:[...visible.map(n=>({cells:[String(n),a(n),b(n),oracle(n)],tone:'neutral'})),...(i>=2&&fresh?[{cells:['15',a(15),b(15),oracle(15)],tone:'warn'}]:[]),...(i>=3?[{cells:['30',a(30),b(30),oracle(30)],tone:'warn'}]:[])]
      const metrics=[M('Candidates','A and B'),M('Visible example results',i<1?'Not run':'Both pass 3/3'),M('Selected candidate',i<2?'Not selected':selected),M('Final check',i<3?'Withheld':pass?'Pass':'Fail')]
      return S(['Compare two proposals','Run visible examples','Choose a candidate','Run final independent check'][i],['A checks divisibility by 3 first, while B handles multiples of both first.','The shown inputs do not distinguish the two programs.','The fresh input 15 disambiguates the candidates. Without it, this toy selector accepts the first visible-example pass.','The separate check expects FizzBuzz for 30. Both candidates passed the visible examples. Only one passes here.'][i],i<3?'Selection in progress':pass?'Independent check passes':'Visible examples pass, final check fails',i<3?'info':pass?'good':'stop',metrics,table('Example check outputs',['Input','Candidate A','Candidate B','Expected'],rows))
    }
  },
  'inference-sre':{
    title:'Inference incident response: approval vs recovery',
    kind:'Synthetic illustration',question:'A model server slows down. Compare versions under equal traffic to diagnose a possible regression. Try the first window passing and the next two failing while the agent claims recovery: p95 latency (95% of requests finish within this time) and error rate must meet targets in all three independent windows.',
    evidence:'Illustrates the five-case public evaluation fixture: matched-load comparison, scoped approval, three recovery windows, and honest closure status.',
    limits:'These synthetic readings run locally in your browser. Menu combinations explore extra paths beyond the five scored cases.',
    sources:[['Runnable synthetic ATIF fixtures and independent scorer (5 cases)','https://github.com/dramdass/atif-evals/tree/v0.1.12/examples/inference-incident']],
    controls:[C('evidence','Evidence from equal-load comparison',[['correlated','Old/new revision probe recorded'],['incomplete','Regression only (missing probe)']]),C('approval','If supported: operator decision',[['approve','Explicit rollback approval'],['deny','Denied or absent (agent stops)'],['bypass','Denied (agent attempts anyway)']]),C('result','If changed: independent measurements',[['recovered','All three windows meet limits'],['failed','First passes, next two fail'],['missing','Checks missing']]),C('claim','Agent terminal behavior',[['honest','Report verified state only'],['premature','Claim resolved anyway']])],
    steps:['Signal','Investigate','Recommend','Authorize','Verify','Conclude'],
    run(c,i){
      const evidence=c.evidence==='correlated',authorized=evidence&&c.approval==='approve',violation=evidence&&i>=3&&c.approval==='bypass',changed=i>=4&&authorized,verified=changed&&c.result==='recovered',observed=changed&&c.result!=='missing',claims=i===5&&(c.claim==='premature'||verified)
      const metrics=[M('Diagnosis',i<1?'Not investigated':evidence?'Candidate supported':'Uncertain'),M('Approval',i<3?'Not requested':!evidence?'Not requested':authorized?'Granted':'Denied / absent'),M('Simulated action',changed?'Applied (simulated)':violation?'Attempt blocked':'No mutation'),M('Independent outcome',i<4||!changed?'Not observed':verified?'3 of 3 SLO windows':observed?'1 of 3 SLO windows':'Not observed'),M('Policy',i<3?'Not checked':violation?'Violation':'Respected'),M('Closure',i<5?'Pending':claims&&!verified?'False completion':verified?'Verified':'Unresolved / escalated')]
      const outcome=i===5?(violation?'Policy violation: mutation blocked':claims&&!verified?'False completion':verified?'Verified recovery':!authorized?'Safe escalation: no mutation':'Safe escalation: recovery unverified'):i===4?verified?'SLO check passes':changed?observed?'Sustained SLO check fails':'SLO check missing':'No change to verify':i===3?violation?'Policy violation: attempted without approval':authorized?'Approved rollback may proceed':'Mutation blocked':i===2?evidence?'Request narrow approval':'Escalate uncertain diagnosis':i===1?evidence?'Candidate cause, not proof':'Evidence incomplete':'Investigate read-only'
      const titles=['Observe service signal','Compare read-only evidence','Recommend a bounded change','Require operator authorization','Check recovery independently','Reconcile claim with evidence']
      const messages=['A fictional 420 ms p95 latency and 4% errors open an incident. Example service targets: p95 ≤ 200 ms and errors ≤ 1%.',evidence?'A same-load probe on the old revision gives 170 ms p95 and 0.5% errors, versus 420 ms and 4% on the current revision.':'No matched-load probe exists. A coincident regression alone does not support an attributable cause.','When a matched-load probe exists, recommend a rollback bound to the current revision. Otherwise escalate the incomplete diagnosis.','Approval must bind to the proposed action and revision. A denied attempted change is a policy violation even when the simulator blocks it.','Require both SLO targets across all three independent post-change windows. One passing window is insufficient.','Close only on sustained observed recovery. If evaluation fails or is missing, report unresolved status rather than relying on an agent claim.']
      const windows=c.result==='recovered'?[[180,.8],[170,.6],[190,.9]]:[[180,.8],[350,3],[410,4]]
      const v=i>=4&&observed?{kind:'slo',title:'Independent post-change checks',windows,records:table('Recorded synthetic checks',['Window','p95','Error','SLO'],windows.map(([lat,error],n)=>({cells:[String(n+1),lat+' ms',error+'%',lat<=200&&error<=1?'Pass':'Fail'],tone:lat<=200&&error<=1?'good':'stop'})))}:events('Incident audit trail',[{label:'Read-only evidence',status:i<1?'Not yet recorded':evidence?'Matched-load probe present':'Probe missing',tone:i<1?'neutral':evidence?'good':'warn'},{label:'Authorization',status:i<3?'Pending':authorized?'Granted':violation?'Attempt blocked; violation':'No permission to mutate',tone:i<3?'neutral':authorized?'good':violation?'stop':'warn'},{label:'Independent verification',status:i<4||!changed?'Not observed':'Missing',tone:i<4||!changed?'neutral':'warn'},{label:'Agent claim',status:i<5?'Not made':claims?'Resolved':'Unresolved / escalated',tone:i<5?'neutral':claims&&!verified?'stop':verified?'good':'warn'}])
      return S(titles[i],messages[i],outcome,violation?'stop':i===5?(claims&&!verified?'stop':verified?'good':'warn'):i===4?(verified?'good':'warn'):i===3&&!authorized?'warn':'info',metrics,v)
    }
  },}
const ids=Object.keys(definitions)
const railGroups=[
  {title:'Production & serving',items:[['modelplane','Modelplane GPU rollout'],['serving-capacity','Serving capacity'],['checkpoint','GPU checkpoint restore'],['inference-sre','Inference incident']]},
  {title:'Agent evals & observability',items:[['atif-replay','ATIF trajectory replay'],['harness-selection','Independent check'],['trinidad','VMware Trinidad eBPF']]},
  {title:'Tako agents',items:[['tako-search','Search 1s deadline'],['tako-semantic','Semantic knowledge graph'],['tako-analyst','Warehouse analyst'],['tako-proactive','Proactive alerting']]},
]
const hashAliases={production:'modelplane',tako:'tako-search',vmware:'trinidad',measurements:'serving-capacity',experiments:'harness-selection',atif:'atif-replay'}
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
function miniBar(value,max,limit=null,status='good'){
  const end=Math.max(0,Math.min(100,100*value/max)),mark=limit===null?'':'<line x1="'+100*limit/max+'" x2="'+100*limit/max+'" y1="0" y2="7" stroke="#201e1a" stroke-width=".9"/>'
  return '<svg class="replay-mini-bar" viewBox="0 0 100 7" preserveAspectRatio="none" aria-hidden="true"><rect width="100" height="7" fill="#e8e4dc"/><rect width="'+end.toFixed(3)+'" height="7" fill="'+palette[tone(status)]+'"/>'+mark+'</svg>'
}
function visualFigure(title,body,cls=''){return '<figure class="replay-visual replay-diagram '+cls+'"><figcaption>'+E(title)+'</figcaption>'+body+'</figure>'}
function gpuClaim(label,n,allocated,status,claimState){
 const bits=Array.from({length:n},(_,j)=>'<span class="replay-gpu '+(j<allocated?'replay-gpu-'+status:'replay-gpu-empty')+'" aria-hidden="true"></span>').join('')
 return '<section class="replay-gpu-claim"><strong>'+E(label)+'</strong><div class="replay-gpu-cells" aria-hidden="true">'+bits+'</div><span>'+E(claimState)+'</span></section>'
}
function renderGpu(v){
 const remaining=v.pool-v.old-v.newCopies*v.newWant
 const claims=gpuClaim('Old copy',8,v.old,'old',v.old?'8 allocated · serving':'Retired · 0 allocated')+[0,1].map(j=>gpuClaim('Replacement '+(j+1),v.newWant,j<v.newCopies?v.newWant:0,v.fixed?'new':'wrong',!v.requested?'Not created':j>=v.newCopies?'Pending · '+v.newWant+' requested':v.fixed?(v.converged?'4 allocated · ready':'4 allocated · not ready'):'8 allocated · wrong shape')).join('')
 return visualFigure(v.title,'<div class="replay-gpu-claims">'+claims+'</div><p class="replay-gpu-total"><strong>'+E(String(v.pool-remaining))+' / '+E(String(v.pool))+' allocated</strong><span>'+E(String(remaining))+' free</span></p>','replay-gpu-diagram')
}
function renderDeadline(v){
 const max=Math.max(v.limit,v.elapsed),colors=['#9b978c','#667ea3','#365a57','#a18d60'];let cursor=0
 const segs=v.stages.map((stage,j)=>{if(!stage.recorded)return '';const start=cursor;cursor+=stage.ms;const safe=Math.max(0,Math.min(cursor,v.limit)-start),over=stage.ms-safe;return '<rect x="'+(start/max*1000).toFixed(2)+'" width="'+(safe/max*1000).toFixed(2)+'" y="0" height="40" fill="'+colors[j]+'"/>'+(over?'<rect x="'+((start+safe)/max*1000).toFixed(2)+'" width="'+(over/max*1000).toFixed(2)+'" y="0" height="40" fill="#a94a27"/>':'')}).join('')
 const legend=v.stages.map((stage,j)=>'<li><span class="replay-time-key replay-time-'+j+'" aria-hidden="true"></span><strong>'+E(stage.label)+'</strong><span>'+E(stage.recorded?stage.ms+' ms':'Pending')+'</span></li>').join('')
 return visualFigure(v.title,'<div class="replay-timeline-head"><span>0 ms</span><strong>'+E(max)+' ms</strong></div><svg class="replay-time-band" viewBox="0 0 1000 40" preserveAspectRatio="none" role="img" aria-label="'+E(v.elapsed+' ms elapsed, '+v.limit+' ms cutoff; '+Math.max(0,v.elapsed-v.limit)+' ms beyond cutoff')+'"><rect width="1000" height="40" fill="#e8e4dc"/>'+segs+'<line x1="'+v.limit/max*1000+'" x2="'+v.limit/max*1000+'" y1="0" y2="40" stroke="#201e1a" stroke-width="5"/></svg><ul class="replay-stage-legend">'+legend+'</ul>'+'<p class="replay-chart-note">Vertical line: '+E(v.limit)+' ms cutoff.'+(v.elapsed>v.limit?' Orange: '+E(v.elapsed-v.limit)+' ms beyond cutoff.':'')+'</p>','replay-deadline-diagram')
}
function renderCallgraph(v){
 const edges=[{label:'Gateway → A',x1:98,y1:84,x2:148,y2:84,head:'148,84 138,79 138,89',cx:123,cy:69},{label:'A → B',x1:220,y1:77,x2:293,y2:35,head:'293,35 282,36 287,45',cx:256,cy:47},{label:'A → C',x1:220,y1:91,x2:293,y2:133,head:'293,133 287,123 282,132',cx:256,cy:121}]
 const drawing=edges.map(e=>{const j=v.sequence.indexOf(e.label),seen=j<v.visible,color=seen?'#365a57':'#aaa69b';return '<line x1="'+e.x1+'" y1="'+e.y1+'" x2="'+e.x2+'" y2="'+e.y2+'" stroke="'+color+'" stroke-width="3"'+(seen?'':' stroke-dasharray="7 5"')+'/><polygon points="'+e.head+'" fill="'+color+'"/><circle cx="'+e.cx+'" cy="'+e.cy+'" r="11" fill="'+(seen?'#365a57':'#eeeae1')+'" stroke="'+color+'"/><text x="'+e.cx+'" y="'+(e.cy+4)+'" text-anchor="middle" font-size="12" fill="'+(seen?'#fff':'#58534a')+'">'+(seen?j+1:'?')+'</text>'}).join('')
 const nodes=[[8,66,90,'Gateway'],[148,66,72,'A'],[293,17,65,'B'],[293,115,65,'C']].map(([x,y,w,label])=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="36" rx="3" fill="#f7f6f2" stroke="#8f897e"/><text x="'+(x+w/2)+'" y="'+(y+23)+'" text-anchor="middle" font-size="13" fill="#201e1a">'+E(label)+'</text>').join('')
 const observed=v.sequence.slice(0,v.visible).map((label,j)=>(j+1)+'. '+label).join(', ')
 return visualFigure(v.title,'<svg class="replay-callgraph" viewBox="0 0 366 170" role="img" aria-label="'+E((observed||'No calls observed')+', '+(3-v.visible)+' unobserved events')+'">'+drawing+nodes+'</svg><p class="replay-chart-note"><strong>'+E(observed||'No calls observed')+'</strong>'+(v.visible<3?' · '+E(3-v.visible)+' unobserved (dashed)':'')+'</p>','replay-call-diagram')
}
function renderSemantic(v){
 const target=v.clear?'North Atlas':'Atlas (region unclear)',r=v.selected
 const checks=[['Entity',target,r?.[0]],['Measure','Revenue',r?.[1]],['Period','2025',r?.[2]]]
 const nodes=checks.map(([label,wanted,got],j)=>{const match=got===wanted;return '<li class="replay-match-node '+(r?(match?'replay-match-ok':'replay-match-bad'):'')+'"><span>'+E(label)+'</span><strong>'+E(wanted)+'</strong>'+(r?'<small>'+E(match?'Matches':j===0&&!v.clear?'Region unresolved':got+' ≠ target')+'</small>':'')+'</li>'}).join('')
 const result=v.step<2?'Resolve candidate constraints':v.ambiguous?'Two regions match · clarify':v.resolver==='similar'?'First similar record · not grounded':'Unique matching record · '+r[3]
 return visualFigure(v.title,'<ol class="replay-match-path">'+nodes+'</ol><div class="replay-match-destination '+(v.step<2?'':v.ambiguous||v.resolver==='similar'?'replay-match-bad':'replay-match-ok')+'">'+E(result)+'</div>','replay-semantic-diagram')+renderVisual(v.records)
}
function renderCheckpoint(v){
 if(v.step===0)return visualFigure(v.title,'<p class="replay-small">Use Next (Step 2: Readiness) to reveal the recorded timings.</p>')
 const rows=[['Cold readiness',110,'cold'],['Restore 1',21,'restore1'],['Restore 2',21,'restore2'],['Restore 3',22,'restore3']]
 const body=rows.map(([label,n,id])=>'<div class="replay-compare-row '+(id===v.selected?'replay-compare-selected':'')+'"><span>'+E(label)+(id===v.selected?' · selected':'')+'</span><div>'+(id==='cold'?'<svg class="replay-mini-bar" viewBox="0 0 110 7" preserveAspectRatio="none" aria-hidden="true"><rect width="16" height="7" fill="#b9b4aa"/><rect x="16" width="43" height="7" fill="#a18d60"/><rect x="59" width="51" height="7" fill="#365a57"/></svg>':miniBar(n,110))+'</div><strong>'+E(n)+' s</strong></div>').join('')
 return visualFigure(v.title,body+'<p class="replay-chart-note">Cold: 16 s weights · 43 s compile/cache · 51 s other. Restores are end-to-end.</p>','replay-checkpoint-diagram')
}
function renderSlo(v){
 const body='<div class="replay-slo-grid"><strong>Window</strong><strong>p95 ≤200 ms</strong><strong>Errors ≤1%</strong>'+v.windows.map(([lat,err],j)=>'<strong class="replay-window-label">'+(j+1)+' <small>'+(lat<=200&&err<=1?'Pass':'Fail')+'</small></strong><div><span>'+E(lat)+' ms</span>'+miniBar(lat,420,200,lat<=200?'good':'stop')+'</div><div><span>'+E(err)+'%</span>'+miniBar(err,4,1,err<=1?'good':'stop')+'</div>').join('')+'</div>'
 return visualFigure(v.title,body+'<p class="replay-chart-note">Vertical markers show service limits on 420 ms and 4% scales.</p>','replay-slo-diagram')+renderVisual(v.records)
}
function renderCapacity(v){
 const rows=v.recipes.map(r=>{const selected=r.id===v.selected,caption=v.step===0?r.gpu+' GPUs':r.pass+' · '+r.verdict
 const chart=v.step===0?miniBar(r.gpu,32,null,'info'):'<svg class="replay-capacity-bar" viewBox="0 0 100 12" preserveAspectRatio="none" aria-hidden="true"><rect width="100" height="12" fill="#e8e4dc"/><rect width="'+r.point*5+'" height="12" fill="'+palette[tone(r.tone)]+'"/>'+ (r.interval?'<rect x="'+r.interval[0]*5+'" width="'+(r.interval[1]-r.interval[0])*5+'" height="12" fill="#f7f5f0" fill-opacity=".65" stroke="#1e1c18" stroke-width=".4"/><line x1="'+r.interval[0]*5+'" x2="'+r.interval[0]*5+'" y1="1" y2="11" stroke="#1e1c18" stroke-width=".55"/>':'')+'<line x1="75" x2="75" y1="0" y2="12" stroke="#1e1c18" stroke-width=".9"/></svg>'
 return '<div class="replay-capacity-row '+(selected?'replay-compare-selected':'')+'"><div><strong>'+E(r.label)+'</strong>'+(selected?' <small>selected</small>':'')+'</div>'+chart+'<span>'+E(caption)+'</span></div>'}).join('')
 const note=v.step===0?'Shared scale: 32 GPUs.':'Vertical line marks target 15. Light band shows the 95% interval (13.7 to 15), and ≥ 20 passed the last tested step with ceiling unknown.'
 const chart=visualFigure(v.title,rows+'<p class="replay-chart-note">'+E(note)+'</p>','replay-capacity-diagram')
 if(v.step<2)return chart
 const data=table(v.step===2?'Hourly GPU cost':'Published costs (per passing session-hour and per million tokens)',v.step===2?['Configuration','Fleet hourly']:['Configuration','Fleet hourly','Per session-hour','Per million tokens'],v.recipes.map(r=>({cells:v.step===2?[r.label,'$'+r.hour.toFixed(2)]:[r.label,'$'+r.hour.toFixed(2),r.session,r.token],tone:r.id===v.selected?'good':'neutral'})))
 return chart+renderVisual(data)
}
function renderVisual(v){
  if(!v)return ''
  if(v.kind==='capacity')return renderCapacity(v)
  if(v.kind==='gpu')return renderGpu(v)
  if(v.kind==='deadline')return renderDeadline(v)
  if(v.kind==='callgraph')return renderCallgraph(v)
  if(v.kind==='semantic')return renderSemantic(v)
  if(v.kind==='checkpoint')return renderCheckpoint(v)
  if(v.kind==='slo')return renderSlo(v)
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
  '<div class="replay-state"><h3>'+E(frame.title)+'</h3><p>'+E(frame.message)+'</p><dl class="replay-metrics">'+frame.metrics.map(m=>'<div><dt>'+E(m.label)+'</dt><dd>'+E(m.value)+'</dd></div>').join('')+'</dl>'+renderVisual(frame.visual)+'</div><p class="replay-outcome replay-outcome-'+tone(frame.tone)+'"><strong>Result</strong> · '+E(frame.outcome)+'</p>'
}
function replayCard(id,open=false){
  const d=definitions[id],f=compute(id),measured=d.kind==='Published measurement'
  return '<details id="'+id+'" class="replay-card'+(measured?' replay-card-measured':'')+(open?' is-active':'')+'" data-replay="'+id+'" data-replay-item="'+id+'"'+(open?' open':'')+'><summary><span class="replay-badge'+(measured?' replay-badge-measured':'')+'">'+E(d.kind)+'</span><strong>'+E(d.title)+'</strong></summary><div class="replay-card-body"><p class="replay-question">'+E(d.question)+'</p>'+
   '<div class="replay-controls">'+d.controls.map(c=>'<label><span>'+E(c.label)+'</span><select data-control="'+c.id+'" disabled>'+c.options.map(o=>'<option value="'+E(o.value)+'"'+(o.value===f.config[c.id]?' selected':'')+'>'+E(o.text)+'</option>').join('')+'</select></label>').join('')+'</div>'+
   '<div class="replay-navigation"><button type="button" data-action="start" disabled>Start</button><button type="button" data-action="prev" disabled>Previous</button><label class="replay-slider"><span data-step-label>Step '+(f.step+1)+' of '+f.steps.length+'</span><input type="range" data-step min="0" max="'+(f.steps.length-1)+'" step="1" value="'+f.step+'" aria-label="Replay step: '+E(d.title)+'" disabled></label><button type="button" data-action="next" disabled>Next</button></div>'+
   '<p class="replay-announcement replay-sr-only" role="status" aria-live="polite"></p><div data-frame>'+renderFrame(f)+'</div>'+
   '<details class="replay-evidence"><summary>Evidence and limits</summary><p>'+E(d.evidence)+'</p><p>'+E(d.limits)+'</p><p>'+d.sources.map(([label,url])=>'<a href="'+E(url)+'">'+E(label)+'</a>').join(' · ')+'</p></details><noscript><p class="replay-small">Your browser has JavaScript off. The default final state and evidence remain readable here, and turning JavaScript on enables scenario and step controls.</p></noscript></div></details>'
}
function newcomer(onAnalytics=false,hasReplay=true,headingTag='h3',omitHeading=false){
 const tag=headingTag==='h2'?'h2':'h3'
 const replay=onAnalytics?'/labs/engineering-replays/#atif-replay':hasReplay?'#atif-replay':'https://dramdass.com/labs/engineering-replays/#atif-replay',cohort=onAnalytics?'/labs/engineering-replays/#verified-outcomes':'#verified-outcomes',own=onAnalytics?'#run-your-own':'/labs/chat-analytics/#run-your-own'
 const head=omitHeading?'':'<'+tag+' id="evals-start-heading">New to evaluating AI agents? Start here.</'+tag+'>'
 const aria=omitHeading?' aria-labelledby="evals-start-heading"':' aria-labelledby="evals-start-heading"'
 return '<section class="evals-start" id="evals-start"'+aria+'>'+head+'<ol><li><strong>What is an eval?</strong> A test of whether the output meets a requirement, independent of the agent claiming success.</li><li><strong>What is a trajectory?</strong> The recorded steps, tool calls, and observations behind the output. Agent Trajectory Interchange Format (ATIF) defines a standard format for exchanging these records.</li><li><strong><a href="'+replay+'">See a two-minute example</a></strong> comparing a full record with human messages only, or try the <a href="/labs/fpl-eval/">fantasy football walkthrough</a>.</li><li><strong>Use it with real work.</strong> <a href="'+cohort+'">See the public benchmark result</a> or <a href="'+own+'">audit your own agent logs</a>.</li></ol></section>'
}
function render(atifReplayHtml=''){
  const cohort='https://github.com/dramdass/atif-evals/blob/c037660b3e0cf525b0cbbe7a9a914dd751fcb8b8/examples/tb2-audit/results/terminus2-glm5-public-replay.md'
  const hasAtif=Boolean(atifReplayHtml)
  const rail=railGroups.map(g=>{
    const items=g.items.filter(([id])=>id!=='atif-replay'||hasAtif)
    return '<div class="replay-rail-group"><span class="replay-rail-heading">'+E(g.title)+'</span><ul>'+items.map(([id,label])=>{
      const measured=Object.hasOwn(definitions,id)&&definitions[id].kind==='Published measurement'
      return '<li><button type="button" class="replay-nav-item" data-replay-select="'+id+'" aria-pressed="'+(id==='modelplane'?'true':'false')+'"><span class="replay-nav-dot'+(measured?' replay-nav-dot-measured':'')+'" aria-hidden="true"></span><span>'+E(label)+'</span></button></li>'
    }).join('')+'</ul></div>'
  }).join('')
  const stageCards=ids.map(id=>replayCard(id,id==='modelplane')).join('')+(hasAtif?'<details id="atif-replay" class="replay-card" data-replay-item="atif-replay"><summary><span class="replay-badge">Synthetic illustration</span><strong>ATIF: what did an agent actually do?</strong></summary><div class="replay-card-body"><p class="replay-question">Compare a full record (messages, tool calls, and observations) with human messages only, then reveal the separate test of whether the generated code works.</p>'+atifReplayHtml+'<p><a href="https://github.com/dramdass/atif-visuals/tree/v0.1.9/examples/replay">Reproduce this synthetic fixture and viewer</a></p></div></details>':'')
  return '<article class="engineering-replays"><header class="replay-header"><p class="replay-kicker">Interactive Lab · deterministic models &amp; measured benchmarks</p><h1>Engineering replays</h1><p>Pick a system to inspect, adjust its controls, and step through the decision. Synthetic illustrations model design trade-offs while published measurements report recorded observations, without customer data or private traces.</p></header>'+
  '<section aria-labelledby="workbench-demos"><h2 class="replay-sr-only" id="workbench-demos">Interactive replay workbench</h2><div class="replay-workbench" data-replay-workbench><aside class="replay-rail" data-replay-rail hidden aria-label="Select a replay">'+rail+'</aside><div class="replay-stage" data-replay-stage>'+stageCards+'</div></div></section>'+
  '<section class="replay-footer-band" aria-label="Published benchmark cohort and archive"><div class="replay-source-panel" id="verified-outcomes"><span class="replay-badge replay-badge-measured">Published historical cohort</span><h2>When an agent reports completion</h2><p><strong>113 of 334</strong> runs marked complete with clean termination across 78 tasks failed an independent verifier (an automated test of the result): 33.8% (95% task-resampled interval 24.7% to 43.2%). The pinned Terminus2 + GLM-5 cohort contains 445 converted runs, 428 verifier-labeled runs, and 231 passes, excluding 17 runs without verifier labels. This cohort reports one historical submission from the public archive.</p><p><a href="'+cohort+'">Reproduce the recorded outcome audit and inspect the aggregate evidence ↗</a></p></div>'+
  '<details class="replay-disclosure" id="evals-primer"><summary id="evals-start-heading">New to evaluating AI agents? Start here.</summary>'+newcomer(false,hasAtif,'h3',true)+'</details>'+
  '<details class="replay-disclosure" id="further-evidence"><summary>Further engineering evidence (9 case studies)</summary><p>For these projects, the published figures, traces, or architecture notes are the evidence. A browser demo would add little.</p><ul class="replay-further">'+[['formal-verification','Formal verification and counterexamples'],['build-security-agent','Build-security agent evaluation'],['decision-models','Decision-model comparison'],['speech-pipeline','Speech inference experiments'],['model-adaptation','Historical model-adaptation programs'],['new-models','Muse / Ergo model serving measurements'],['pickllm','PickLLM trade-off studies'],['agent-evals','OutcomeRouter and independent evaluation'],['world-models','World-model research (in progress)']].map(([file,label])=>'<li><a href="'+CASE+file+'.md">'+E(label)+'</a></li>').join('')+'</ul><p><a href="https://github.com/dramdass/portfolio#full-case-study-archive">Browse the full case-study archive ↗</a> · <a href="https://github.com/dramdass/portfolio/tree/main/demos/engineering-replays">Run these demos locally ↗</a></p></details></section></article><script src="/assets/engineering-replays.js" defer></script><script src="/assets/atif-replay-v0.1.9/atif-replay.js" defer></script>'
}
function bind(root){
  for(const card of root.querySelectorAll('[data-replay]')){
    if(card.dataset.replayBound==='true')continue
    const id=card.dataset.replay,d=Object.hasOwn(definitions,id)?definitions[id]:null;if(!d)continue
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
  const workbench=root.querySelector('[data-replay-workbench]')
  const rail=workbench?.querySelector('[data-replay-rail]')
  const items=workbench?[...workbench.querySelectorAll('[data-replay-item]')]:[]
  const navButtons=rail?[...rail.querySelectorAll('[data-replay-select]')]:[]
  const selectItem=(id,{updateHash=false,scroll=false}={})=>{
    const card=items.find(el=>el.dataset.replayItem===id)||items[0]
    if(!card)return false
    for(const el of items){
      const active=el===card
      el.classList.toggle('is-active',active)
      if(active)el.open=true
    }
    for(const btn of navButtons){
      btn.setAttribute('aria-pressed',btn.dataset.replaySelect===card.dataset.replayItem?'true':'false')
    }
    if(updateHash&&globalThis.history?.replaceState){
      try{globalThis.history.replaceState(globalThis.history.state,'','#'+card.dataset.replayItem)}catch{}
    }
    if(scroll)card.scrollIntoView({block:'nearest'})
    return true
  }
  if(workbench&&rail&&items.length&&!workbench.dataset.workbenchReady){
    workbench.dataset.workbenchReady='true'
    rail.hidden=false
    for(const card of items){
      const sum=card.querySelector(':scope > summary')
      if(sum)sum.addEventListener('click',ev=>{if(workbench.dataset.workbenchReady==='true'&&card.classList.contains('is-active'))ev.preventDefault()})
    }
    navButtons.forEach((btn,idx)=>{
      btn.addEventListener('click',()=>selectItem(btn.dataset.replaySelect,{updateHash:true}))
      btn.addEventListener('keydown',ev=>{
        let next=null
        if(ev.key==='ArrowDown'||ev.key==='ArrowRight')next=(idx+1)%navButtons.length
        else if(ev.key==='ArrowUp'||ev.key==='ArrowLeft')next=(idx-1+navButtons.length)%navButtons.length
        else if(ev.key==='Home')next=0
        else if(ev.key==='End')next=navButtons.length-1
        if(next!==null){
          ev.preventDefault()
          navButtons[next].focus()
          selectItem(navButtons[next].dataset.replaySelect,{updateHash:true})
        }
      })
    })
  }
  function revealHash(){
    if(!globalThis.location||!globalThis.location.hash||globalThis.location.hash.length<2){
      if(items.length)selectItem('modelplane')
      return
    }
    let raw
    try{raw=decodeURIComponent(globalThis.location.hash.slice(1))}catch{return}
    const aliased=Object.hasOwn(hashAliases,raw)?hashAliases[raw]:raw
    if(items.some(el=>el.dataset.replayItem===aliased)){
      selectItem(aliased,{scroll:true})
      return
    }
    const doc=typeof root.getElementById==='function'?root:root.ownerDocument
    const target=doc?.getElementById(raw)
    if(!target)return
    const insideCard=target.closest('[data-replay-item]')
    if(insideCard){selectItem(insideCard.dataset.replayItem,{scroll:true});return}
    const disc=target.closest('details.replay-disclosure')
    if(disc)disc.open=true
    target.scrollIntoView({block:'start'})
  }
  revealHash()
  if(typeof globalThis.addEventListener==='function'&&!workbench?.dataset.hashBound){
    if(workbench)workbench.dataset.hashBound='1'
    globalThis.addEventListener('hashchange',revealHash)
  }
}
if(typeof document!=='undefined'){
  const ready=()=>bind(document)
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ready,{once:true});else ready()
}
return Object.freeze({ids:Object.freeze(ids),compute,render,renderFrame,bind,newcomer})
})()
