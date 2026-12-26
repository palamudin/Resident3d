"""R17. Graphics selection and a matched dust workload for both timing tools."""
def apply(s):
    def edit(old,new):
        nonlocal s
        assert s.count(old)==1, (old,s.count(old))
        s=s.replace(old,new)

    # Preserve renderer selection across quality presets, just like the grass
    # update policy. R16 and earlier profiles have no wake key.
    edit('<label>Dust ray march<select id="fogSteps">','''<label>Dust renderer<select id="wakeMode">
     <option value="1" selected>Residen3d field</option><option value="0">R16 ray march</option>
    </select></label>
    <label>R16 ray steps<select id="fogSteps">''')
    edit("choices.bed='bedMode';","choices.wake='wakeMode';choices.bed='bedMode';")
    edit('allowed.bed=[0,1];','allowed.wake=[0,1];allowed.bed=[0,1];')
    edit("config[key]:key==='bed'?1:", "config[key]:key==='wake'||key==='bed'?1:")
    edit("scale:cam.scale,bed:cam.graphics.bed,", "scale:cam.scale,wake:cam.graphics.wake,bed:cam.graphics.bed,")
    edit("$('fogSteps').disabled=air===0;", """$('fogSteps').disabled=air===0||!!detail.wake;
   $('wakeMode').disabled=air===0;""")
    edit("'Presets keep render scale and grass update mode.", """(detail.wake?'Dust resolution controls near particles and reconstruction. The SDF field uses a quarter of each dust target dimension. ':'R16 ray steps control the legacy volume renderer. ')+
    'Presets keep render scale, dust renderer and grass update mode.""")
    edit("'peak-graphics-16':'peak-lite-11'", "'peak-graphics-17':'peak-lite-11'")
    edit("const current=hasGPU?localStorage.getItem(key+'16')", "const current=hasGPU?localStorage.getItem(key+'17')??localStorage.getItem(key+'16')")

    # The normal driving timer handles inactive passes as zero, the detailed
    # capture retains blank cells. Both record the sum of active pass times
    # before computing percentiles. Never add the individual P95 values.
    edit("function makePassTimer(device){", """const wakeKeys=['airClear','airSeed','airLight','volume','march','wakeFar','wakeNear','wakeResolve','wakeSun'];
const wakeMetrics=['airPixels','wakeMode','wakeCulled','wakeFarCount','wakeNearCount','wakeTiles','wakeArea','wakeBoundsPx'];
function makePassTimer(device){""")
    edit("volume:0,march:0,post:0", "volume:0,march:0,wakeFar:0,wakeNear:0,wakeResolve:0,wakeSun:0,post:0")
    edit("gpu.span=total;row.gpu=gpu;", """let wakeMs=0;
      for(const key of wakeKeys)wakeMs+=gpu[key]??0;
      row.wakeMs=wakeMs;
      gpu.span=total;row.gpu=gpu;""")
    edit("settings.fog!==quality?.fog||", "settings.fog!==quality?.fog||settings.wake!==quality?.wake||")
    edit("['Dust off','Half-res dust','Full-res dust'][dust]+", """['Dust off','Half-res dust','Full-res dust'][dust]+
    (dust&&quality?(quality.wake?' · Residen3d field':' · R16 ray march'):'')+""")
    edit("row.grassDraws=stats.grassDraws;", """row.grassDraws=stats.grassDraws;
  for(const key of wakeMetrics)row[key]=stats[key];""")
    edit("key+=':workers:'+(s.workers??-1);", "key+=':workers:'+(s.workers??-1)+':wake:'+(s.wake??1);")
    edit("'probe','bounce','bed','peer'];","'probe','bounce','bed','peer','wakeFar','wakeNear','wakeResolve','wakeSun'];")
    edit("bounds_skipped,bounds_total';","bounds_skipped,bounds_total,gpu_wake_total_ms,'+wakeMetrics.join(',');")
    edit("r.visibilityMiss,r.boundsSkipped,r.boundsTotal\n", "r.visibilityMiss,r.boundsSkipped,r.boundsTotal,r.wakeMs,...wakeMetrics.map(k=>r[k])\n")
    edit("march:'Ray march',post:", "march:'Ray march',wakeSun:'Dust lighting',wakeFar:'Dust SDF',wakeNear:'Particles',wakeResolve:'Dust resolve',post:")
    edit("if(Number.isFinite(plants?.cpuLanes)){", """if(plants?.wakeMode===1&&Number.isFinite(plants?.wakeTiles)){
    extra.push('Dust · '+plants.wakeFarCount+' field sources · '+plants.wakeNearCount+' particles · '+plants.wakeCulled+' culled · '+plants.wakeTiles+' active tiles')
   }
   if(Number.isFinite(plants?.cpuLanes)){""")

    # Keep existing plan + feature indexes stable. Reproduce the lead-in of
    # Six surfaces up to the gravel leg, including its scripted kit changes.
    edit("Off / Standard / Detailed</option></select>", "Off / Standard / Detailed</option><option>Dust · R16 vs Residen3d</option></select>")
    edit("['fog','Dust march',5,{air:2}]", "['fog','R16 ray steps',5,{air:2,wake:0}]")
    edit("['sun','Sun angle',4]", "['sun','Sun angle',4],['wake','Dust renderer',5,{air:2,shot:0,surface:1}]")
    edit("const special={shot:lenses,", "const special={wake:['R16 ray march','Residen3d field'],shot:lenses,")
    edit("plan===1||plan===2){", "plan===1||plan===2||plan===6){")
    edit("if(plan===2?key!=='bed':", "if(plan===6?key!=='wake':plan===2?key!=='bed':")
    edit("push(name,key,l.name,{...base,[key]:l.value},seconds,'sweep')", """push(name,key,l.name,{...base,[key]:l.value},seconds,'sweep');
     if(key==='wake')jobs.at(-1).preRoll=5""")
    edit("auto=p===1||p===2||p===5;", "auto=p===1||p===2||p===5||p===6;")
    edit("sum(jobs.map(j=>j.seconds+3))", "sum(jobs.map(j=>j.seconds+3+(j.preRoll||0)))")
    edit("label('rpAbout',auto?'Each test restarts the same seven cars. Three seconds of warm-up precede each sample.", """label('rpAbout',jobs[0]?.key==='wake'?'Seven cars · Chase · full-resolution dust. Both runs repeat the first five seconds of Six surfaces on tarmac after warm-up. Timing starts on gravel.':auto?'Each test restarts the same seven cars. Warm-up takes three seconds, plus a five-second approach for the dust comparison.""")
    edit("book={build:'R16',","book={build:'R17',")
    edit("notes:['Intervals measure", """notes:['Dust A/B uses a five-second tarmac approach and times gravel in Chase. wakeMode 0 is the R16 ray march and 1 is the Residen3d field. Air pixels and tile area describe bounds, not fragment counts. Wake totals sum the dedicated passes within each timed frame, counting inactive passes as zero.',
    'Intervals measure""")
    edit("settings:{...c,...current(),timing:", "settings:{...c,...current(),preRoll:job.preRoll||0,timing:")
    edit("if(job.mode==='sweep'&&job.key!=='front')", "if(job.mode==='sweep'&&job.key!=='front'&&!job.preRoll)")
    edit("changing=a.job.mode==='six';", "changing=a.job.mode==='six'||(a.job.preRoll&&j<2);")
    edit("if(tick>=a.job.seconds*120)return;", "if(tick>=(a.job.seconds+(a.job.preRoll||0))*120)return;")
    edit("a.live||rr.time>=1.5)", "a.live||rr.time>=1.5+(a.job.preRoll||0))")
    edit("a.start===null?'Warm-up':a.job.mode", "a.start===null?(a.job.preRoll&&rr.time>=1.5?'Tarmac approach':'Warm-up'):a.job.mode")

    # Detailed diagnostics and raw export fields.
    edit("march:'Dust ray march',", "march:'Dust ray march',wakeSun:'Dust · sun projection',wakeFar:'Dust · SDF field',wakeNear:'Dust · near particles',wakeResolve:'Dust · resolve',")
    edit("prepare:'View and frame setup',", "prepare:'View and frame setup',wakePrep:'Dust culling and upload',wakeEncode:'Dust draw encoding',")
    edit("'air','airPixels','grassDraws'", "'air',...wakeMetrics,'grassDraws'")
    edit("gpu:summary(t.map(a=>a.gpu.span)),", "gpu:summary(t.map(a=>a.gpu.span)),wake:summary(t.map(a=>a.wakeMs)),")
    edit("'gpu_status','gpu_passes',...cpuKeys", "'gpu_status','gpu_passes','gpu_wake_total_ms',...cpuKeys")
    edit("r.query,r.passCount,\n", "r.query,r.passCount,r.wakeMs,\n")
    edit("const rows=book.runs;\n", "const rows=book.runs,compareDust=rows.some(v=>v.key==='wake');\n")
    edit("'Δ GPU','Skips'],rows.map", "'Δ GPU',...(compareDust?['Dust mean','Dust P95']:[]),'Skips'],rows.map")
    edit("v.gpu.p95-b.gpu.p95:null),v.skipped]", "v.gpu.p95-b.gpu.p95:null),...(compareDust?[fmt(v.wake.mean,3),fmt(v.wake.p95,3)]:[]),v.skipped]")
    edit("}else if(tab===4){", """ if(gpu&&a.metrics.wakeMode.n){
    const m=a.metrics;
    s+='<h3>Dust and smoke · '+(a.settings.wake?'Residen3d field':'R16 ray march')+'</h3>'+
     kpis([['GPU mean · ms',fmt(a.wake.mean,3)],['GPU P95 · ms',fmt(a.wake.p95,3)],['GPU max · ms',fmt(a.wake.max,3)],['Mean sources',fmt(m.air.mean,0)]])+
     '<p>Combined pass times per timed frame, including frames without a wake.</p>';
    if(a.settings.wake)s+=table(['Workload','Mean','P95','Max'],[['Culled','wakeCulled'],['Field sources','wakeFarCount'],['Near particles','wakeNearCount'],['Active tiles','wakeTiles'],['Tile area · px','wakeArea'],['SDF bounds incl. overlap · px','wakeBoundsPx']].map(([name,k])=>[name,fmt(m[k].mean,0),fmt(m[k].p95,0),fmt(m[k].max,0)]))+'<p>Tile area bounds the output. SDF bounds estimate covered pixels at field resolution, counting overlapping sources before depth and shape rejection.</p>'
   }
  }else if(tab===4){""")
    edit("queueP95:r.queue.p95,", "gpu_wake_total_mean_per_frame_ms:r.wake.mean,gpu_wake_total_p95_ms:r.wake.p95,gpu_wake_total_max_ms:r.wake.max,queueP95:r.queue.p95,")
    edit("for(const k of [...Object.keys(choices),'sun'", """for(const k of wakeMetrics){o[k+'_mean']=r.metrics[k].mean;o[k+'_p95']=r.metrics[k].p95}
   for(const k of [...Object.keys(choices),'sun'""")
    edit(" $('rpFeature').innerHTML=features.map", """ if(params.get('test')==='dust')$('rpPlan').selectedIndex=6;
 $('rpFeature').innerHTML=features.map""")
    return s
