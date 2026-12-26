"""Replay an identical six-surface race in both directions of the comparison."""
from pathlib import Path

def apply(s):
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a))
        s=s.replace(a,b)
    def before(a,b): edit(a,b+a)
    edit("book={build:'R24'", "book={build:'R25'")
    x='<option>Shading · Unsplit scene</option>'
    edit(x,x+'<option>Grass + water · R24 vs R25</option>')
    before(" if(params.get('test')==='shade24')"," if(params.get('test')==='field25')$('rpPlan').selectedIndex=14;\n")
    edit('  if(plan===11||plan===13){',"""  if(plan===14){
   if(hasGPU)for(const [leg,on] of [0,1,1,0].entries()){
    push('Grass + water','field25',on?'R25':'R24',
     {...c,shot:1,bed:cam.graphics.bed,resident:1,path24:1,grass25:on,water25:on,timing:0},30,'six');
    jobs.at(-1).repeat=leg<2?1:2
   }
  }else if(plan===11||plan===13){""")
    edit("label('rpAbout',p===12?", "label('rpAbout',p===14?'R24 → R25 → R25 → R24. Four 30 s Director replays with six surfaces. Same grass density, road, water grid and Contact Bed preference.':p===12?")
    edit("label('rpMethod',p===12?", "label('rpMethod',p===14?(supports()?'GPU timings use matched views. ':'No GPU timestamps. ')+'Rain CPU time is per physics tick. The grass cache stays enabled for both versions. Use the same window size throughout.':p===12?")
    edit('!live&&[7,8,9,10,11,12].includes', '!live&&[7,8,9,10,11,12,14].includes')
    before("   notes:['R24 paths hold", "   /* Timings for each path are in each run, even without timestamps. */\n")
    edit("notes:['R24 paths hold","notes:['field25 compares R24 and R25 with the same Director and resident roots. Matched means use the first submission per shared 120 Hz tick with equal camera, focus, FOV, surface, road, terrain and meadow workload. Rain is CPU ms per physics step with rain selected. Flow is span cells before front clipping. Soil hits and fills are sparse asynchronous samples counted once.',\n    'R24 paths hold")
    before(' const probes24=',Path(__file__).with_suffix('.js').read_text())
    before("   if(job.key==='roadCache')cam.graphics.roadCache", """   // Retain the original grass and water in existing comparison plans.
   if(['field25','roadCache','resident21','isolate22','ownership23'].includes(job.key)){
    if(!restore25)restore25={water:globalThis.residentWater25};
    cam.graphics.grass25=c.grass25??0;
    globalThis.residentWater25=!!c.water25;
    if(job.key==='field25')cam.graphics.path24=1
   }
""")
    edit("if(job.key==='roadCache'||job.key==='resident21'||job.key==='isolate22'||job.key==='ownership23'){",
         "if(job.key==='field25'||job.key==='roadCache'||job.key==='resident21'||job.key==='isolate22'||job.key==='ownership23'){")
    before('  if(legs23.length){matchRoad23();legs23=[]}',"""  if(legs25.length){matchField25();legs25=[]}
  if(restore25){
   if(restore25.water===undefined)delete globalThis.residentWater25;
   else globalThis.residentWater25=restore25.water;
   restore25=null
  }
""")
    before("   if(saved.path24!=null)", "   if(saved.grass25!=null)cam.graphics.grass25=saved.grass25;\n")
    edit("road.stepObstacles(h);coating.tick(h);meter?.mark('rules');", """road.stepObstacles(h);meter?.mark('rules');
  coating.tick(h);
  if(meter){
   const ms=meter.mark('water25');
   if(r.surface===2){meter.count('rainSteps25');meter.count('rainMs25',ms)}
  }""")
    edit("a.parts[key]=(a.parts[key]||0)+t-a.clock;a.clock=t", "const elapsed=t-a.clock;a.parts[key]=(a.parts[key]||0)+elapsed;a.clock=t;return elapsed")
    before("rules:'Race rules and road objects'", "water25:'Surface water update',")
    edit("const residentCounters=['path24'", """const residentCounters=['grass25','soil25','waterPath25','soilHits25','soilFills25','soilSample25',
  'flowCells25','flowPages25','fusedCells25','rainSteps25','rainMs25','path24'""")
    edit("  a.warm=[];", "  a.warm=[];a.lastWater25={...roadWater.stats25};")
    before("  const b=bedMemory.stats;", """  const w25=roadWater.stats25,prev25=a.lastWater25;
  row.waterPath25=+(globalThis.residentWater25!==false);
  row.flowCells25=w25.cells-prev25.cells;row.flowPages25=w25.pages-prev25.pages;
  row.fusedCells25=w25.fused-prev25.fused;
  prev25.cells=w25.cells;prev25.pages=w25.pages;prev25.fused=w25.fused;
  row.soilSample25=+(!!s.soil25&&s.soilSerial25!=null&&s.soilSerial25!==a.soilSerial25&&!s.grassReused);
  if(!row.soilSample25)row.soilHits25=row.soilFills25=undefined;
  a.soilSerial25=s.soilSerial25;
""")
    before("    if(a.job.settings.lab24)data.pixels24=", "    if(a.job.key==='field25')data.field25=fieldStats25(a.rows);\n")
    before("   if(a.pixels24)s=showLab24(a)+s;", "   if(a.field25)s=showField25(rows)+s;\n")
    edit("a.road22?'All runs use the same Director script.'", "a.road22||a.field25?'All runs use the same Director script.'")
    before("   o.setting_path24=", """   if(r.field25){
    const {matched,...counts}=r.field25;
    for(const [k,v] of Object.entries({...counts,...matched}))o['field25_'+k]=v
   }
""")
    return s
