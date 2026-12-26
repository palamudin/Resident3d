"""R18.1 graphics migration and matched Air Study comparison for Crash Roulette."""
def apply(s):
    def edit(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    # A profile saved under 18 can intentionally choose 1. Only migrate
    # the previous default on older profiles, keeping a legacy 0 intact.
    edit('<option value="1" selected>Residen3d field</option>',
         '<option value="2" selected>R18.1 · Air Study 02</option><option value="1">R17 · Residen3d field</option>')
    edit('allowed.wake=[0,1];', 'allowed.wake=[0,1,2];')
    edit("key==='wake'||key==='bed'?1:", "key==='wake'?2:key==='bed'?1:")
    edit("'peak-graphics-17':'peak-lite-11'", "'peak-graphics-18':'peak-lite-11'")
    edit("const current=hasGPU?localStorage.getItem(key+'17')", """const latest=hasGPU?localStorage.getItem(key+'18'):null;
    const current=hasGPU?latest??localStorage.getItem(key+'17')""")
    edit('if(stored&&hasGPU&&current===null){', 'if(hasGPU&&latest===null&&stored?.wake===1)stored.wake=2;\n    if(stored&&hasGPU&&current===null){')
    edit("':wake:'+(s.wake??1)", "':wake:'+(s.wake??2)")
    edit('const wakeKeys=', """const wakeNames=['R16 ray march','R17 · Residen3d field','R18.1 · Air Study 02'];
const wakeKeys=""")
    edit("(quality.wake?' · Residen3d field':' · R16 ray march')", "' · '+wakeNames[quality.wake]")
    edit("wake:['R16 ray march','Residen3d field']", "wake:wakeNames")
    edit("a.settings.wake?'Residen3d field':'R16 ray march'", "wakeNames[a.settings.wake]")
    edit("plants?.wakeMode===1&&", "plants?.wakeMode>0&&")

    # Preserve the index of the paired test and its five-second approach.
    # The general sweep also includes the original ray march as a third level.
    edit('Dust · R16 vs Residen3d</option>', 'Dust · R17 vs R18.1</option>')
    edit('const valid=levels.filter(l=>', 'const valid=levels.filter(l=>(plan!==6||l.value>0)&&')
    edit("Both runs repeat the first five seconds of Six surfaces on tarmac after warm-up.",
         "Each run repeats the same five-second tarmac approach after warm-up.")
    edit("book={build:'R17',", "book={build:'R18.1',")
    edit('wakeMode 0 is the R16 ray march and 1 is the Residen3d field.',
         'wakeMode 0 = R16 ray march, 1 = R17 field, 2 = R18.1 Air Study 02.')
    edit("'Intervals measure", """'Dust CPU totals combine simulation, preparation and draw encoding per frame. Contact gathering and airflow are nested in simulation, summed over all ticks of the frame.',
    'wakeBytes counts upload bytes per frame. wakeDebris counts visible instances. wakeContacts, wakeDeposits and wakeMobile report active patches, releases and grams emitted on the last physics tick.',
    'Intervals measure""")

    # Both timing tools already consume wakeMetrics for logs and exports.
    # No fallback numbers for counters a renderer does not supply.
    edit("'wakeTiles','wakeArea','wakeBoundsPx'];", """'wakeTiles','wakeArea','wakeBoundsPx',
 'wakeBytes','wakeContacts','wakeDeposits','wakeMobile','wakeDebris','wakeGatherMs','wakeFlowMs'];""")
    edit("if(Number.isFinite(plants?.cpuLanes)){", """if(plants?.wakeMode===2&&Number.isFinite(plants.wakeBytes)){
    extra.push('Last frame · '+plants.wakeContacts+' patches · '+plants.wakeDeposits+' releases · '+fixed(plants.wakeMobile,2)+' g · '+plants.wakeDebris+' debris · '+fixed(plants.wakeBytes/1024,1)+' KiB uploaded')
   }
   if(Number.isFinite(a.gatherP95)&&Number.isFinite(a.flowP95)){
    extra.push('Dust CPU P95 · '+fixed(a.gatherP95,3)+' ms gathering · '+fixed(a.flowP95,3)+' ms airflow')
   }
   if(Number.isFinite(plants?.cpuLanes)){""")
    edit("cpu:pct(vals('cpu'),.95),submit:", """gatherP95:pct(asc(list.map(r=>r.wakeGatherMs).filter(Number.isFinite)),.95),
   flowP95:pct(asc(list.map(r=>r.wakeFlowMs).filter(Number.isFinite)),.95),
   cpu:pct(vals('cpu'),.95),submit:""")

    # Compute percentiles of per-frame sums, never sums of percentiles.
    # The inner timers provide attribution but must not inflate the total.
    edit("a.mark('tail');row.parts=a.parts;Object.assign(row,a.counts);", """a.mark('tail');row.parts=a.parts;Object.assign(row,a.counts);
  if(gpu)row.wakeCpuMs=(a.parts.dust??0)+(a.parts.wakePrep??0)+(a.parts.wakeEncode??0);""")
    edit("wake:summary(t.map(a=>a.wakeMs)),", "wake:summary(t.map(a=>a.wakeMs)),wakeCpu:stats('wakeCpuMs'),")
    edit("'gpu_wake_total_ms',...cpuKeys", "'gpu_wake_total_ms','cpu_wake_total_ms',...cpuKeys")
    edit("r.query,r.passCount,r.wakeMs,", "r.query,r.passCount,r.wakeMs,r.wakeCpuMs,")
    edit("gpu_wake_total_mean_per_frame_ms:r.wake.mean,", """cpu_wake_total_mean_per_frame_ms:r.wakeCpu.mean,cpu_wake_total_p95_ms:r.wakeCpu.p95,cpu_wake_total_max_ms:r.wakeCpu.max,
    gpu_wake_total_mean_per_frame_ms:r.wake.mean,""")
    edit("compareDust?['Dust mean','Dust P95']", "compareDust?['Dust CPU P95','Dust GPU mean','Dust GPU P95']")
    edit("compareDust?[fmt(v.wake.mean,3),", "compareDust?[fmt(v.wakeCpu.p95,3),fmt(v.wake.mean,3),")
    edit("if(gpu&&a.metrics.wakeMode.n){", """if(!gpu&&a.wakeCpu.n){
    const m=a.metrics;
    const lines=[['Dust CPU total',a.wakeCpu],['↳ Contact gathering',m.wakeGatherMs],['↳ Airflow',m.wakeFlowMs]];
    s+='<h3>Dust · '+wakeNames[a.settings.wake]+'</h3>'+
     table(['CPU · ms','Frames','Mean','Median','P95','Max'],lines.filter(([,v])=>v.n).map(([k,v])=>[k,v.n,fmt(v.mean,3),fmt(v.p50,3),fmt(v.p95,3),fmt(v.max,3)]))+
     '<p>Per frame, including all physics ticks. The total combines simulation, culling, upload and draw encoding. Inner timings are already included in simulation.</p>';
    const work=[['Upload · bytes','wakeBytes'],['Visible debris','wakeDebris'],['Active contact patches','wakeContacts'],['Mass releases','wakeDeposits'],['Emitted · g','wakeMobile',3]].filter(([,k])=>m[k].n);
    if(work.length)s+=table(['Workload','Mean','P95','Max'],work.map(([name,k,d=0])=>[name,fmt(m[k].mean,d||1),fmt(m[k].p95,d),fmt(m[k].max,d)]))+
     '<p>Uploads and debris are per frame. Patches, releases and mass are from the last physics tick.</p>'
   }
   if(gpu&&a.metrics.wakeMode.n){""")
    return s
