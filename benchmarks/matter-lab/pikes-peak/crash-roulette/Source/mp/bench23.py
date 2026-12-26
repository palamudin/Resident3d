"""R23 matched road runs. Reuse the Director replay and car 7 timing windows."""
def html23(h):
    old='<option>Road · R21 vs R22</option>'
    new='<option>Road · R22 vs R23</option>'
    if new in h:
        return h
    assert h.count(old)==1
    return h.replace(old,old+new)


def apply(s):
    if '<option>Road · R21 vs R22</option>' in s:
        s=html23(s)
    def edit(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old))
        s=s.replace(old,new)
    if "book={build:'R22'" in s:
        edit("book={build:'R22'","book={build:'R23'")
    edit("if(params.get('test')==='road22')", """if(params.get('test')==='road23')$('rpPlan').selectedIndex=10;
 if(params.get('test')==='road22')""")
    edit("const residentCounters=['isolate22'", """const residentCounters=['ownership23','roadVisible23','roadDraws23','buriedTris23','fullDetail23','isolate22'""")
    edit("  if(plan===9){", """  if(plan===10){
   if(hasGPU)for(const [leg,ownership23] of [0,1,1,0].entries()){
    push('Road','ownership23',ownership23?'R23':'R22',
     {...c,shot:1,bed:cam.graphics.bed,ownership23,isolate22:1,timing:0},30,'six');
    jobs.at(-1).repeat=leg<2?1:2
   }
  }else if(plan===9){""")
    for first in ["$('rpCameraBox').hidden=auto||", "$('rpDetail').disabled=!supports()||p===5||", "$('rpDetail').parentElement.hidden="]:
        edit(first+'p===7||p===8||p===9;',first+'p===7||p===8||p===9||p===10;')
    edit("label('rpAbout',p===9?", """label('rpAbout',p===10?'Four Director runs in order R22, R23, R23, R22. Each covers six surfaces in 30 seconds after a 3 s warm-up. The same road shader and replay run throughout. Contact Bed stays '+(cam.graphics.bed?'on':'off')+'. Change it in Graphics.':p===9?""")
    edit("label('rpMethod',p===9?", """label('rpMethod',p===10?(supports()?'Detailed GPU timing. ':'CPU and pacing only. ')+'For 1440p use Apex at 100%. Scaling compares matching views and lists the work submitted for each run.':p===9?""")
    edit("!live&&[7,8,9].includes(idx('Plan'))", "!live&&[7,8,9,10].includes(idx('Plan'))")
    edit("if(job.key==='isolate22')cam.graphics.isolate22=c.isolate22;", """if(job.key==='isolate22'||job.key==='ownership23')cam.graphics.isolate22=c.isolate22;
   if(job.key==='ownership23')cam.graphics.ownership23=c.ownership23;
   else if(['roadCache','resident21','isolate22'].includes(job.key))cam.graphics.ownership23=0;""")
    edit("if(saved.isolate22!=null)cam.graphics.isolate22=saved.isolate22;", """if(saved.isolate22!=null)cam.graphics.isolate22=saved.isolate22;
   if(saved.ownership23!=null)cam.graphics.ownership23=saved.ownership23;""")
    edit("if(job.key==='roadCache'||job.key==='resident21'||job.key==='isolate22'){",
         "if(job.key==='roadCache'||job.key==='resident21'||job.key==='isolate22'||job.key==='ownership23'){")
    edit("notes:['Road cache, Residen3d", """notes:['Road R22 vs R23 uses ownership23=0,1,1,0 with isolate22=1. roadVisible23 is the R22 triangle count on the same visible strips. roadTris21 is actual submission. fullDetail23 counts full detail triangles. roadDraws23 counts road draws. buriedTris23 counts omitted terrain triangles.',
    'road23.matched uses the first submission per 120 Hz replay tick shared by all four complete runs at equal resolution, camera, driver, surface, active peel count and visible road triangle count. GPU means use ticks with full timing in all four. overBudget counts draw intervals above budget plus tolerance. gpuMissed counts timed GPU spans above budget. skipped counts busy callbacks.',
    'Road cache, Residen3d""")
    # Pack only the fields needed for matching. Matching runs outside the timed interval.
    edit(" function impactStats(rows){", """ let legs23=[];
 function road23Stats(rows){
  const leg=new Map();
  for(const r of rows){
   const t=Math.round(r.time*120)-180;
   if(t<1||t>3600||leg.has(t))continue;
   const g=r.gpu;
   leg.set(t,{lens:r.camera,driver:r.driver,surface:r.surface,peels:r.activePeels,
    visible:r.roadVisible23,submitted:r.roadTris21,draws:r.roadDraws23,buried:r.buriedTris23,
    cpu:r.cpu,span:g?.span,road:g?.fine+(g?.columns??0),ground:g?.terrain})
  }
  legs23.push(leg);
  const visible=sum(rows.map(r=>r.roadVisible23)),saved=visible-sum(rows.map(r=>r.roadTris21));
  return {savedPerFrame:saved/rows.length,savedPct:visible>0?100*saved/visible:null,matched:null}
 }
 function matchRoad23(){
  const runs=book.runs;
  if(legs23.length!==4||runs.length!==4||runs.some(r=>r.status!=='Complete'||r.resized||r.size.join()!==runs[0].size.join()))return;
  const ticks=[],timed=[];
  for(const [t,a] of legs23[0]){
   const set=legs23.map(m=>m.get(t));
   if(!set.every(b=>b&&a.lens===b.lens&&a.driver===b.driver&&a.surface===b.surface&&a.peels===b.peels&&a.visible===b.visible))continue;
   ticks.push(t);
   if(set.every(b=>Number.isFinite(b.span)&&Number.isFinite(b.road)&&Number.isFinite(b.ground)))timed.push(t)
  }
  for(const [i,leg] of legs23.entries()){
   const avg=(a,k)=>a.length?sum(a.map(t=>leg.get(t)[k]))/a.length:null;
   const visible=avg(ticks,'visible'),submitted=avg(ticks,'submitted'),roadMs=avg(timed,'road'),terrainMs=avg(timed,'ground');
   runs[i].road23.matched={ticks:ticks.length,gpuN:timed.length,visible,submitted,
    savedPct:visible>0?100*(visible-submitted)/visible:null,draws:avg(ticks,'draws'),buried:avg(ticks,'buried'),
    cpuMs:avg(ticks,'cpu'),gpuMs:avg(timed,'span'),roadMs,terrainMs,combinedMs:timed.length?roadMs+terrainMs:null}
  }
 }
 function impactStats(rows){""")
    edit("  blobs=[];$('rpReview')", "  legs23=[];blobs=[];$('rpReview')")
    edit("    if(a.job.key==='isolate22')data.road22=road22Stats(a.rows);", """    if(a.job.key==='isolate22'||a.job.key==='ownership23')data.road22=road22Stats(a.rows);
    if(a.job.key==='ownership23')data.road23=road23Stats(a.rows);""")
    edit(" function complete(live){",""" function complete(live){
  if(legs23.length){matchRoad23();legs23=[]}""")
    edit("   if(a.road22){", """   if(a.road23){
    const matched=a.road23.matched;
    s+='<h3>Road geometry · R22 / R23 / R23 / R22</h3>'+
     '<p>All submissions. Visible is the cost in triangles of drawing the same strips at R22 density. Saved compares it to actual road triangles. Buried counts terrain triangles omitted below the road. Counts are means per frame.</p>'+
     table(['Run','Visible','Actual','Saved','Full detail','Road draws','Buried','All draws'],rows.map(v=>{
      const mean=(k,n=0)=>fmt(v.metrics[k].mean,n);
      return [v.id+' · '+v.value,mean('roadVisible23'),mean('roadTris21'),v.road23.savedPct==null?'—':fmt(v.road23.savedPct,1)+'%',mean('fullDetail23'),mean('roadDraws23',1),mean('buriedTris23'),mean('draws',1)]
     }));
    if(matched?.ticks){
     s+='<h3>Matched views · '+matched.ticks+' ticks</h3><p>One sample per shared simulation tick with the same lens, car, surface, livery activity and visible road count. GPU means use '+matched.gpuN+' ticks with complete GPU timing across all four runs. Times in ms.</p>'+
      table(['Run','Road tris','Road draws','Buried','CPU','GPU','Road','Ground','Road + ground'],rows.map(v=>{
       const q=v.road23.matched;
       return [v.id+' · '+v.value,fmt(q.submitted,0),fmt(q.draws,1),fmt(q.buried,0),...[q.cpuMs,q.gpuMs,q.roadMs,q.terrainMs,q.combinedMs].map(x=>fmt(x,3))]
      }));
     const delta=k=>{
      const v=rows.map(r=>r.road23.matched[k]);
      return v.every(Number.isFinite)?(v[1]-v[0]+v[2]-v[3])*.5:null
     };
     s+='<p>R23 minus R22 · GPU '+fmt(delta('gpuMs'),3)+' ms · Road + ground '+fmt(delta('combinedMs'),3)+' ms · CPU '+fmt(delta('cpuMs'),3)+' ms. Negative values mean less time.</p>'
    }else s+='<p>Matched views require all four complete runs at the same resolution with shared ticks.</p>'
   }
   if(a.road22){""")
    edit("s+='<p>Compare R21 with R22 peel to measure the order change. Compare the two R22 runs to measure the road shader. GPU times", """s+='<p>'+(a.road23?'Each window below includes every submitted frame in that run. ':'Compare R21 with R22 peel to measure the order change. Compare the two R22 runs to measure the road shader. ')+'GPU times""")
    edit("const data=rows.map(v=>[v.value,v.road22[key]]);", "const data=rows.map(v=>[v.id+' · '+v.value,v.road22[key]]);")
    edit("   if(r.road22){", """   o.gpuMissed=r.gpuFrames?r.gpuMissed:null;
   o.rafOffsetMax=r.rafLag.max;o.completionMax=r.queue.max;
   if(r.road23){
    o.setting_ownership23=r.settings.ownership23;
    o.road23_saved_triangles_mean=r.road23.savedPerFrame;
    o.road23_saved_pct=r.road23.savedPct;
    for(const [k,n] of Object.entries(r.road23.matched||{}))o['road23_matched_'+k]=n
   }
   if(r.road22){""")
    return s
