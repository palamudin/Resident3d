 let legs25=[],restore25=null;
 function fieldStats25(rows){
  // Dynamic counters cover every physics step, even when a display skips
  // frames. Unlike GPU samples they must not be de-duplicated by display tick.
  const count=k=>rows.reduce((n,r)=>n+(r[k]||0),0),leg=new Map();
  for(const r of rows){
   const t=Math.round(r.time*120)-180;
   if(t<1||t>3600||leg.has(t))continue;
   const key=[r.camera,r.driver,r.fov,r.surface,r.activePeels,r.roadTris21,r.terrainTris21,
    r.grassBlocks21,r.grassDraws,r.bedCapacity].join('|');
   const g=r.gpu;
   leg.set(t,{key,draws:r.grassDraws,span:g?.span,blades:g?.blades,meadow:g?.meadow??(r.grassReused?0:null)})
  }
  legs25.push(leg);
  const rainSteps=count('rainSteps25');
  return {rainSteps,rainMs:rainSteps?count('rainMs25')/rainSteps:null,
   pages:count('flowPages25'),cells:count('flowCells25'),fused:count('fusedCells25'),
   hits:count('soilHits25'),fills:count('soilFills25'),samples:count('soilSample25'),matched:null}
 }
 function matchField25(){
  const runs=book.runs;
  if(legs25.length!==4||runs.length!==4||runs.some(r=>r.status!=='Complete'||r.resized||r.size.join()!==runs[0].size.join()))return;
  const ticks=[],timed=[];
  for(const [t,a] of legs25[0]){
   const set=legs25.map(m=>m.get(t));
   if(!set.every(b=>b?.key===a.key))continue;
   ticks.push(t);
   if(set.every(b=>Number.isFinite(b.span)&&Number.isFinite(b.blades)&&Number.isFinite(b.meadow)))timed.push(t)
  }
  for(const [i,leg] of legs25.entries()){
   const avg=(k,group=timed)=>group.length?sum(group.map(t=>leg.get(t)[k]))/group.length:null;
   const bladesMs=avg('blades'),meadowMs=avg('meadow');
   runs[i].field25.matched={ticks:ticks.length,gpuN:timed.length,draws:avg('draws',ticks),
    bladesMs,meadowMs,totalMs:timed.length?bladesMs+meadowMs:null,spanMs:avg('span')}
  }
 }
 function showField25(rows){
  const h='<h3>Grass and water · R24 / R25 / R25 / R24</h3>';
  const runs=rows.map(r=>r.field25),m=runs[0].matched;
  const pct25=(a,b)=>b?fmt(100*a/b,1)+'%':'—';
  const cpu=table(['Run','Rain ticks','Water ms / tick','Span cells','Fused','Soil samples','Cache hits'],rows.map((r,i)=>{
   const v=runs[i];
   return [r.id+' · '+r.value,v.rainSteps,fmt(v.rainMs,3),v.cells.toLocaleString(),pct25(v.fused,v.cells),v.samples,pct25(v.hits,v.hits+v.fills)]
  }));
  let s=h;
  if(!m)s+='<p>Finish all four runs at one resolution for a paired comparison.</p>';
  else{
   s+='<p>'+m.ticks+' common views · '+m.gpuN+' with complete GPU queries. Mean GPU milliseconds per matched frame.</p>';
   const cols=['bladesMs','meadowMs','totalMs','spanMs'];
   const data=rows.map((r,i)=>[r.id+' · '+r.value,fmt(runs[i].matched.draws,1),...cols.map(k=>fmt(runs[i].matched[k],3))]);
   const delta=a=>a.every(Number.isFinite)?fmt(((a[1]-a[0])+(a[2]-a[3]))*.5,3):'—';
   data.push(['R25 minus R24','',...cols.map(k=>delta(runs.map(v=>v.matched[k])))]);
   s+=table(['Run','Draws','Blades + flowers','Selection','Grass total','GPU span'],data);
   if(runs.every(v=>v.rainSteps===600&&v.cells===runs[0].cells)&&runs[0].cells)
    s+='<p>Water CPU · R25 minus R24 &nbsp; '+delta(runs.map(v=>v.rainMs))+' ms per rain tick. Negative differences mean less time.</p>';
   else s+='<p>Check the water workload before comparing CPU times. Tick or cell counts differ or there was no flow.</p>'
  }
  return s+cpu+'<p>Water includes surface updates during the rain section. Fused counts cells that avoided a second visit across the replay. Cache hits cover newly received grass samples only. GPU and CPU times overlap.</p>'
 }
