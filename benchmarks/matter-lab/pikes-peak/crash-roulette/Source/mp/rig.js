// Benchmark owns neither the normal drive-pacing samples nor the saved graphics profile.
// Each run gets its own rows; GPU callbacks close over those rows, never a global frame ID.
const rigLab=(()=>{
 const surfaces=['Tarmac','Gravel','Rain','Mud','Deep snow','Ice'];
 const lenses=['Chase','Director','Bumper','Cockpit','Wheel'];
 const features=[
  ['scale','Render scale',1],['aa','Anti-aliasing',1],['post','Post samples',1],
  ['road','Road relief',2],['material','Mineral detail',2],
  ['bed','Bed · gravel',2],['bed','Bed · snow',2,{surface:4}],['bed','Bed · ice',2,{surface:5}],
  ['trees','Tree distance',3],['forest','Pine branches',3,{trees:3}],['meadow','Grass density',3],['resident','Grass reuse',3],
  ['shadow','Shadow resolution',4],['cache','Shadow cache',4],['light','Shadow samples',4],['rich','Enhanced light',4],
  ['indirect','Horizon GI',4,{rich:1}],['multibounce','Light bounces',4,{rich:1,indirect:1}],
  ['reflections','Reflections',4,{surface:2,rich:1}],['sss','Leaf transmission',4],['grade','Colour grade',4],
  ['sky','Sky resolution',5],['weather','Cloud shadows',5],['air','Dust resolution',5],['fog','Dust march',5,{air:2}],
  ['surface','Six surfaces',5],['mirror','Mirror size',6,{shot:3}],['shot','Camera',6],['workers','Visibility workers',6],
  ['interval','Bot planning',6],['peel','Livery VFX',6],['front','Weather VFX',5],['sun','Sun angle',4]
 ];
 const special={shot:lenses,surface:surfaces,sun:['Morning','Golden hour','High sun'],interval:['6 Hz','12 Hz','15 Hz','30 Hz'],peel:['Off','On'],front:['Off','On']};
 const gpuLabels={span:'Frame span',scene:'Scene combined',terrain:'Terrain and coarse road',cars:'Cars and cockpit',vinyl:'Livery peel and sparks',
  columns:'Contact Bed shading',fine:'Near road shading',chips:'Loose particles',pine:'Procedural pines',grove:'Tree impostors',blades:'Grass and flowers',rain:'Precipitation and wave',dome:'Sky drawing',props:'Pickups and transparent FX',
  shadows:'Static shadows',vehicleShadow:'Vehicle shadows',mirror:'Mirrors',probe:'Canopy reflection',skyProbe:'Sky integration',sky:'Sky bake',
  meadow:'Grass compute',formation:'Relief formation',compaction:'Relief compaction',mineral:'Relief minerals',horizon:'Relief horizon',road:'Road relief compute',bed:'Contact Bed compute',deform:'Car deformation',peer:'Rival deformation',airClear:'Dust reset',airSeed:'Dust injection',airLight:'Dust lighting',volume:'Dust volume',march:'Dust ray march',
  bounce:'GI and shafts',firstBounce:'First diffuse return',post:'Post-processing',gaps:'Unattributed span'};
 const cpuLabels={cpu:'Main thread total',bots:'AI steering and control',planning:'AI route planning',vehicles:'Vehicle simulation',pair:'Car contacts',tracks:'Tyre and surface writes',pickups:'Pickups and pit repair',memory:'Track persistence',network:'Room sync',
  rules:'Race rules and road objects',tick:'Input, poses and tick work',dust:'Dust simulation',audio:'Audio control',camera:'Director and HUD',prepare:'View and frame setup',
  encodeCars:'Car updates and uploads',encodeRelief:'Road relief encoding',encodeBed:'Bed preparation and upload',encodeShadow:'Vegetation, shadows and probes',encodeScene:'Scene draw encoding',encodeFX:'Dust and post encoding',submitCPU:'Finish and submit',lite:'Lite rendering',tail:'Display and other work'};
 const counters=['draws','rivals','trees','nearTrees','pineParts','blades','blooms','shrubs','grassOverflow','grassReused','grassTilesBuilt','grassTilesHit','grassRootsBuilt','grassUncached',
  'shadowUpdate','shadowArea','air','airPixels','grassDraws','fov','passes','bedTiles','bedBytes','bedCapacity','cacheBytes','cells','samples','sweeps','loads','stones','movedL','bankedL','collapsedL',
  'cpuLanes','visibilityJobs','visibilityMs','visibilityHits','visibilityMiss','boundsSkipped','boundsTotal','botCalls','plans','planNew','planKit','planWeather','planWarning','planPeriodic','pairs','contacts','kitSwaps','waves','activePeels','pitting','wrecks','cuts'];
 const gpuKeys=Object.keys(gpuLabels),cpuKeys=Object.keys(cpuLabels);
 const fmt=(v,k=2)=>Number.isFinite(v)?v.toFixed(k):'—', pct=(a,v)=>a.length?a[Math.max(0,Math.ceil(v*a.length)-1)]:null;
 const sum=a=>a.reduce((n,v)=>n+v,0);
 function summary(values){
  const a=values.filter(Number.isFinite).sort((a,b)=>a-b),n=a.length;
  return {n,mean:n?sum(a)/n:null,p50:pct(a,.5),p95:pct(a,.95),p99:pct(a,.99),max:n?a[n-1]:null}
 }
 function breakdown(list){
  const t=list.filter(a=>a.gpu),intervals=list.map(a=>a.interval).sort((a,b)=>a-b),n=list.length,ms=sum(intervals);
  const stats=(k,a=list)=>summary(a.map(v=>v[k]));
  const base={frames:n,seconds:ms/1000,fps:ms>0?n*1000/ms:null,low:n?1000/summary(intervals.slice(-Math.ceil(n*.01))).mean:null,
   missed:list.filter(a=>a.interval>budget+Math.max(.15,budget*.03)).length,skipped:sum(list.map(a=>a.queued)),gpuFrames:t.length,
   gpuMissed:t.filter(a=>a.gpu.span>budget).length,cpuMissed:list.filter(a=>a.cpu>budget).length,
   intervals:summary(intervals),cpu:stats('cpu'),gpu:summary(t.map(a=>a.gpu.span)),submit:stats('submit'),queue:stats('queueMs'),rafLag:stats('rafOffset')};
  return base
 }
 function statsFor(list){
  const groups=(keys,read)=>Object.fromEntries(keys.map(k=>[k,summary(list.map(r=>read(r,k)))]));
  const parts=groups(gpuKeys,(r,k)=>r.gpu?.[k]);
  const queries={},sections=surfaces.map((surface,i)=>({surface,...breakdown(list.filter(v=>v.surface===i))})).filter(a=>a.frames);
  for(const r of list)queries[r.query]=(queries[r.query]||0)+1;
  const cpu=groups(cpuKeys,(r,k)=>k==='cpu'?r.cpu:r.parts[k]),metrics=groups(counters,(r,k)=>r[k]);
  const top=(a,k)=>Object.keys(a).filter(i=>i!==k&&a[i]>0).sort((i,j)=>a[j]-a[i])[0];
  const spikes=list.slice().sort((a,b)=>b.interval-a.interval).slice(0,16).map(r=>({frame:r.i,t:r.t,interval:r.interval,surface:r.surface,camera:r.camera,cpu:r.cpu,
   cpuStage:top(r.parts),gpu:r.gpu?.span,gpuStage:top(r.gpu||{},'span'),queue:r.queueMs,busy:r.queued,event:r.event}));
  const graph=[],stride=Math.max(1,Math.ceil(list.length/480));
  for(let i=0;i<list.length;i+=stride){
   const rows=list.slice(i,i+stride);
   graph.push([rows[0].t,...['interval','cpu','gpu'].map(k=>{const v=rows.map(a=>k==='gpu'?a.gpu?.span:a[k]).filter(Number.isFinite);return v.length?Math.max(...v):null})])
  }
  return {...breakdown(list),parts,cpuParts:cpu,metrics,sections,queries,spikes,graph,
   totals:Object.fromEntries(['botCalls','plans','planNew','planKit','planWeather','planWarning','planPeriodic','contacts','kitSwaps','waves','cuts','cells','sweeps','bedTiles','bedBytes','visibilityMs','visibilityJobs'].map(k=>[k,sum(list.map(r=>r[k]||0))]))}
 }
 const col=['run','frame','elapsed_ms','raf_ms','draw_interval_ms','submit_interval_ms','raf_offset_ms','completion_callback_ms','in_flight','busy_skips','callbacks','ticks','race_time_s','surface','camera','focus','event','station_m','speed_kmh','width','height','gpu_status','gpu_passes',...cpuKeys.map(k=>'cpu_'+k+'_ms'),...gpuKeys.map(k=>'gpu_'+k+'_ms'),...counters];
 const val=v=>typeof v==='number'&&Number.isFinite(v)?Math.round(v*1e5)/1e5:typeof v==='string'?v.replace(/[,\r\n]/g,' '):'';
 function packFrames(a){
  const lines=a.rows.map(r=>[a.id,r.i,r.t,r.now,r.interval,r.submit,r.rafOffset,r.queueMs,r.inFlight,r.queued,r.raf,r.steps,r.time,surfaces[r.surface],r.camera,r.driver,r.event,r.s,r.speed,r.w,r.h,r.query,r.passCount,
   ...cpuKeys.map(k=>k==='cpu'?r.cpu:r.parts[k]),...gpuKeys.map(k=>r.gpu?.[k]),...counters.map(k=>r[k])].map(val).join(','));
  return new Blob([lines.join('\r\n'),'\r\n'])
 }
 let active=null,book=null,blobs=[],index=0,tab=0,budget=1000/120,back='rr',saved=null,queue=[],finishing=false;
 const idx=id=>Math.max(0,$('rp'+id).selectedIndex||0);
 const supports=()=>!!(hasGPU&&device?.features?.has('timestamp-query'));
 const current=()=>({...cam.graphics,scale:cam.scale,air:cam.air,sun:cam.light});
 function config(){
  const m=modes[idx('Preset')-1];
  return {...current(),...m?.values,scale:[cam.scale,67,83,100,125,150,175,200][idx('Scale')],shot:idx('Cam'),interval:1,peel:1,front:1,surface:1}
 }
 function testPlan(){
  const plan=idx('Plan'),group=idx('Group'),jobs=[],c=config(),seconds=idx('Time')?10:5;
  const push=(name,key,value,settings,seconds,mode)=>jobs.push({name,key,value,settings,seconds,mode,repeat:1});
  if(plan===5){
   if(supports())for(const timing of [2,1,0])push('Timing overhead','timing',['Detailed','Standard','Off'][timing],{...c,timing},seconds,'sweep')
  }else if(plan===1||plan===2){
   features.forEach(([key,name,g,extra],i)=>{
    if(plan===2?key!=='bed':group===7?i!==idx('Feature'):group!==0&&g!==group)return;
    if(!hasGPU&&!['interval','surface','shot','scale','sun'].includes(key))return;
    const levels=special[key]?.map((name,value)=>({name,value}))||Array.from($(choices[key]).options,o=>({name:o.text||o.textContent||o.value,value:+o.value}));
    const valid=levels.filter(l=>(key!=='shadow'||l.value<=(device?.limits?.maxTextureDimension2D??8192))&&Number.isFinite(l.value)).sort((a,b)=>a.value-b.value);
    let base={...c,shot:0,...extra};
    if(['bed','material','road'].includes(key))base.shot=2;
    if(['air','fog'].includes(key))base.shot=1;
    if(key==='front')base.surface=4;
    for(const [j,l] of valid.entries()){
     if(idx('Steps')&&j>0&&j<valid.length-1)continue;
     push(name,key,l.name,{...base,[key]:l.value},seconds,'sweep')
    }
   });
   const once=jobs.slice();
   for(let j=1;j<=idx('Repeat');j++)for(const a of j%2?once.slice().reverse():once)jobs.push({...a,repeat:j+1});
  }else push(plan===0?'Six surfaces':plan===3?'Full heat':'Race', 'race',lenses[c.shot],c,plan===3?150:30,plan===0?'six':plan===3?'heat':'race');
  return jobs
 }
 function estimate(){
  const p=idx('Plan'),auto=p===1||p===2||p===5;
  $('rpAuto').hidden=!auto;$('rpCameraBox').hidden=auto;$('rpSingle').hidden=p!==1||idx('Group')!==7;
  $('rpGroup').disabled=$('rpSteps').disabled=p!==1;
  $('rpRepeat').disabled=p===5;$('rpDetail').disabled=!supports()||p===5;$('rpPreset').disabled=!hasGPU;
  const jobs=testPlan(),n=jobs.length,sec=sum(jobs.map(j=>j.seconds+3));
  label('rpEstimate',p===3?'Seven bots · until results':n+' run'+(n===1?'':'s')+'  /  ~'+Math.floor(sec/60)+' min '+Math.round(sec%60)+' s');
  label('rpDevice',(hasGPU?'WebGPU   /   '+(modes[idx('Preset')-1]?.name||cam.preset):'Lite')+'   /   Viewport '+innerWidth+' × '+innerHeight+'   /   '+(supports()?'GPU timestamps enabled':'CPU and pacing only'));
  label('rpAbout',auto?'Each test restarts the same seven cars. Three seconds of warm-up precede each sample. Conditions and cameras are matched within each feature.':'Seven bots on a fresh grid. '+(p===0?'Five seconds on each road, with a kit change midway through each leg.':'Natural pickups, collisions and pit stops.'));
  label('rpCaution',!n?p===5?'This test needs WebGPU timestamps.':'This group needs WebGPU.':auto?'Runs locally. Stop with F8 to keep completed samples.':'Keep this tab visible. F8 ends the capture.');
  $('rpStart').disabled=!n;
  label('rpMethod',p===5?'Same race and settings, three capture modes. Check how much measuring each pass changes the frame cost.':!supports()?'GPU pass timing is unavailable on this device. Missing readings stay blank.':[
   'Extra pass boundaries separate the cars, pines, grass, road and weather. Compare with Standard to check profiling overhead.',
   'Keeps the original draw order and combined scene pass. Compute passes are timed separately.',
   'No timestamp queries. Use this run to check the overhead of profiling.'
  ][idx('Detail')])
 }
 function open(from){
  if(active||finishing)return;
  back=from;$('rpConfig').hidden=false;$('rpResult').hidden=true;$('rpPanel').hidden=false;
  $('rpHistory').hidden=!book?.runs.length;estimate();$('rpStart').focus()
 }
 function close(){
  $('rpPanel').hidden=true;
  if(back==='rr')$('rrProfileOpen').focus();
  else if(back==='pause')$('rpReview').focus();
  else $('rpFromBench').focus()
 }
 function start(live=false){
  if(!ready||active||finishing||!live&&race.active)return;
  queue=live?[{name:'Live capture',key:'live',value:'F8',settings:current(),mode:'live',seconds:30,repeat:1}]:testPlan();
  if(!queue.length)return;
  if(live&&!rr.active)return;
  const hz=[120,60,90,117,144,165,240,360,480,500,540][idx('Target')];budget=1000/hz;
  const adapter=device?.adapterInfo;
  book={build:'R16',created:new Date().toISOString(),targetHz:hz,budgetMs:budget,renderer:hasGPU?'WebGPU':'Lite',timestampQuery:supports(),
   device:adapter?[adapter.vendor,adapter.architecture,adapter.device,adapter.description].filter(Boolean).join(' '):'',threads:navigator.hardwareConcurrency,
   dpr:devicePixelRatio,viewport:[innerWidth,innerHeight],timing:!supports()?'CPU only':!live&&idx('Plan')===5?'Overhead':['Detailed','Standard','Off'][idx('Detail')],
   notes:['Intervals measure submitted game frames, not display presentation. GPU groups time passes, including raster and memory cost. Blank means unavailable or inactive.',
    'Duration is in simulation seconds for controlled sweeps and the six-leg test. Per-plan and per-control times are averages. Timers can round individual calls to zero.',
    'CPU work includes callbacks skipped while the queue was busy. Queue callback time includes browser delay. Visibility worker time overlaps other work.',
    'Bed off keeps the same tyre simulation. Bot planning runs separately from 120 Hz steering and physics. Grass statistics arrive asynchronously.'],planned:queue.length,runs:[]};
  blobs=[];$('rpReview').hidden=true;saved=live?null:{...current(),sceneTime,liteCap,slowFrames};$('rpPanel').hidden=true;
  if(live&&rr.getPause())rr.action('Escape');
  launch()
 }
 function launch(){
  const job=queue.shift(),live=job.mode==='live',c=job.settings,level=c.timing??idx('Detail');
  if(!live){
   graphics(c,false);cam.light=c.sun;sceneTime=0;slowFrames=0;liteCap=saved.liteCap;rr.run(true);
   // 1.5 s stationary followed by 1.5 s on the move before sampling.
   rr.tick=-180;rr.time=-1.5;carry=0;last=0;
   if(c.shot===4){rr.director.target(-rr.drivers.indexOf(rr.director.driver));rr.director.select(8)}
  }
  const a=active={job,live,id:book.runs.length+1,rows:[],start:null,prev:null,stamp:0,done:false,lastPaint:-Infinity,steps:0,queued:0,raf:0,parts:{},counts:{},
   split:supports()&&level===0,noQuery:level===2,planned:job.mode==='sweep'||job.mode==='six',
   settings:{...c,...current(),timing:supports()?['Detailed','Standard','Off'][level]:'CPU only',blendFrames,preset:cam.preset,muted,fov:cam.fov},memory:{...bedMemory.stats},vis:null,cut:rr.director?.cut};
  a.mark=key=>{const t=performance.now();a.parts[key]=(a.parts[key]||0)+t-a.clock;a.clock=t};
  a.count=(key,n=1)=>{a.counts[key]=(a.counts[key]||0)+n};
  a.aiInterval=job.key==='interval'?[20,10,8,4][c.interval]/120-1e-8:.082;
  a.settings.planningHz=120/Math.ceil(a.aiInterval*120);
  a.warm=[];
  a.script=script;rr.probe=a;rr.frontFX=c.front!==0;rr.skinFX=c.peel!==0;
  if(job.mode==='sweep'&&job.key!=='front')rr.switchTo(c.surface);
  if(!live&&c.shot!==1&&c.shot!==4)rr.director.target(-rr.drivers.indexOf(rr.director.driver));
  $('rpMeter').hidden=false;label('rpLine',a.id+' / '+book.planned+'   '+job.name+'   ·   '+job.value);
  $('rpBar').style.width='0%';label('rpCount','Warm-up');label('rpLive','Seven cars  /  120 Hz simulation');redraw=true
 }
 // Scheduled changes run in physics time. They never operate in a peer room.
 function script(r){
  const a=active;if(!a?.planned)return;
  const tick=r.tick-180;
  if(tick<0)return;
  const j=Math.floor(tick/600),u=tick%600,changing=a.job.mode==='six';
  if(tick>=a.job.seconds*120)return;
  if(changing&&u===0||a.job.key==='front'&&tick===120){
   const d=r.drivers[j%r.drivers.length];r.author=d.id;
   const n=changing?j:4;
   if(r.surface!==n){r.switchTo(n);r.event={id:d.id,time:r.time,kind:'road'}}
  }
  if(changing&&u===300||a.job.key==='peel'&&(u===120||u===400)){
   const targets=changing?[r.drivers[0]]:r.drivers;
   for(const d of targets)r.equip(d,(d.kit+1)%6);
  }
 }
 function lens(model,lens){
  if(!active||active.live)return [model,lens];
  const camID=active.job.settings.shot;
  if(camID===1||camID===4)return [model,lens];
  return [rr.pose(rr.drivers[0].c),{...cam,mode:camID===2?2:camID===3?7:0,orbit:0,raise:0,zoom:1,drone:null,rear:false,roulette:rr,opponents:globalThis.peakRivals.map(rr.pose)}]
 }
 function begin(t){
  if(active){active.clock=t;active.frameStart=t}
 }
 function next(now,ticks,busy){
  const a=active;if(!a)return null;
  a.mark('camera');a.steps+=ticks;a.raf++;
  if(busy){a.queued++;a.waitCPU=(a.waitCPU||0)+performance.now()-a.frameStart;return null}
  return {now,steps:a.steps,queued:a.queued,raf:a.raf,query:a.noQuery?'disabled':'unsupported',probe:a}
 }
 function record(row,model,lens,gpu,w,h,s,air){
  const a=row.probe;if(!a||a!==active)return;
  delete row.probe;
  a.mark('tail');row.parts=a.parts;Object.assign(row,a.counts);

  row.cpu=performance.now()-a.frameStart+(a.waitCPU||0);
  const submit=performance.now(),now=row.now;
  row.interval=now-a.prev;row.submit=submit-a.stamp;
  a.prev=now;a.stamp=submit;a.raf=a.queued=a.steps=a.waitCPU=0;a.parts={};a.counts={};
  const d=rr.director,weather=rr.surface;
  row.surface=weather;row.time=rr.time;row.w=w;row.h=h;row.s=model.s;row.speed=model.speed*3.6;
  row.driver=model.netId;row.camera=lens.drone?d?.label||'Drone':lens.rear?'Reverse':lens.mode===7?'Cockpit':lens.mode===2?'Bumper':lens.mode===0?'Chase':'Mode '+lens.mode;
  row.cuts=d&&a.cut!=null?Math.max(0,d.cut-a.cut):0;a.cut=d?.cut;
  row.air=air;row.draws=s.calls;
  for(const k of counters)if(s[k]!=null)row[k]=typeof s[k]==='boolean'?+s[k]:s[k];
  const b=bedMemory.stats;
  for(const k in b){if(k==='bytes')row.cacheBytes=b[k];else row[k]=Math.max(0,b[k]-(a.memory[k]||0));a.memory[k]=b[k]}
  if(gpu){
   row.visibilityJobs=Math.max(0,(s.visibilityJobs||0)-(a.vis?.jobs??s.visibilityJobs??0));
   row.visibilityMs=Math.max(0,(s.visibilityMs||0)-(a.vis?.ms??s.visibilityMs??0));
   a.vis={jobs:s.visibilityJobs,ms:s.visibilityMs}
  }
  row.activePeels=row.pitting=row.wrecks=0;
  for(const o of rr.drivers){
   if(o.pitting)row.pitting++;
   if(o.c.crashing||o.c.wrecked)row.wrecks++;
   if(rr.skinFX&&o.c.vinyl&&rr.time-o.c.vinyl.at<1.92)row.activePeels++
  }
  const ev=rr.event;row.event=ev&&ev!==a.event?ev.kind+' #'+ev.id:'';a.event=ev;
  if(a.start===null&&!a.live)a.warm.push(row);
  if(a.start===null&&(a.live||rr.time>=1.5)){
   a.start=now;a.startRace=rr.time;a.round=rr.round;a.initial=[w,h];a.startPos=rr.drivers.map(d=>[d.c.s,d.c.x]);
  }else if(a.start!==null){
   row.i=a.rows.length+1;row.t=now-a.start;
   if(w!==a.initial[0]||h!==a.initial[1])a.resized=true;
   a.rows.push(row);
   const heat=a.job.mode==='heat',ended=heat&&(rr.again>0||rr.round!==a.round);
   const elapsed=a.planned?(rr.time-a.startRace):row.t*.001;
   const timeout=a.planned&&row.t>3000*a.job.seconds&&elapsed<a.job.seconds;
   if(ended||elapsed>=a.job.seconds-1e-6||timeout||a.rows.length>=90000){
    end(timeout?'Simulation stalled':a.rows.length>=90000?'Frame limit':heat&&!ended?'Heat timed out':'Complete',timeout||a.rows.length>=90000);return
   }
  }
  if(now-a.lastPaint>250){
   a.lastPaint=now;
   const t=a.start===null?0:a.planned?rr.time-a.startRace:(now-a.start)/1000,frames=a.rows.length;
   label('rpCount',a.start===null?'Warm-up':a.job.mode==='heat'?fmt(t,1)+' s':fmt(t,1)+' / '+a.job.seconds+' s');
   $('rpBar').style.width=(a.job.mode==='heat'?lim((Math.max(...rr.drivers.map(d=>d.c.s))-rr.start)/(rr.finish-rr.start)):t/a.job.seconds)*100+'%';
   label('rpLive',surfaces[weather]+'   /   '+row.camera+(frames?'   /   '+fmt(1000*frames/(now-a.start),1)+' fps   /   '+w+' × '+h:'   /   '+(a.live?'Live capture':'Grid reset')))
  }
 }
 function end(reason,abort=false){
  const a=active;if(!a)return;
  active=null;finishing=true;rr.probe=null;rr.frontFX=rr.skinFX=true;
  if(abort)queue=[];
  label('rpCount','Resolving');label('rpLive','Waiting for outstanding GPU samples…');
  if(!a.live){paused=true;updateMotor(.016)}
  else if(rr.active&&!rr.net&&!rr.getPause()&&a.rows.length)rr.action('Escape')
  const at=performance.now();
  function finish(){
   if(performance.now()-at<1800&&a.rows.slice(-16).some(r=>r.query==='pending'||hasGPU&&r.queueMs==null)){
    setTimeout(finish,30);return
   }
   if(a.rows.length){
    const data=statsFor(a.rows);
    const warmup={frames:a.warm.length,cpu:summary(a.warm.map(r=>r.cpu)),gpu:summary(a.warm.map(r=>r.gpu?.span)),
     passes:Object.fromEntries(gpuKeys.filter(k=>a.warm.some(r=>r.gpu?.[k]!=null)).map(k=>[k,summary(a.warm.map(r=>r.gpu?.[k]))]))};
    const totals=data.totals;
    const cost=(key,count)=>count?data.cpuParts[key].mean*data.cpuParts[key].n*1000/count:null;
    const sim=a.rows.reduce((n,r)=>n+r.steps,0)/120;
    const workload={simulationSeconds:sim,simRate:sim/data.seconds,usPerPlan:cost('planning',totals.plans),usPerControl:cost('bots',totals.botCalls)};
    a.warm.length=0;
    const rec={id:a.id,name:a.job.name,key:a.job.key,value:a.job.value,repeat:a.job.repeat,status:reason,
     settings:a.settings,workload,warmup,size:a.initial,resized:!!a.resized,start:a.startRace,positions:a.startPos,
     endTime:a.rows.at(-1).time,split:a.split, ...data};
    book.runs.push(rec);blobs.push(packFrames(a));a.rows.length=0;
   }
   if(!a.live){
    rr.stop();controlsOff();carry=0;last=0;
   }
   if(queue.length&&!document.hidden){
    setTimeout(()=>{finishing=false;if(queue.length&&!document.hidden){launch();return}complete(a.live)},100);return
   }
   complete(a.live)
  }
  setTimeout(finish,10)
 }
 function complete(live){
  finishing=false;queue=[];$('rpMeter').hidden=true;
  if(!live){
   graphics(saved,false);cam.light=saved.sun;sceneTime=saved.sceneTime;liteCap=saved.liteCap;slowFrames=saved.slowFrames;saved=null;pace.reset();redraw=true;rr.open();back='rr';
   if(book.runs.length)result();else open(back)
  }else if(book.runs.length){
   $('rpReview').hidden=false;
   if(!rr.active)return;
   if(!rr.net&&!rr.getPause())rr.action('Escape');
   if(rr.getPause()){back='pause';result()}
   else {label('rpLine','Capture saved');label('rpCount','Esc → Run report');label('rpLive','The room is still running.');
    $('rpMeter').hidden=false;setTimeout(()=>{if(!active&&!finishing)$('rpMeter').hidden=true},2700)}
  }
 }
 function stop(reason='Stopped'){queue=[];if(active)end(typeof reason==='string'?reason:'Stopped',true)}
 function f8(){
  if(active||finishing){stop();return}
  if(rr.active)start(true)
 }
 function key(e){
  if(!$('rpPanel').hidden){
   if(e.code==='Escape'&&!e.repeat)close();return true
  }
  if(e.code==='F8'&&(active||rr.active||finishing)){e.preventDefault();if(!e.repeat)f8();return true}
  if(active&&!active.live||finishing&&!rr.net){
   if(e.code==='Escape'&&!e.repeat)stop();return true
  }
  if(active?.live&&e.code==='Escape'){stop();return true}
  return false
 }
 const cpuNote='Main thread includes simulation work from busy callbacks. Worker time can overlap. Audio measures control work, excluding audio-thread synthesis.';
 const gpuNote='Rows show active samples only. Blank means inactive or unavailable. Timings include raster, memory and pipeline cost. The span includes gaps. Percentiles do not add.';
 const describe=(v)=>v.name+' · '+v.value+(v.repeat>1?' · '+v.repeat:'');
 function table(cols,rows){
  return '<div class="rpScroll"><table><thead><tr>'+cols.map(v=>'<th>'+v+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
 }
 function kpis(pairs){return '<div class="rpKP">'+pairs.map(([k,v])=>'<div><small>'+k+'</small><strong>'+v+'</strong></div>').join('')+'</div>'}
 function result(){
  index=0;tab=book.runs.length>1?0:1;$('rpPicker').hidden=false;
  $('rpPanel').hidden=false;$('rpConfig').hidden=true;$('rpResult').hidden=false;
  $('rpNew').hidden=rr.active;
  $('rpPick').innerHTML=book.runs.map(a=>'<option>'+a.id+' · '+describe(a)+'</option>').join('');$('rpPick').selectedIndex=index;
  label('rpSummary',book.renderer+'   /   '+book.timing+'   /   '+book.runs.length+' of '+book.planned+' runs   /   '+book.targetHz+' Hz · '+fmt(budget)+' ms budget');
  report();$('rpExit').focus()
 }
 const signed=n=>!Number.isFinite(n)?'—':'<span class="'+(n>.02?'rpWarn':'rpGood')+'">'+(n>0?'+':'')+fmt(n)+'</span>';
 function plot(graph){
  const top=Math.max(budget*1.45,...graph.map(a=>a[1])),step=950/graph.length;
  const y=m=>Math.max(1,114-110*m/top);
  return '<svg aria-label="Frame, CPU and GPU milliseconds over time" preserveAspectRatio="none" viewBox="0 0 950 116"><path stroke="#ffe194" stroke-dasharray="5 4" d="M0 '+y(budget)+'h950"/>'+
   ['#f37c46','#83befb','#51eed1'].map((c,j)=>{
    let line='',prev=false;
    graph.forEach((a,i)=>{const v=a[j+1];if(v==null){prev=false;return}line+=(prev?'L':'M')+fmt(i*step,1)+' '+fmt(y(v),1);prev=true});
    return line?'<path fill="none" stroke="'+c+'" stroke-width="1.65" d="'+line+'"/>':''
   }).join('')+'</svg>'
 }
 function report(){
  const a=book.runs[index];if(!a)return;
  for(let i=0;i<6;i++)$('rpT'+i).setAttribute('aria-pressed',String(i===tab));
  $('rpPicker').hidden=tab===0;
  label('rpRead',a.status+'  /  '+a.size.join(' × ')+'  /  '+fmt(a.seconds,1)+' s  /  '+a.frames+' frames'+(a.resized?'  /  Resolution changed':''));
  let s='';
  if(!tab){
   const rows=book.runs;
   s='<p>Changes are relative to the first level of each feature in the original order. Select a run for the individual timings.</p>'+
    table(['Test · setting','FPS','1% low','Frame P99','CPU P95','Δ CPU','GPU P95','Δ GPU','Skips'],rows.map((v,i)=>{
     const b=reference(v);
     return ['<button data-run="'+i+'">'+v.id+' · '+describe(v)+'</button>'+(v.status!=='Complete'||v.resized?' *':''),fmt(v.fps,1),fmt(v.low,1),fmt(v.intervals.p99),fmt(v.cpu.p95),signed(b?v.cpu.p95-b.cpu.p95:null),fmt(v.gpu.p95),signed(v.gpu.n&&b?.gpu.n?v.gpu.p95-b.gpu.p95:null),v.skipped]
    }))+'<p>Times in ms. * Partial or resized run. Camera and surface stay fixed within a graphics feature. AI changes can alter the racing line.</p>'
  }else if(tab===1){
   s=kpis([['FPS',fmt(a.fps,1)],['1% low',fmt(a.low,1)],['Frame P99',fmt(a.intervals.p99)],['CPU P95',fmt(a.cpu.p95)],['GPU P95',fmt(a.gpu.p95)],['Busy skips',a.skipped]])+
    plot(a.graph)+'<div class="rpFine"><span class="rpWarn">Frame interval</span> &nbsp; <span style="color:#83befb">CPU</span> &nbsp; <span class="rpGood">GPU span</span> &nbsp; • &nbsp; Peak ms per bin &nbsp; / &nbsp; Dashed line at '+fmt(budget)+' ms</div>'+
    table(['Milliseconds','N','Median','P95','P99','Max'],[['Frame interval',a.intervals],['Submission interval',a.submit],['Main thread',a.cpu],['GPU span',a.gpu],['Queue callback',a.queue],['RAF offset',a.rafLag]].map(([k,v])=>[k,v.n,...[v.p50,v.p95,v.p99,v.max].map(n=>fmt(n))]))+
    '<p>'+a.missed+' frames over budget + tolerance, '+a.cpuMissed+' CPU overruns, '+(a.gpuFrames?a.gpuMissed:'—')+' GPU overruns. Queue callback includes browser delay. Simulation ran at '+fmt(a.workload.simRate*100,1)+'% of real time. The chart measures submissions. Panel presentation is outside the browser timer.</p>'
  }else if(tab===2||tab===3){
   const gpu=tab===2,parts=gpu?a.parts:a.cpuParts,names=gpu?gpuLabels:cpuLabels;
   const values=Object.entries(parts).filter(([k,v])=>v.n&&k!== (gpu?'span':'cpu')).sort((x,y)=>y[1].mean*y[1].n-x[1].mean*x[1].n);
   const base=gpu?a.gpuFrames:a.frames;
   s=base?'<p>Sorted by cost per captured frame. P95 and max use frames where each group ran.</p>'+
    table(['Work · ms','Frames','Mean / frame','Median','P95','Max'],values.map(([k,v])=>[names[k],v.n,fmt(v.mean*v.n/base,3),fmt(v.p50,3),fmt(v.p95,3),fmt(v.max,3)])):'<p>No valid GPU queries on this run. Check WebGPU timestamp support and timing mode.</p>';
   s+='<p>'+(gpu?Object.entries(a.queries).map(([k,v])=>k+' '+v).join(' · ')+'<br>'+gpuNote:cpuNote)+'</p>';
   const t=a.totals;
   s+=gpu?kpis([['Mean draws',fmt(a.metrics.draws.mean,0)],['Bed tiles built',t.bedTiles],['Bed uploads',fmt(t.bedBytes/1048576,1)+' MiB'],['Max near pines',fmt(a.metrics.nearTrees.max,0)]]):
    kpis([['AI calls',t.botCalls],['Replans',t.plans],['µs / plan',fmt(a.workload.usPerPlan,1)],['µs / control',fmt(a.workload.usPerControl,1)],['Cells pressed',t.cells],['Workers · ms',a.metrics.visibilityMs.n?fmt(t.visibilityMs,1):'—']])+
    '<p>Replans by first trigger &nbsp; · &nbsp; '+t.planPeriodic+' timer &nbsp; / &nbsp; '+t.planNew+' new or recovered &nbsp; / &nbsp; '+t.planWeather+' road &nbsp; / &nbsp; '+t.planKit+' kit &nbsp; / &nbsp; '+t.planWarning+' warning. Per-call costs are averages from aggregate main-thread time.</p>'
  }else if(tab===4){
   s=table(['Surface','Frames','FPS','1% low','Frame P99','CPU P95','GPU P95','Skips'],a.sections.map(v=>[v.surface,v.frames,fmt(v.fps,1),fmt(v.low,1),fmt(v.intervals.p99),fmt(v.cpu.p95),fmt(v.gpu.p95),v.skipped]))+
    '<p>Frames use the active physics surface. A previous weather front can still be visible. The JSON includes workload totals and active pass counts.</p>'
  }else{
   s=table(['Frame · seconds','Camera','Road','ms','CPU · largest','GPU · largest','Busy','Event'],a.spikes.map(v=>['#'+v.frame+' · '+fmt(v.t/1000),v.camera,surfaces[v.surface],fmt(v.interval),fmt(v.cpu)+' '+(cpuLabels[v.cpuStage]||''),fmt(v.gpu)+' '+(gpuLabels[v.gpuStage]||''),v.busy,v.event]))+
    '<p>Largest groups on the same submitted frame. Queue depth and scheduling can shift a stall to a later frame.</p>'
  }
  $('rpBody').innerHTML=s
 }
 function reference(r){
  const first=book.runs.find(t=>t.repeat===1&&t.name===r.name);
  return book.runs.find(t=>t.repeat===r.repeat&&t.name===r.name&&t.value===first.value)
 }
 function packSummary(){
  const rows=book.runs.map(r=>{
   const ref=reference(r);
   const o={run:r.id,feature:r.name,level:r.value,repeat:r.repeat,status:r.status,backend:book.renderer,timing:r.settings.timing,
    targetHz:book.targetHz,width:r.size[0],height:r.size[1],resized:+r.resized,frames:r.frames,seconds:r.seconds,
    fps:r.fps,low1:r.low,skipped:r.skipped,overBudget:r.missed,gpuFrames:r.gpuFrames,
    frameP50:r.intervals.p50,frameP95:r.intervals.p95,frameP99:r.intervals.p99,frameMax:r.intervals.max,
    cpuP95:r.cpu.p95,gpuP95:r.gpu.p95,cpuDelta:ref?r.cpu.p95-ref.cpu.p95:null,gpuDelta:r.gpu.n&&ref?.gpu.n?r.gpu.p95-ref.gpu.p95:null,
    queueP95:r.queue.p95,submitP95:r.submit.p95,warmupGpuMax:r.warmup.gpu.max,warmupCpuMax:r.warmup.cpu.max,...r.workload,...r.totals};
   for(const k of [...Object.keys(choices),'sun','shot','planningHz','surface','peel','front'])o['setting_'+k]=r.settings[k];
   for(const [prefix,parts] of [['cpu',r.cpuParts],['gpu',r.parts]])for(const [k,s] of Object.entries(parts)){
    o[prefix+'_'+k+'_p95_ms']=s.p95;
    o[prefix+'_'+k+'_mean_per_frame_ms']=s.n?s.mean*s.n/(prefix==='cpu'?r.frames:r.gpuFrames):null;
   }
   return o
  });
  const keys=Object.keys(rows[0]);
  return [keys.join(','),...rows.map(row=>keys.map(k=>val(row[k])).join(','))].join('\r\n')+'\r\n'
 }
 $('rpStats').onclick=()=>download('-summary.csv','text/csv',[packSummary()]);
 function download(file,type,data){
  const a=document.createElement('a'),url=URL.createObjectURL(new Blob(data,{type}));
  a.href=url;a.download='Pikes-Peak-Roulette-'+book.created.replace(/[:.]/g,'-')+file;a.click();setTimeout(()=>URL.revokeObjectURL(url),30000)
 }
 $('rpCSV').onclick=()=>download('.csv','text/csv',[col.join(',')+'\r\n',...blobs]);
 $('rpJSON').onclick=()=>download('.json','application/json',[JSON.stringify(book)]);
 $('rpFeature').innerHTML=features.map(f=>'<option>'+f[1]+'</option>').join('');
 for(const id of ['Plan','Group','Feature','Steps','Time','Repeat','Detail','Preset','Scale','Target'])$('rp'+id).onchange=estimate;
 $('rpStart').onclick=()=>start();$('rpNew').onclick=()=>open(back);$('rpExit').onclick=close;
 $('rpHistory').onclick=result;$('rpF8').onclick=f8;$('rpReview').onclick=()=>{back='pause';result()};
 $('rpCancel').onclick=stop;$('rpPick').onchange=()=>{index=idx('Pick');report()};
 for(let i=0;i<6;i++)$('rpT'+i).onclick=()=>{tab=i;report()};
 $('rpBody').onclick=e=>{const k=e.target?.dataset?.run;if(k!=null){index=+k;$('rpPick').selectedIndex=index;tab=1;report()}};
 $('rrProfileOpen').onclick=()=>open('rr');$('rpFromBench').onclick=()=>open('bench');
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&(active||finishing))stop('Tab hidden')});
 return {get active(){return active},get lock(){return active&&!active.live||finishing&&!rr.net||!$('rpPanel').hidden},
  begin,next,record,script,lens,key,open,start,stop,get report(){return book},get files(){return blobs},plan:testPlan}
})();
