"""Negotiate authoritative Roulette fronts without altering the free-drive protocol."""

def apply(s):
    start=s.index("function rrLink(r,room,watch,tiles){")
    end=s.index("const rrStandard=race;",start)
    w=s[start:end]
    def edit(a,b):
        nonlocal w
        assert w.count(a)==1,(a,w.count(a))
        w=w.replace(a,b)
    edit("['rr',born,!!watch,Number(!!r.sectors)]","['rr',born,!!watch,Number(!!r.sectors),22]")
    edit("p.timed=m[3]===1&&!!r.sectors;elect()","p.timed=m[3]===1&&!!r.sectors;p.fronts22=m[4]===22;elect()")
    edit("   sample=null;shift=0;","   sample=null;shift=0;age=0;")
    edit("   if(!host()){tiles.reset();r.local=null;return}", """   if(!host()){
    // Solver contacts belong to the previous authority. The display
    // extrapolator has pose data, but no new patch coordinates.
    for(const {c} of grid)for(const w of c.wheels)
     w.contact=w.patchLocal=w.patchNormal=w.airAlong=null;
    tiles.reset();r.local=null;return
   }
   // Spring seat smoothing decays inside the authority's solver only.
   // Do not reapply a dormant offset (up to 15 cm in deep snow) to the
   // transmitted strut pose when a display client takes over simulation.
   for(const {c} of grid)for(const w of c.wheels)w.shiftH=0;""")
    edit("   for(const p of peers.values()){p.known.clear();p.cages=[];p.input=null;", "   for(const p of peers.values()){p.known.clear();p.mark22=null;p.cages=[];p.input=null;")
    edit(" function frame(timed=false){", """ // Hello slot four advertises an optional 13-float extension. Use the
 // original settled snapshot for a reset, including a new heat. Old clients
 // always get their original packet size and a single pressure bank.
 const keys22=[0,1,2,9,10,12],extra22=13;
 function putFront22(a,i,w){
  a[i]=w.key;a[i+1]=w.old;a[i+2]=Math.round(w.start*120);
  for(let j=0;j<3;j++)a[i+j+3]=w.p[j]
 }
 function getFront22(a,i,until){
  const key=a[i],old=a[i+1],start=a[i+2],p=[a[i+3],a[i+4],a[i+5]];
  if(!keys22.includes(key)||!keys22.includes(old)||!valid(start,0,until)||p.some(x=>Math.abs(x)>50000))return null;
  return {key,old,start:start/120,p}
 }
 function frame(timed=false,wave=null){""")
    edit("a=new Float32Array(timed?extended:size)", "a=new Float32Array((timed?extended:size)+(wave?extra22:0))")
    edit("  if(timed)r.sectors.write(a,i);", """  if(timed)r.sectors.write(a,i);
  if(wave){
   const o=timed?extended:size;
   a[o]=wave.prev?2:1;
   putFront22(a,o+1,wave);
   if(wave.prev)putFront22(a,o+7,wave.prev)
  }""")
    edit("""  const timed=bytes.length===extended*4;
  if(!timed&&bytes.length!==size*4)return;
  const a=new Float32Array(bytes.byteOffset%4?bytes.slice().buffer:bytes.buffer,bytes.byteOffset%4?0:bytes.byteOffset,timed?extended:size);""","""  const words=bytes.length/4;
  const timed=words===extended||words===extended+extra22;
  const o=timed?extended:size,hasWave=words===o+extra22;
  if(words!==o&&!(hasWave&&owner.fronts22))return;
  const a=bytes.byteOffset%4?new Float32Array(new Uint8Array(bytes).buffer):
    new Float32Array(bytes.buffer,bytes.byteOffset,words);""")
    edit("  const next=[];peakWire.read", """  // Validate all metadata before changing the tick, seat, surface or tiles.
  let wave=null;
  if(hasWave){
   if(!valid(a[o],1,2))return;
   wave=getFront22(a,o+1,tick);
   if(!wave||wave.key!==keys22[surface])return;
   wave.prev=null;
   if(a[o]===2){
    wave.prev=getFront22(a,o+7,a[o+3]);
    if(!wave.prev||wave.prev.key!==wave.old)return
   }else for(let j=o+7;j<words;j++)if(a[j]!==0)return
  }
  const next=[];peakWire.read""")
    edit("  if(surface!==r.surface)r.switchTo(surface);", """  if(surface!==r.surface)r.switchTo(surface,true);
  // A later snapshot can describe an entirely new front with the same
  // destination. Never derive a remote origin from an interpolated car.
  r.wave22=wave;""")
    # All seven poses must be in their authoritative positions before resolving
    # the shared front. A remote wheel's pressure and spin then win over local
    # defaults. Extrapolation updates contacts without replaying the solver.
    edit("""  c.sampleRoad(gravel);
  for(let i=0;i<4;i++)Object.assign(c.wheels[i],b.wheels[i])
""","")
    # Even a display-only separation of two cars can move a tyre across
    # the crest. Resolve contact against the final displayed coordinates.
    pair="  if(age)Car.pair(grid.map(d=>d.c),r.tick,undefined,road,true);"
    edit(pair, pair+"""
  r.sync22(!advance);
  if(!advance)for(const b of sample){
   const c=grid[b.id-1].c;
   for(let i=0;i<4;i++)Object.assign(c.wheels[i],b.wheels[i])
  }""")
    edit("round=r.round;for(const p of peers.values()){p.known.clear();p.cages=[]}", "round=r.round;for(const p of peers.values()){p.known.clear();p.mark22=null;p.cages=[]}")
    edit("  let shortFrame,timedFrame,cache;", """  let frames22,cache;
  const front=r.wave22,mark=front?.start??-1;""")
    edit("""   if(clock%4&&!bang)continue;
   let bytes=p.timed?(timedFrame??=frame(true)):shortFrame;
   bytes??=frame();if(!link.send(p.id,bytes))continue;""","""   // Publish on join, change, contact and the usual 30 Hz cadence.
   // Cache at most one packet per negotiated combination for this tick.
   const changed=p.fronts22&&(p.mark22!==mark||p.base22!==r.surface||p.prior22!==front?.prev?.start);
   if(clock%4&&!bang&&!changed)continue;
   const wave=p.fronts22?front:null,variant=(wave?2:0)+(p.timed?1:0);
   const bytes=(frames22??=[])[variant]??=frame(p.timed,wave);
   if(!link.send(p.id,bytes))continue;
   p.mark22=mark;p.base22=r.surface;p.prior22=front?.prev?.start;""")
    edit("   if(!p.timed)shortFrame=bytes;\n","")
    edit("""    for(const row of tiles.collect(d.c.s,coating.mode,gravel,p.known,16384,true))
     if(!link.send(p.id,row))p.known.clear()""", """    // A driver's tyres and the authority's tyres can occupy different
    // banks during a sweep. Give each distinct bank its own fair queue.
    const keys=[keys22[r.surface]];
    if(wave){
     for(const k of [wave.old,wave.prev?.key,wave.prev?.old])
      if(k!=null&&!keys.includes(k))keys.push(k)
    }
    const cap=Math.max(4112,Math.floor(16384/keys.length));
    for(const key of keys){
     let known=p.known.get(key);
     if(!known)p.known.set(key,known=new Map());
     for(const row of tiles.collect(d.c.s,key>>1,!!(key&1),known,cap,true))
      if(!link.send(p.id,row))known.clear()
    }""")
    return s[:start]+w+s[end:]
