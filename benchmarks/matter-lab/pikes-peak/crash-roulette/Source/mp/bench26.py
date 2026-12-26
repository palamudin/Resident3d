"""Keep reference paths in one build and pair exact camera ticks."""
from pathlib import Path

def apply(s):
    def edit(x,y,n=1):
        nonlocal s
        assert s.count(x)==n,(x,s.count(x))
        s=s.replace(x,y)
    def pre(x,y): edit(x,y+x)
    edit("book={build:'R25'","book={build:'R26'")
    # Normal play uses the two single-pass changes. The explicit depth
    # snapshot is a separate diagnostic until its cost is known.
    edit("g.grass26===1","g.grass26!==0",2)
    edit("g.road26===1","g.road26!==0")
    pre("    if(!restore25)restore25=", """    Object.assign(cam.graphics,{road26:c.road26??0,grass26:c.grass26??0,guard26:c.guard26??0,soil25:c.soil25??1});
""")
    pre('   if(saved.grass25!=null)',"""   for(const k of ['road26','grass26','guard26','soil25'])if(saved[k]!=null)cam.graphics[k]=saved[k];
""")
    options=['Visibility · R25 vs R26','Grass · Ground cache only','Road · Vertex reuse only','Contact Bed · Depth rejection','Grass · Blade culling only','Visibility · Unsplit scene']
    x='<option>Grass + water · R24 vs R25</option>'
    edit(x,x+''.join('<option>'+label+'</option>' for label in options))
    pre(" if(params.get('test')==='field25')",""" const selected26=plans26.findIndex(a=>a[0]===params.get('test'));
 if(selected26>=0)$('rpPlan').selectedIndex=15+selected26;
""")
    pre(' let legs25=[],restore25=null;',Path(__file__).with_suffix('.js').read_text())
    edit("  if(plan===14){","""  if(plan>=15){
   const [id,label]=plans26[plan-15];
   if(hasGPU)for(const [leg,on] of [0,1,1,0].entries()){
    const toggles=config26(id,on);
    push(label,'field25',plan===15||plan===20?(on?'R26':'R25'):(on?'On':'Off'),
     {...c,shot:1,bed:plan===18?1:cam.graphics.bed,resident:1,path24:1,grass25:1,water25:1,
      ...toggles,variant26:id,timing:plan===20?1:0},30,'six');
    jobs.at(-1).repeat=leg<2?1:2
   }
  }else if(plan===14){""")
    edit("label('rpAbout',p===14?", "label('rpAbout',p>=15?plans26[p-15][2]:p===14?")
    edit("label('rpMethod',p===14?", """label('rpMethod',p>=15?(supports()?(p===20?'Standard timing. ':'Detailed timing. '):'CPU and pacing only. ')+'Four 30 s Director runs across six surfaces in A → B → B → A order. Same water and grass density throughout.':p===14?""")
    edit("!live&&idx('Plan')===13?'Standard':!live&&[7,8,9,10,11,12,14]", "!live&&[13,20].includes(idx('Plan'))?'Standard':!live&&[7,8,9,10,11,12,14,15,16,17,18,19]")
    edit("notes:['field25 compares", """notes:['For R26 variants see settings.variant26 and field25.matched. Reference is A, candidate B. GPU means use common timed views with identical geometry counts. bedMs includes the optional depth copy on ticks with a live bed. roadMs includes all road and copy passes. Work counts for grass are asynchronous samples. No missing times are replaced with zero.',
    'field25 compares""")
    edit("const gpuLabels={...probes24,", "const gpuLabels={...probes24,guard26:'Contact Bed depth copy',")
    edit("const residentCounters=['grass25'", """const residentCounters=['road26','grouped26','guard26','grass26','culledBlades26','sampleBlades26','grass25'""")
    # Count each telemetry sample once, including the no-soil control.
    pre("  a.soilSerial25=s.soilSerial25;","""  if(s.soilSerial25!=null&&s.soilSerial25!==a.soilSerial25&&!s.grassReused)row.sampleBlades26=s.blades;
  else row.culledBlades26=undefined;
""")
    edit("r.grassBlocks21,r.grassDraws,r.bedCapacity].join('|');","r.grassBlocks21,r.grassDraws,r.bedCapacity,r.roadDraws23,r.fullDetail23].join('|');")
    edit("leg.set(t,{key,draws:r.grassDraws,span:g?.span,", """leg.set(t,{key,draws:r.grassDraws,span:g?.span,bed:!!r.bedCapacity,guard:r.guard26,
    copy:r.guard26?g?.guard26:0,fine:g?.fine,columns:r.bedCapacity?g?.columns:0,terrain:g?.terrain,""")
    edit("return {rainSteps,rainMs:rainSteps?", """return {rainSteps,bladeSamples:rows.filter(r=>r.sampleBlades26!=null).length,drawn:count('sampleBlades26'),culled:count('culledBlades26'),
   grouped:count('grouped26'),tris:count('roadTris21'),guarded:count('guard26'),rainMs:rainSteps?""")
    edit('   if(set.every(b=>Number.isFinite(b.span)&&Number.isFinite(b.blades)&&Number.isFinite(b.meadow)))timed.push(t)',"""   if(set.every(b=>Number.isFinite(b.span)&&(!runs[0].split||
    [b.blades,b.meadow,b.fine,b.columns,b.terrain,b.copy].every(Number.isFinite))))timed.push(t)""")
    edit("""   const bladesMs=avg('blades'),meadowMs=avg('meadow');
   runs[i].field25.matched={ticks:ticks.length,gpuN:timed.length,draws:avg('draws',ticks),
    bladesMs,meadowMs,totalMs:timed.length?bladesMs+meadowMs:null,spanMs:avg('span')}""","""   const g=runs[i].split?timed:[],bed=g.filter(t=>leg.get(t).bed);
   const bladesMs=avg('blades',g),meadowMs=avg('meadow',g);
   const roadMs=g.length?avg('fine',g)+avg('columns',g)+avg('copy',g):null;
   runs[i].field25.matched={ticks:ticks.length,gpuN:timed.length,draws:avg('draws',ticks),
    bedN:bed.length,copyMs:avg('copy',bed),bedMs:bed.length?avg('columns',bed)+avg('copy',bed):null,
    roadMs,terrainMs:avg('terrain',g),fineMs:avg('fine',g),columnsMs:avg('columns',g),
    bladesMs,meadowMs,totalMs:g.length?bladesMs+meadowMs:null,spanMs:avg('span')}""")
    edit("if(a.field25)s=showField25(rows)+s;", "if(a.field25)s=(a.settings.variant26?show26(rows):showField25(rows))+s;")
    pre("   if(r.field25){","""   for(const k of ['variant26','soil25','guard26','grass26','road26'])o['setting_'+k]=r.settings[k];
""")
    return s
