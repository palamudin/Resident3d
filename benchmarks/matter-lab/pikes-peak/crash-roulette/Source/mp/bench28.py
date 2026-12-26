"""Self-contained paired wake replay, appended to existing rig tests."""
from pathlib import Path

def apply(s):
    def edit(x,y,n=1):
        nonlocal s
        assert s.count(x)==n,(x,s.count(x))
        s=s.replace(x,y)
    def pre(x,y): edit(x,y+x)
    edit('Director · R25 vs R27</option></select></label>', '''Director · R25 vs R27</option><option>Wake A/B · R27 vs Grouped</option></select></label>
     <div class="rpPair" id="rpWake28" hidden><label>Surface<select id="rpMedium28"><option>Gravel</option><option>Rain</option><option>Deep snow</option><option>Mud</option><option>Tarmac</option><option>All five</option></select></label>
      <label>Per run<select id="rpDuration28"><option>5 seconds</option><option>10 seconds</option></select></label></div>''')
    # Hydraulic pages advance in four staggered phases. The accumulator
    # outlives road clears, so align its phase once per new replay bank.
    edit('return {level,rest,sweep,clear,consume,land,','return {replay28(){clock=0},level,rest,sweep,clear,consume,land,')
    pre(' const plans26=[',Path(__file__).with_suffix('.js').read_text())
    edit(' const counters=[\'draws\'', " const counters=[...fields28,'tick28','pose28','draws'")
    edit('  if(plan>=15){', '''  if(plan===27)plan28(push,jobs,c);
  else if(plan>=15){''')
    pre("  back=from;$('rpConfig')", """  if(!hasGPU&&!params.has('test')&&idx('Plan')===27)$('rpPlan').selectedIndex=0;
""")
    pre("  $('rpAuto').hidden=!auto;", "  $('rpWake28').hidden=p!==27;\n")
    edit("label('rpAbout',p>=15?", "label('rpAbout',p===27?'Seven bots at full dust resolution. R27 → Grouped → Grouped → R27 per surface. Fixed chase, side and in-wake shots.':p>=15?")
    edit("label('rpMethod',p>=15?", "label('rpMethod',p===27?(supports()?'Standard timing. ':'CPU and pacing only. ')+'Each leg warms up for 4.5 s. Only one transport runs at a time. Scaling checks shared views and tyre input.':p>=15?")
    edit('book={build:\'R27\'', "book={build:'R28'")
    edit('!live&&[13,20,21,26].includes','!live&&[13,20,21,26,27].includes')
    edit("notes:['R27 group counts", """notes:['Wake A/B starts at tick 360. Per surface the first submission for each shared tick must match car poses, camera, air input hash, cumulative additions and total input within 1e-8 kg across four completed runs. Shot 0 chase, 1 side, 2 in wake. Wake time includes sun, field, particles and resolve. CPU times use whole runs.',
    'R27 group counts""")
    pre('   graphics(c,false);', '''   if(job.key==='wake28'){
    restore28??={mode:globalThis.wakeMode28};
    globalThis.wakeMode28=c.mode28??0;globalThis.wakeReset28?.()
   }
''')
    edit("  if(job.mode==='sweep'&&job.key!=='front'&&!job.preRoll)", """  if(job.key==='wake28'){
   roadWater.replay28();rr.switchTo(c.surface);
   a.stepShot=()=>{rr.sectors.show(rr.time);a.mark('camera')}
  }
  if(job.mode==='sweep'&&job.key!=='front'&&!job.preRoll)""")
    pre('  const tick=r.tick-180;', "  if(a.job.key==='wake28')return;\n")
    pre('  const camID=active.job.settings.shot;', "  if(active.job.key==='wake28')return lens28(active);\n")
    edit("  row.air=air;row.draws=s.calls;", """  row.air=air;row.draws=s.calls;
  const m28=globalThis.wakeStats28;
  if(m28)for(const k of fields28)if(m28[k]!=null)row[k]=+m28[k];
  if(a.job.key==='wake28'){
   row.camera=names28[a.view28];row.tick28=rr.tick;
   let h=218;
   const add=x=>h=Math.imul(h^Math.round(x*10000),16777619);
   for(const {c} of rr.drivers){add(c.s);add(c.x);add(c.yaw);add(c.speed)}
   for(const x of a.eye28)add(x);
   row.pose28=h>>>0
  }""")
    edit("a.job.preRoll&&rr.time>=1.5?'Tarmac approach'", "a.job.preRoll&&rr.time>=1.5?(a.job.key==='wake28'?'Building wake':'Tarmac approach')")
    pre('    book.runs.push(rec);', "    if(a.job.key==='wake28')pair28(a,rec);\n")
    pre('  if(legs25.length){', '''  maps28=[];
  if(restore28){
   globalThis.wakeMode28=restore28.mode;restore28=null;globalThis.wakeReset28?.()
  }
''')
    pre('   if(a.field25)s=', "   if(a.wake28)s=report28(rows)+s;\n")
    edit("'Camera and surface stay fixed within a graphics feature. AI changes can alter the racing line.'","a.wake28?'Shot changes follow simulation ticks.':'Camera and surface stay fixed within a graphics feature. AI changes can alter the racing line.'")
    edit("wakeNames[a.settings.wake]","(a.wake28?a.value:wakeNames[a.settings.wake])",2)
    pre('   for(const k of wakeMetrics){o[k', """   o.setting_mode28=r.settings.mode28;
   for(const k of fields28)if(k!=='wakeInputHash28')o[k+'_mean']=r.metrics[k].mean;
   if(r.wake28)for(const [k,v] of Object.entries(r.wake28))o['wake28_'+k]=v;
""")
    # Ensure consistent export columns if a later run is stopped.
    edit("  const keys=Object.keys(rows[0]);", "  const keys=Array.from(new Set(rows.flatMap(Object.keys)));")
    pre(" if(params.get('test')==='dust')", """ if(params.get('test')==='wake28'||!params.has('test'))$('rpPlan').selectedIndex=27;
""")
    edit("['Plan','Group','Feature','Steps','Time','Repeat','Detail','Preset','Scale','Target']","['Plan','Group','Feature','Steps','Time','Repeat','Detail','Preset','Scale','Target','Medium28','Duration28']")
    return s
