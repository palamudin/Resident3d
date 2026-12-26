from pathlib import Path
def apply(s):
    def edit(old,new,n=1):
        nonlocal s
        assert s.count(old)==n,(old,s.count(old))
        s=s.replace(old,new)
    old='<option>Road · R22 vs R23</option>'
    edit(old,old+'<option>Shading · R23 vs R24</option><option>Shading · Pixel lab</option><option>Shading · Unsplit scene</option>')
    edit("book={build:'R23'","book={build:'R24'")
    edit("if(params.get('test')==='road23')","""if(params.get('test')==='shade24')$('rpPlan').selectedIndex=11;
 if(params.get('test')==='pixels')$('rpPlan').selectedIndex=12;
 if(params.get('test')==='scene24')$('rpPlan').selectedIndex=13;
 if(params.get('test')==='road23')""")
    edit(" const gpuLabels={span:",Path(__file__).with_name('stats24.js').read_text()+""" const gpuLabels={...probes24,labScene:'Lab scene road',span:""")
    edit(" const residentCounters=['ownership23'", " const residentCounters=['path24','labCount24','labOrder24','ownership23'")
    edit("  if(plan===10){","""  if(plan===11||plan===13){
   if(hasGPU)for(const [leg,path24] of [0,1,1,0].entries()){
    push(plan===13?'Unsplit scene':'Shading','ownership23',path24?'R24':'R23',
     {...c,shot:1,bed:cam.graphics.bed,ownership23:1,isolate22:1,path24,timing:plan===13?1:0},30,'six');
    jobs.at(-1).repeat=leg<2?1:2
   }
  }else if(plan===12){
   if(supports())push('Shading','ownership23','Pixel lab',
     {...c,shot:1,bed:cam.graphics.bed,ownership23:1,isolate22:1,path24:1,lab24:1,timing:0},30,'six')
  }else if(plan===10){""")
    edit('||p===9||p===10;','||p===9||p>=10;',3)
    edit("label('rpAbout',p===10?", """label('rpAbout',p===12?'One 30 s Director replay across six surfaces. Every twentieth rendered frame compares eight offscreen versions of the same visible road. Only the normal image is displayed.':p===11||p===13?'R23 → R24 → R24 → R23. Four 30 s runs across six surfaces. Same geometry, Water v2 and Contact Bed '+(cam.graphics.bed?'on.':'off.')+(p===13?' Original combined scene pass.':' Timed road and terrain passes.'):p===10?""")
    edit("label('rpMethod',p===10?", """label('rpMethod',p===12?'Offscreen tests add GPU time. Compare the dedicated sample table. This run is unsuitable for FPS comparisons.':p===11||p===13?(supports()?(p===13?'Standard timing. ':'Detailed timing. '):'CPU and pacing only. ')+'Scaling compares shared views. Use the same render resolution for all four runs.':p===10?""")
    edit("!n?p===5?'This test needs WebGPU timestamps.'","!n?p===5||p===12?'This test needs WebGPU timestamps.'")
    edit("!live&&[7,8,9,10].includes(idx('Plan'))", "!live&&idx('Plan')===13?'Standard':!live&&[7,8,9,10,11,12].includes(idx('Plan'))")
    edit(" function start(live=false){",""" let loading24=false;
 async function start(live=false){
  if(loading24)return;
  if(!live&&idx('Plan')===12&&supports()&&ready&&!active&&!finishing&&!race.active){
   loading24=true;$('rpStart').disabled=true;label('rpCaution','Preparing offscreen road pipelines…');
   try{await renderer.prepareLab24()}
   catch(e){label('rpCaution','Pixel lab unavailable · '+diagnostic(e));return}
   finally{loading24=false;$('rpStart').disabled=false}
   if($('rpPanel').hidden||idx('Plan')!==12||document.hidden)return;
   estimate()
  }""")
    edit("   if(job.key==='ownership23')cam.graphics.ownership23=c.ownership23;","""   if(job.key==='ownership23'){
    cam.graphics.ownership23=c.ownership23;
    cam.graphics.path24=c.path24??0
   }""")
    edit("if(saved.ownership23!=null)cam.graphics.ownership23=saved.ownership23;", """if(saved.ownership23!=null)cam.graphics.ownership23=saved.ownership23;
   if(saved.path24!=null)cam.graphics.path24=saved.path24;
   renderer.releaseLab24?.();""")
    edit("notes:['Road R22 vs R23 uses", """notes:['R24 paths hold geometry and water fixed. path24=0 uses R23 shading, path24=1 enables the specialized shader. Lab times exclude occluder setup and include target writes. Lab frame spans include all probes. Half scale uses the same indices and different derivatives. Material is a diagnostic output with final light and fog omitted. Mesh uses interpolated normals and mesh depth. Samples rotate order every 20 submissions.',
    'Road R22 vs R23 uses""")
    edit("visible:r.roadVisible23,submitted:r.roadTris21,draws:r.roadDraws23,buried:r.buriedTris23,", """visible:r.roadVisible23,submitted:r.roadTris21,draws:r.roadDraws23,buried:r.buriedTris23,
    groundTris:r.terrainTris21,bed:r.bedCapacity,fov:r.fov,""")
    edit("   ticks.push(t);\n   if(set.every(b=>Number.isFinite(b.span)&&Number.isFinite(b.road)&&Number.isFinite(b.ground)))timed.push(t)", """   if(runs[0].name!=='Road'&&!set.every(b=>a.submitted===b.submitted&&a.draws===b.draws&&a.groundTris===b.groundTris&&a.bed===b.bed&&a.fov===b.fov))continue;
   ticks.push(t);
   if(set.every(b=>Number.isFinite(b.span)&&(runs[0].name==='Unsplit scene'||Number.isFinite(b.road)&&Number.isFinite(b.ground))))timed.push(t)""")
    edit("const avg=(a,k)=>a.length?sum(a.map(t=>leg.get(t)[k]))/a.length:null;","const avg=(a,k)=>a.length&&a.every(t=>Number.isFinite(leg.get(t)[k]))?sum(a.map(t=>leg.get(t)[k]))/a.length:null;")
    edit("combinedMs:timed.length?roadMs+terrainMs:null","combinedMs:roadMs!=null&&terrainMs!=null?roadMs+terrainMs:null")
    edit("    if(a.job.key==='isolate22'||a.job.key==='ownership23')data.road22=road22Stats(a.rows);", """    if(a.job.settings.lab24)data.pixels24=stats24(a.rows);
    else if(a.job.key==='isolate22'||a.job.key==='ownership23'&&a.job.name!=='Unsplit scene')data.road22=road22Stats(a.rows);""")
    edit("if(a.job.key==='ownership23')data.road23=road23Stats(a.rows);","if(a.job.key==='ownership23'&&!a.job.settings.lab24)data.road23=road23Stats(a.rows);")
    edit("   if(a.road23){\n    const matched=a.road23.matched;", """   if(a.pixels24)s=showLab24(a)+s;
   if(a.road23){
    const shading24=a.name!=='Road';
    const matched=a.road23.matched;""")
    edit("s+='<h3>Road geometry · R22 / R23 / R23 / R22</h3>'+","s+=(shading24?'<h3>Shading · R23 / R24 / R24 / R23</h3><p>Matched ticks require equal submitted road and terrain triangles and road draw counts. The unsplit test times the whole frame without per-material boundaries.</p>':'<h3>Road geometry · R22 / R23 / R23 / R22</h3>')+")
    edit("s+='<p>R23 minus R22 · GPU '","s+='<p>'+(shading24?'R24 minus R23':'R23 minus R22')+' · GPU '")
    edit("   o.gpuMissed=r.gpuFrames?", """   o.setting_path24=r.settings.path24??r.metrics.path24.mean;
   if(r.pixels24){
    o.lab_samples=r.pixels24.all.n;
    for(const [key,v] of Object.entries(r.pixels24.all))if(v?.n!=null)o['pixel_'+key+'_ms']=v.mean
   }
   o.gpuMissed=r.gpuFrames?""")
    edit('tab=book.runs.length>1?0:1;', 'tab=book.runs.length>1||book.runs[0]?.pixels24?0:1;')
    # A revised wet line can move a Director cut. Read actual observations
    # including separated visits to the same driver in the same surface.
    edit('Car 7 Impact windows use 2796 to 2999 in snow and 3325 to 3600 on ice.',
         'Car 7 samples use the observed Impact view on each surface. Bounds are the first and last observed ticks, ending one tick after the last. Intervening cuts are excluded.')
    edit(' · 23.300–25.000 s','')
    edit(' · 27.708–30.000 s','')
    edit("""  function sample(from,to,surface){
   const window=surface==null?rows:rows.filter(r=>tick(r)>=from&&tick(r)<to);
   const hits=surface==null?window:window.filter(r=>r.camera==='Impact'&&r.driver===7&&r.surface===surface);""",
    """  function sample(surface){
   const hits=surface==null?rows:rows.filter(r=>r.camera==='Impact'&&r.driver===7&&r.surface===surface);
   const bounds=surface!=null&&hits.length>0;
   const from=bounds?tick(hits[0]):null,to=bounds?tick(hits.at(-1))+1:null;
   const window=bounds?rows.filter(r=>tick(r)>=from&&tick(r)<to):hits;""")
    edit('full:sample(null,null,null),snow:sample(2796,3000,4),ice:sample(3325,3601,5)',
         'full:sample(null),snow:sample(4),ice:sample(5)')
    return s
