"""Authoritative weather fronts. Per-patch bank selection without mutating the destination."""
def apply(s):
    def edit(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(a,s.count(a))
        s=s.replace(a,b)
    # A surface is (cover << 1) | base. The position is the road datum,
    # independent of suspension travel, airborne motion and camera interpolation.
    edit(' function sample(s,x,g,film=false){', ''' const destination22=g=>mode*2+Number(g);
 function sample(s,x,g,film=false,key=destination22(g)){
  const mode=key>>1;''')
    edit('b=Math.floor(j),cols=current(g);','b=Math.floor(j),cols=banks[key];')
    edit(' function contact(p,s,x,g,v){',''' function contact(p,s,x,g,v,key=destination22(g)){
  const mode=key>>1;''')
    edit('pressure=sample(s,x,g),clear=', 'pressure=sample(s,x,g,false,key),clear=')
    edit('function feel(p,w,g){\nconst b=bank(g);','''function feel(p,w,g,key){
const b=key==null?bank(g):key<4?key&1:key;''')
    edit(' return {conditions,\n  swap(snapshot){',''' // The most recent front wins only inside its radius. Outside both
 // fronts retain the bed from before the older pickup.
 let wave22=null;
 const radius22=t=>Math.fround(1.1+54*t+19*t*t+69*Math.max(0,t-1.4)**4);
 function advance22(w,t){
  if(!w)return null;
  w.radius=radius22(Math.max(0,t-w.start));
  return w.radius>26000?null:w
 }
 function setWave22(w,t){
  wave22=advance22(w,t);
  if(wave22)wave22.prev=advance22(wave22.prev,t);
  return wave22
 }
 function delta22(p,w){
  const x=p[0]-w.p[0],y=.8*(p[1]-w.p[1]),z=p[2]-w.p[2];
  return w.radius-Math.sqrt(x*x+y*y+z*z)
 }
 function waveKey22(s,x,k,c){
  const a=wave22;if(!a)return k;
  const p=at(road(s),x),u=delta22(p,a),b=a.prev;
  const v=b?delta22(p,b):Infinity;
  // Only cars close to a boundary need full world-space tyre tests.
  if(c)c.cross22=Math.abs(u)<8||Math.abs(v)<8;
  return u>=0?a.key:v>=0?a.old:b.old
 }
 return {conditions,radius22,waveKey22,setWave22,get wave22(){return wave22},
  sample22:(s,x,k,film=false)=>sample(s,x,!!(k&1),film,k),
  swap(snapshot){''')
    edit('      const old=this.kit,kit=this.kit=fitment(gravel,coating.mode,this);','''      const here22=this.localKey22;
      if(here22!=null)gravel=!!(here22&1);
      const prevKit22=this.kit,main22=this.kit=fitment(gravel,here22==null?coating.mode:here22>>1,this);''')
    edit('      if(!this.rigid)this.ride=kit.lift;', '      if(!this.rigid)this.ride=main22.lift;')
    edit('''        const p=roadSurface(station,x,gravel);
        coating.contact(p,station,x,gravel,this.speed);bedMemory.feel(p,w,gravel);''','''        const key22=this.cross22?coating.waveKey22(station,x,here22):here22;
        const g22=key22==null?gravel:!!(key22&1);
        const old=w.waveTyre22||prevKit22,kit=key22===here22?main22:fitment(g22,key22>>1,this);
        if(here22!=null){w.waveKey22=key22;w.waveTyre22=kit}
        const p=roadSurface(station,x,g22);
        coating.contact(p,station,x,g22,this.speed,key22);bedMemory.feel(p,w,g22,key22);''')
    edit('''    const p=roadSurface(s,x,g);
    coating.contact(p,s,x,g,c.speed);''','''    const key=c.cross22?coating.waveKey22(s,x,c.localKey22):c.localKey22;
    if(key!=null)g=!!(key&1);
    const p=roadSurface(s,x,g);
    coating.contact(p,s,x,g,c.speed,key);''')
    # Suspension dimensions are properties of the installed kit. Lateral,
    # longitudinal and rolling coefficients belong to the contact itself.
    a=s.index('        const peak=lookup(tires.peak,')
    b=s.index('        let fs=sign(alpha)*response*available;',a)
    edit(s[a:b],'''        const rubber22=w.waveTyre22||tires;
'''+s[a:b].replace('tires.','rubber22.').replace('(rolling+(w.extraDrag','(rolling+9.81*(rubber22.rr-tires.rr)+(w.extraDrag'))
    edit(' r.sectors=rrSectors(r);',''' r.sectors=rrSectors(r);
 const keys22=roadSet.map(([m,g])=>2*m+Number(g));
 r.waveSync22=true;r.sync22=sync22;
 // Renderer A/B jobs compare recorded R19–21 shot windows. Keep their
 // original driving conditions so the baseline and candidate see the
 // same pileup. Never install this clock in a room or a playable heat.
 r.lockReplay22=()=>{if(!net&&watch&&r.time<0){clear22();r.waveSync22=false}};
 function clear22(){
  r.wave22=coating.setWave22(null,0);
  for(const d of r.drivers){
   const c=d.c;d.surface22=c.localKey22=undefined;c.cross22=false;
   for(const w of c.wheels)w.waveTyre22=w.waveKey22=undefined
  }
 }
 function driver22(d,force){
  const c=d.c,was=c.cross22;
  c.cross22=false;
  const k=coating.waveKey22(c.s,c.x,keys22[r.surface],c),changed=k!==c.localKey22;
  c.localKey22=k;d.surface22=keys22.indexOf(k);
  if(force||changed||was||c.cross22)c.sampleRoad(!!(k&1))
 }
 function sync22(force=false){
  if(!r.waveSync22)return;
  r.wave22=coating.setWave22(r.wave22,r.time);
  for(const d of r.drivers)driver22(d,force)
 }''')
    edit(' function switchTo(n){',' function switchTo(n,remote22=false){')
    edit('coating.pulse=r.time>=0&&driver?', 'coating.pulse=remote22&&r.time>=0?null:r.time>=0&&driver?')
    edit('''  r.surface=n;r.base=b;r.cover=m;
  if(renderer.dust.mode!==2||coating.pulse?.reset)renderer.dust.clear();coating.set(m);applyRoad(b,true);
  for(const d of r.drivers)if(d.c!==car)d.c.settle(b)''','''  const hold=r.waveSync22&&r.time>=0;
  if(hold&&!remote22){
   if(!driver||r.frontFX===false)r.wave22=null;
   else if(n!==r.surface){
    const prev=r.wave22;if(prev)prev.prev=null;
    const p=at(road(driver.s),driver.x).map(Math.fround);
    r.wave22={key:keys22[n],old:keys22[r.surface],p,start:r.time,prev}
   }
  }
  r.surface=n;r.base=b;r.cover=m;
  if(renderer.dust.mode!==2||coating.pulse?.reset)renderer.dust.clear();coating.set(m);applyRoad(b,true,hold);
  if(hold){if(!remote22)sync22()}
  else for(const d of r.drivers)if(d.c!==car)d.c.settle(b)''')
    edit(' function applyRoad(flag,silent){',' function applyRoad(flag,silent,hold22=false){')
    edit('   gravel=flag;settleRoad();','   gravel=flag;if(hold22){lastMeter=-1;redraw=true}else settleRoad();')
    edit('  road.resetObstacles?.();tiles.reset();switchTo(0);','  clear22();r.waveSync22=true;road.resetObstacles?.();tiles.reset();switchTo(0);')
    edit('  r.sectors.reset();director??=', '  r.sectors.reset();sync22();director??=')
    edit('  motor.gridMix(null,0);net?.close();net=null;', '  clear22();motor.gridMix(null,0);net?.close();net=null;')
    edit('  for(const [j,o] of items.entries()){','  sync22();\n  for(const [j,o] of items.entries()){')
    edit('},listen,r.base);','},listen,c.localKey22==null?r.base:!!(c.localKey22&1));')
    edit('c.step(h,input,listen,r.base);','c.step(h,input,listen,c.localKey22==null?r.base:!!(c.localKey22&1));')
    edit('if(d.recover){d.recover=false;rescue(d)}','if(d.recover){d.recover=false;rescue(d);if(r.waveSync22)driver22(d,true)}')
    # Render both frozen origins directly from physics, including the first
    # frame after a cut, pause, delayed render or mid-race room join.
    a=s.index('  const source=e!==event?e:null;event=e;')
    b=s.index('  if(!front&&!flush)return null;',a)
    edit(s[a:b],'''  if(cam.roulette?.waveSync22){
   const r=cam.roulette;time=r.time;event=e;last=null;clock=time;
   front=r.wave22;older=front?.prev
  }else{
'''+s[a:b]+'''  }
''')
    edit('  const r=radius(Math.max(0,time-a.start));','  const r=a.radius??radius(Math.max(0,time-a.start));')
    edit('slot.set(a.old,i+8);slot[16+i/4]=a.g;', '''if(a.radius!=null){slot.set(coating.conditions[a.old],i+8);slot[16+i/4]=a.old&1}
  else{slot.set(a.old,i+8);slot[16+i/4]=a.g}''')
    # Preserve the noisy luminous crest, but classify the road against
    # the same unperturbed distance as the suspension and the vertex stage.
    edit(' if(detail&&min(abs(a),abs(b))<5.){',' let innerA22=a>=0.;let innerB22=b>=0.;\\n if(detail&&min(abs(a),abs(b))<5.){')
    edit(' if(a>=0.){return Climate(', ' if(innerA22){return Climate(')
    edit(' if(b>=0.){return Climate(', ' if(innerB22){return Climate(')
    edit('   a.stepShot=()=>{','   rr.lockReplay22();\n   a.stepShot=()=>{')
    edit('Three Director runs on six surfaces.', 'Three Director runs on six surfaces with R21 driving conditions for repeatable camera cuts.')
    edit("notes:['Road test isolate22", "notes:['Road cache, Residen3d and Road A/B jobs use legacy pickup timing for matched shots. Play, Watch and Six surfaces use the travelling front.', 'Road test isolate22")
    # Keep the light animation centred on the road membership crossing.
    edit('  a+=f;b+=f;', '  let scatter22=select(1.,.11,C.grid.x>=16.);a+=f*scatter22;b+=f*scatter22;')
    # Refill only the road on which it is actually raining. Check the
    # 2.67 m x 12.8 m page first, then only the wet pixels at the boundary.
    edit('''  if(mode!==1||!wetPages.size)return;
  for(const p of wetPages){''','''  if(!wetPages.size)return;
  const wave=wave22;
  if(mode!==1&&(!wave||(wave.old>>1)!==1&&((wave.prev?.old??0)>>1)!==1))return;
  for(const p of wetPages){''')
    edit('''   let live=false;
   for(let k=0;k<p.bytes.length;k++){
    let v=p.bytes[k]-128;if(v<=0)continue;''','''   let live=false,split=false,bank=0,edited=false;
   if(wave){
    bank=p.bank===banks[2]?2:3;
    const mid=(32*p.key+16)/12;
    const region=waveKey22(mid,0,bank,p);
    split=p.cross22;
    if(!split&&bank!==region)continue
   }
   for(let k=0;k<p.bytes.length;k++){
    let v=p.bytes[k]-128;if(v<=0)continue;
    if(split&&waveKey22((p.key*32+(k>>8))/12,((k&255)-128)*.05,bank)!==bank){live=true;continue}
    edited=true;''')
    edit('   p.rev=p.bank.changed=++revision;\n   if(!live)', '   if(edited||!live)p.rev=p.bank.changed=++revision;\n   if(!live)')
    return s
