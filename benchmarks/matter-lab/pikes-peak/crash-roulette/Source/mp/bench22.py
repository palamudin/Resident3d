"""Three controlled Director runs. Isolate the livery order and road pipeline."""
def apply(s):
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a))
        s=s.replace(a,b)
    opt='<option>Residen3d · R20 vs R21</option>'
    edit(opt,opt+'<option>Road · R21 vs R22</option>')
    edit("if(params.get('test')==='resident')", """if(params.get('test')==='road22')$('rpPlan').selectedIndex=9;
 if(params.get('test')==='resident')""")
    edit("const residentCounters=['resident21'", "const residentCounters=['isolate22','resident21'")
    edit("  if(plan===8){", """  if(plan===9){
   if(hasGPU)for(const [isolate22,title] of ['R21','R22 peel','R22 peel + road'].entries()){
    push('Road','isolate22',title,{...c,shot:1,bed:cam.graphics.bed,isolate22,timing:0},30,'six')
   }
  }else if(plan===8){""")
    for first in ["$('rpCameraBox').hidden=auto||", "$('rpDetail').disabled=!supports()||p===5||", "$('rpDetail').parentElement.hidden="]:
        edit(first+'p===7||p===8;',first+'p===7||p===8||p===9;')
    edit("label('rpAbout',p===8?", """label('rpAbout',p===9?'Three Director runs on six surfaces. R21 goes first. R22 changes the livery peel order, then adds the dedicated road shader. Each run warms up for three seconds and measures 30 seconds. Contact Bed stays '+(cam.graphics.bed?'on':'off')+'. Change it in Graphics.':p===8?""")
    edit("label('rpMethod',p===7||p===8?", """label('rpMethod',p===9?(supports()?'Detailed GPU timing. ':'CPU and pacing only. ')+'Choose Apex at 100% for the 1440p test. Scaling shows the full race and car 7 in deep snow and ice.':p===7||p===8?""")
    edit("!live&&[7,8].includes(idx('Plan'))", "!live&&[7,8,9].includes(idx('Plan'))")
    edit("if(job.key==='resident21')cam.graphics.resident21=c.resident21;", """if(job.key==='resident21')cam.graphics.resident21=c.resident21;
   if(job.key==='isolate22')cam.graphics.isolate22=c.isolate22;""")
    edit("if(saved.resident21!=null)cam.graphics.resident21=saved.resident21;", """if(saved.resident21!=null)cam.graphics.resident21=saved.resident21;
   if(saved.isolate22!=null)cam.graphics.isolate22=saved.isolate22;""")
    edit("if(job.key==='roadCache'||job.key==='resident21'){", "if(job.key==='roadCache'||job.key==='resident21'||job.key==='isolate22'){")
    edit("notes:['Residen3d compares", """notes:['Road test isolate22 = 0 for R21, 1 for R22 peel order, 2 for R22 peel and road shader. road22 uses 120 Hz ticks after the warm-up. Car 7 Impact windows use 2796 to 2999 in snow and 3325 to 3600 on ice. The combined GPU pass includes terrain, near road and any active Contact Bed shading. Road first is the fraction of submitted frames with earlyTerrain21 set.',
    'Residen3d compares""")
    edit(" function impactStats(rows){", """ function road22Stats(rows){
  const tick=r=>Math.round(r.time*120)-180;
  function sample(from,to,surface){
   const window=surface==null?rows:rows.filter(r=>tick(r)>=from&&tick(r)<to);
   const hits=surface==null?window:window.filter(r=>r.camera==='Impact'&&r.driver===7&&r.surface===surface);
   const timed=hits.map(r=>r.gpu).filter(g=>Number.isFinite(g?.span));
   const passes=timed.filter(g=>Number.isFinite(g.fine)&&Number.isFinite(g.terrain));
   const road=g=>g.fine+(g.columns??0);
   return {from,to,surface,frames:hits.length,windowFrames:window.length,ticks:new Set(hits.map(tick)).size,
    skipped:sum(hits.map(r=>r.queued)),cpu:summary(hits.map(r=>r.cpu)),gpu:summary(timed.map(g=>g.span)),
    gpuMissed:timed.length?timed.filter(g=>g.span>budget).length:null,
    road:summary(passes.map(road)),terrain:summary(passes.map(g=>g.terrain)),
    combined:summary(passes.map(g=>road(g)+g.terrain)),earlyTerrain21:summary(hits.map(r=>r.earlyTerrain21)).mean}
  }
  return {full:sample(null,null,null),snow:sample(2796,3000,4),ice:sample(3325,3601,5)}
 }
 function impactStats(rows){""")
    edit("    const data=statsFor(a.rows);","""    const data=statsFor(a.rows);
    if(a.job.key==='isolate22')data.road22=road22Stats(a.rows);""")
    edit("a.impact?'Both runs follow", "a.road22?'All runs use the same Director script.':a.impact?'Both runs follow")
    edit("   if(a.impact){", """   if(a.road22){
    s+='<p>Compare R21 with R22 peel to measure the order change. Compare the two R22 runs to measure the road shader. GPU times are in ms. Over counts spans above '+fmt(budget)+' ms. Skips count busy callbacks.</p>';
    for(const [key,title] of [['full','Full race'],['snow','Impact · car 7 · Deep snow · 23.300–25.000 s'],['ice','Impact · car 7 · Ice · 27.708–30.000 s']]){
     const data=rows.map(v=>[v.value,v.road22[key]]);
     s+='<h3>'+title+'</h3>'+
      table(['Run','GPU P95','Over / GPU N','Skips','Frames','GPU mean','CPU P95'],data.map(([label,q])=>
       [label,fmt(q.gpu.p95,3),q.gpu.n?q.gpuMissed+' / '+q.gpu.n:'—',q.skipped,q.frames,fmt(q.gpu.mean,3),fmt(q.cpu.p95,3)]))+
      table(['Run','Road + ground','Road first','Road','Ground','Sum P95','N'],data.map(([label,q])=>
       [label,fmt(q.combined.mean,3),q.earlyTerrain21==null?'—':fmt(100*q.earlyTerrain21,1)+'%',fmt(q.road.mean,3),fmt(q.terrain.mean,3),fmt(q.combined.p95,3),q.combined.n]))
    }
    s+='<p>Road includes Contact Bed shading. Ground includes the coarse road. Their sum is measured on each frame with both timings. Road first shows how often the detailed road drew ahead of the terrain. Car 7 counts include only the matching Impact camera, driver and surface.</p>'
   }
   if(a.impact){""")
    edit("   if(r.residency){", """   if(r.road22){
    o.setting_isolate22=r.settings.isolate22;
    for(const [view,q] of Object.entries(r.road22)){
     const p='road22_'+view+'_';
     for(const key of ['frames','windowFrames','ticks','skipped','gpuMissed','earlyTerrain21'])o[p+key]=q[key];
     for(const key of ['cpu','gpu','road','terrain','combined']){
      o[p+key+'_n']=q[key].n;
      for(const k of ['mean','p95'])o[p+key+'_'+k+'_ms']=q[key][k]
     }
    }
   }
   if(r.residency){""")
    return s
