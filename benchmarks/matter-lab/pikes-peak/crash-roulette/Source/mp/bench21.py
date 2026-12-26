"""Compare R20 and R21 with the same course, Director clock and Contact Bed."""
def apply(s):
    def edit(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    # Keep existing plans, URLs and the default six-surface test unchanged.
    edit('<option>Road cache · R19 vs R20</option>',
         '<option>Road cache · R19 vs R20</option><option>Residen3d · R20 vs R21</option>')
    edit("if(params.get('test')==='roadcache')$('rpPlan').selectedIndex=7;",
         """if(params.get('test')==='roadcache')$('rpPlan').selectedIndex=7;
 if(params.get('test')==='resident')$('rpPlan').selectedIndex=8;""")
    edit('  if(plan===7){', """  if(plan===8){
   if(hasGPU)for(const resident21 of [0,1]){
    push('Residen3d','resident21',resident21?'R21 · Resident':'R20 · Baseline',
     {...c,shot:1,bed:cam.graphics.bed,resident21,timing:0},30,'six')
   }
  }else if(plan===7){""")
    edit("$('rpCameraBox').hidden=auto||p===7;", "$('rpCameraBox').hidden=auto||p===7||p===8;")
    edit("$('rpDetail').disabled=!supports()||p===5||p===7;", "$('rpDetail').disabled=!supports()||p===5||p===7||p===8;")
    edit("$('rpDetail').parentElement.hidden=p===7;", "$('rpDetail').parentElement.hidden=p===7||p===8;")
    edit("label('rpAbout',p===7?", """label('rpAbout',p===8?'R20 baseline, then R21. Both runs use the same seven cars, six surfaces and Director cuts. Each has a three-second warm-up and 30 seconds of measurement. Contact Bed stays '+(cam.graphics.bed?'on':'off')+' for both runs. Change it in Graphics.':p===7?""")
    edit("label('rpMethod',p===7?", "label('rpMethod',p===7||p===8?")
    edit("!live&&idx('Plan')===7?'Detailed':", "!live&&[7,8].includes(idx('Plan'))?'Detailed':")
    # graphics() replaces all graphics settings, dropping transient switches.
    # Set this switch after graphics() and keep it out of saved user preferences.
    edit("if(job.key==='roadCache')cam.graphics.roadCache=c.roadCache;", """if(job.key==='roadCache')cam.graphics.roadCache=c.roadCache;
   if(job.key==='resident21')cam.graphics.resident21=c.resident21;""")
    edit("if(saved.roadCache!=null)cam.graphics.roadCache=saved.roadCache;", """if(saved.roadCache!=null)cam.graphics.roadCache=saved.roadCache;
   if(saved.resident21!=null)cam.graphics.resident21=saved.resident21;""")
    edit("if(job.key==='roadCache'){", "if(job.key==='roadCache'||job.key==='resident21'){")
    edit("if(a.job.key==='roadCache')data.impact=impactStats(a.rows);", """if(a.job.key==='roadCache'||a.job.key==='resident21')data.impact=impactStats(a.rows);
    if(a.job.key==='resident21')data.residency=residency(a.rows);""")

    # The standard counters path exports raw frame values and JSON distributions.
    # Also report the camera interval separately so a slow shot cannot be
    # masked by a less costly camera. Ignore untimed samples for GPU arithmetic.
    edit(" const counters=['draws',", """ const residentCounters=['resident21','roadTris21','roadFull21','grassBlocks21','grassFull21','terrainTris21','terrainFull21','earlyTerrain21'];
 const counters=['draws',""")
    edit("'activePeels','pitting','wrecks','cuts'];","'activePeels','pitting','wrecks','cuts',...residentCounters];")
    edit(" function impactStats(rows){", """ function residency(rows){
  const timed=rows.map(r=>r.gpu).filter(g=>Number.isFinite(g?.fine)&&Number.isFinite(g.terrain)&&Number.isFinite(g.blades));
  const count=k=>summary(rows.map(r=>r[k])).mean;
  const road=g=>g.fine+(g.columns??0);
  const ms=read=>summary(timed.map(read)).mean;
  return {gpuN:timed.length,roadMs:ms(road),terrainMs:ms(g=>g.terrain),bladesMs:ms(g=>g.blades),
   meadowMs:ms(g=>g.meadow??0),drawMs:ms(g=>road(g)+g.terrain+g.blades),
   ...Object.fromEntries(residentCounters.map(k=>[k,count(k)]))}
 }
 function impactStats(rows){""")
    edit("cpu:summary(hits.map(r=>r.cpu)),gpu,fine,", "cpu:summary(hits.map(r=>r.cpu)),gpu,fine,residency:residency(hits),")
    edit("table(['Road path','Frames','Ticks',", "table(['Renderer','Frames','Ticks',")
    edit("  }else if(tab===1){", """   if(a.residency){
    const both=rows.flatMap(v=>[[v,'Full run',v.residency],[v,'Impact',v.impact.residency]]);
    const skip=(n,total)=>n!=null&&total>0?fmt(100*(1-n/total),1)+'%':'—';
    s+='<h3>GPU time · matched passes</h3>'+
     table(['Renderer','View','Bed','GPU N','Road','Terrain','Grass','Combined','Selection'],both.map(([v,scope,q])=>
      [v.value,scope,v.settings.bed?'On':'Off',q.gpuN,...[q.roadMs,q.terrainMs,q.bladesMs,q.drawMs,q.meadowMs].map(n=>fmt(n,3))]))+
     '<p>Means in ms per timed frame. Road includes Contact Bed shading. Combined sums road, terrain and grass. Selection times grass preparation separately.</p>'+
     '<h3>Submitted work</h3>'+table(['Renderer','View','Ground tris','Skipped','Road tris','Skipped','Grass groups','Skipped','Road first'],both.map(([v,scope,q])=>
      [v.value,scope,fmt(q.terrainTris21,0),skip(q.terrainTris21,q.terrainFull21),fmt(q.roadTris21,0),skip(q.roadTris21,q.roadFull21),
       fmt(q.grassBlocks21,0),skip(q.grassBlocks21,q.grassFull21),q.earlyTerrain21==null?'—':fmt(100*q.earlyTerrain21,1)+'%']))+
     '<p>Mean static terrain triangles, detailed road triangles and grass workgroups per frame. Road first shows how often the road occludes terrain before shading. Compare GPU times to judge the savings.</p>'
   }
  }else if(tab===1){""")
    edit("setting_roadCache:r.settings.roadCache,impact_frames:", "setting_roadCache:r.settings.roadCache??r.metrics.roadCache.mean,impact_frames:")
    edit("   for(const k of wakeMetrics){o[k+'_mean']", """   for(const k of residentCounters)o[k+'_mean']=r.metrics[k].mean;
   if(r.residency){
    o.setting_resident21=r.settings.resident21;
    for(const [prefix,z] of [['',r.residency],['impact_',r.impact.residency]]){
     o[prefix+'resident_gpu_n']=z.gpuN;
     for(const k of ['road','terrain','blades','draw','meadow'])o[prefix+'resident_'+k+'_mean_ms']=z[k+'Ms']
    }
    for(const k of residentCounters)o['impact_'+k+'_mean']=r.impact.residency[k]
   }
   for(const k of wakeMetrics){o[k+'_mean']""")
    edit("notes:['Dust A/B uses", """notes:['Residen3d compares R20 with R21 using one Contact Bed setting. resident21 selects the path. roadTris21 and roadFull21 count submitted versus full road triangles. grassBlocks21 and grassFull21 count dispatched versus full meadow workgroups. terrainTris21 and terrainFull21 count submitted versus sphere-visible static ground triangles. earlyTerrain21 marks frames with fine road before ground. In residency, drawMs sums road including columns, terrain and blades. meadowMs counts selection separately. All pass means use matched detailed GPU samples.',
    'Dust A/B uses""")
    return s
