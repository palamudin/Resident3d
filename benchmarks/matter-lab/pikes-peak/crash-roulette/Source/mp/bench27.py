"""R27 per-view workload telemetry and matched replays."""
from pathlib import Path

def apply(s):
    def edit(x,y,n=1):
        nonlocal s
        assert s.count(x)==n,(x,s.count(x))
        s=s.replace(x,y)
    def pre(x,y): edit(x,y+x)
    pre('const wakeMetrics=',Path(__file__).with_suffix('.js').read_text())
    for k in ['space27','grass27','shade27']:
        edit('g.'+k+'===1','(g.'+k+'??default27.'+k+')===1')
    edit('g.grass26!==0','(g.grass26??default27.grass26)!==0',2)
    edit('g.road26!==0','(g.road26??default27.road26)===1')
    # Separate the regular 20-second test from race timing. Sparse GPU
    # telemetry can arrive several frames late and must never be multiplied.
    edit('function drivePacing(){','function drivePacing(){\n let serial27;')
    pre('   scenario=backend+', '   serial27=stats.soilSerial25;\n')
    edit("   settings={backend,surface,w,h,preset,", """   if(gpu)scenario+=' · '+default27.label;
   settings={renderer27:gpu?default27.label:'Lite',backend,surface,w,h,preset,""")
    edit("let key='peak-ab-RaceDay03'", "let key='peak-ab-R27-'+s.renderer27")
    pre('  row.grassDraws=stats.grassDraws;',"""  for(const k of counters27)row[k]=stats[k];
  countGrass27(row,stats,stats.soilSerial25!=null&&serial27!==stats.soilSerial25&&!stats.grassReused);
  serial27=stats.soilSerial25;
""")
    edit("gpu_wake_total_ms,'+wakeMetrics.join(',');","gpu_wake_total_ms,'+wakeMetrics.join(',')+',renderer27,'+counters27.join(',');")
    edit('r.wakeMs,...wakeMetrics.map(k=>r[k])\n','r.wakeMs,...wakeMetrics.map(k=>r[k]),settings.renderer27,...counters27.map(k=>r[k])\n')
    pre('   if(Number.isFinite(plants?.blades)&&Number.isFinite(plants.shrubs)){',"""   if(Number.isFinite(plants?.space27)){
    const sum=k=>a.list.reduce((u,r)=>u+(r[k]||0),0),per=k=>fixed(sum(k)/a.list.length,1);
    extra.push('View groups per frame · '+per('spaceExact27')+' checked of '+per('spaceGroups27')+' · '+per('spaceInside27')+' accepted directly');
    extra.push('Index work per frame · '+per('spaceNodes27')+' nodes · '+per('spaceLeaves27')+' leaf checks · '+sum('spaceFront27')+' immediate page builds in this run');
    const n=a.list.reduce((u,r)=>u+(r.grassGroups27!=null),0);
    if(n)extra.push('Grass groups per sample · '+fixed(sum('grassGroups27')/n,0)+' sow + '+fixed(sum('grassShortlist27')/n,0)+' shortlist · '+fixed(sum('grassCandidates27')/n,0)+' available · '+n+' samples')
   }
""")
    edit("book={build:'R26'","book={build:'R27'")
    plans=[
      ('play27','Chase · R25 vs R27','Standard timing. Follow the same car through six surfaces with the normal scene pass.'),
      ('detail27','Chase · GPU breakdown','Split timing for the same chase replay. Inspect selection, grass, road and terrain costs.'),
      ('space27','Chase · Spatial index','R25 with spatial pages off and on. Check visibility work, CPU and worker time.'),
      ('patch27','Chase · Grass dispatch','Fixed blade culling. Compact visible patches before growing blades and flowers.'),
      ('shade27','Chase · Shader reads','R25 with conditional material and shadow reads and shared post samples off and on.'),
      ('director27','Director · R25 vs R27','Standard timing with Director camera cuts. Compare to the chase replay.')]
    a='<option>Visibility · Unsplit scene</option>'
    edit(a,a+''.join('<option>'+label+'</option>' for _,label,_ in plans))
    pre('\n ];\n function config26(id,on){',',\n'+',\n'.join('  '+repr(list(item)) for item in plans))
    pre("  const combined=id==='visibility26'", """  if(id.endsWith('27')){
   const all=['play27','detail27','director27'].includes(id);
   return {road26:0,grass26:all?on:+(id==='patch27'),guard26:0,soil25:1,
    space27:all||id==='space27'?on:0,grass27:all||id==='patch27'?on:0,shade27:all||id==='shade27'?on:0}
  }
""")
    edit("plan===15||plan===20?(on?'R26':'R25')", "[21,22,26].includes(plan)?(on?'R27':'R25'):plan===15||plan===20?(on?'R26':'R25')")
    edit('shot:1,bed:plan===18?', 'shot:plan>=21&&plan<=25?0:1,bed:plan===18?')
    edit('timing:plan===20?1:0','timing:[20,21,26].includes(plan)?1:0')
    edit("p===20?'Standard timing.", "[20,21,26].includes(p)?'Standard timing.")
    edit("'Four 30 s Director runs across six", "'Four 30 s '+(p>=21&&p<=25?'chase':'Director')+' runs across six")
    edit('[13,20].includes','[13,20,21,26].includes')
    edit('[7,8,9,10,11,12,14,15,16,17,18,19].includes','[7,8,9,10,11,12,14,15,16,17,18,19,22,23,24,25].includes')
    edit("Object.assign(cam.graphics,{road26:c.road26", "Object.assign(cam.graphics,{space27:c.space27??0,grass27:c.grass27??0,shade27:c.shade27??0,road26:c.road26")
    edit("['road26','grass26','guard26','soil25']", "['space27','grass27','shade27','road26','grass26','guard26','soil25']")
    edit("['variant26','soil25','guard26','grass26','road26']", "['variant26','soil25','guard26','grass26','road26','space27','grass27','shade27']")
    edit("const residentCounters=['road26'", "const residentCounters=[...counters27,'road26'")
    pre('  a.soilSerial25=s.soilSerial25;',"""  countGrass27(row,s,row.sampleBlades26!=null);
""")
    edit("return {rainSteps,bladeSamples:", """return {rainSteps,checked:count('spaceExact27'),available:count('spaceGroups27'),immediate:count('spaceFront27'),
   nodes:count('spaceNodes27'),leaves:count('spaceLeaves27'),queries:count('spaceRefresh27'),
   patches:count('grassCandidates27'),sow:count('grassGroups27'),shortlist:count('grassShortlist27'),bladeSamples:""")
    edit("rows[0].name+' · R26</h3>'", "rows[0].name+(id.endsWith('27')?' · R27':' · R26')+'</h3>'")
    pre("  return s+table(['Run','FPS','CPU P95','GPU P95','Skipped','Grouped tris'", """  if(id.endsWith('27')){
   s+=table(['Run','Checks / frame','Available','Nodes / frame','Leaves / frame','Immediate builds','Sampled groups','Sow','Shortlist'],
    rows.map((r,i)=>{
     const f=v[i],per=n=>fmt(n/r.frames,1),sample=n=>f.bladeSamples?fmt(n/f.bladeSamples,1):'—';
     return [r.id+' · '+r.value,per(f.checked),per(f.available),per(f.nodes),per(f.leaves),f.immediate,sample(f.patches),sample(f.sow),sample(f.shortlist)]
    }))+'<p>Checks count view groups needing exact tests. Nodes and leaves include all page queries, including work returned by workers. Compare sow plus shortlist with available grass groups per sample.</p>'
  }
""")
    edit("notes:['For R26 variants", """notes:['R27 group counts separate foreground tests and page builds. Worker work is charged on receipt, including discarded pages. spaceSelectMs27 times list selection only. Legacy exact tests run outside selection. Compare total CPU. Sparse grass samples count the shortlist separately.',
    'For R26 variants""")
    return s
