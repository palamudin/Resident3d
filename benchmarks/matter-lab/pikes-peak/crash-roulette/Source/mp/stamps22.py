"""Use solved Roulette contacts for pressure, displaced solids and wake intake."""

def apply(s):
    def edit(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    # The local key is meaningful only for the lifetime of a Roulette car.
    # A new/reset wheel may not have its first suspension result yet. Use
    # the same spatial lookup for that case, never another car's front.
    edit('const coating=(()=>{', '''function wheelKey22(c,w,s,x,fallback){
 const k=w.waveKey22;
 if(k!=null&&k>=0)return k;
 return coating.waveKey22(s,x,c.localKey22!=null&&c.localKey22>=0?c.localKey22:fallback)
}
const coating=(()=>{''')
    edit(' function mark(c,g){\n  if(c.off||(!mode&&g)||',
         ''' function mark(c,base22){
  const local22=c.rrWave22||c.localKey22!=null,fallback22=mode*2+Number(base22);
  if(c.off||(!local22&&fallback22===1)||''')
    edit('  const d=current(g),ca=Math.cos(t0),sa=Math.sin(t0),cb=Math.cos(c.yaw),sb=Math.sin(c.yaw);',
         '  const ca=Math.cos(t0),sa=Math.sin(t0),cb=Math.cos(c.yaw),sb=Math.sin(c.yaw);')
    edit('   const ds=Math.hypot(u,v),slip=trailShear(w,patch);',
         '''   const key22=local22?wheelKey22(c,w,b+v,a+u,fallback22):fallback22;
   if(key22===1)continue; // dry gravel goes through imprint()
   const mode=key22>>1,g=!!(key22&1),d=banks[key22];
   const ds=Math.hypot(u,v),slip=trailShear(w,patch);''')
    # Changed maps drive the existing sparse uploader. Publish every affected
    # bank, including rubber and sealed mud which exit this loop early.
    edit('    rubber(c,w,patch,a,b,u,v,ds,patch?.heading??(c.yaw+(w.steer||0)));continue',
         '    rubber(c,w,patch,a,b,u,v,ds,patch?.heading??(c.yaw+(w.steer||0)));d.changed=revision;continue')
    edit('   const rev=++revision;\n   if(mode===4&&!g){smear',
         '   const rev=++revision;d.changed=rev;\n   if(mode===4&&!g){smear')
    edit('   if(cold)bedMemory.finish(d,rev,neutral);\n  }\n  d.changed=revision',
         '   if(cold)bedMemory.finish(d,rev,neutral);\n  }')

    # Dry and rain-covered gravel intentionally share the loose granular bed.
    # Rain pressure still gets its own film bank above. All other wheels must
    # leave the loose bed alone, even if their axle mate is on gravel.
    edit('function imprint(car,dt){', '''function canImprint22(c,g){
 if(!c.rrWave22&&c.localKey22==null)return g&&coating.mode<2;
 for(const w of c.wheels){
  const k=w.waveKey22;
  if(k==null||k<0||k===1||k===3)return true
 }
 return false
}
function imprint(car,dt,base22=true){''')
    edit('  const s=patch?patch.s:car.s+w.z*y-w.x*q,x=patch?patch.across:car.x+w.x*y+w.z*q;',
         '''  const s=patch?patch.s:car.s+w.z*y-w.x*q,x=patch?patch.across:car.x+w.x*y+w.z*q;
  if(car.rrWave22||car.localKey22!=null){
   const k=wheelKey22(car,w,s,x,2*coating.mode+Number(base22));
   if(k!==1&&k!==3)continue
  }''')
    for guard in ('', '!c.wrecked&&'):
        tail = guard+'c.grounded&&Math.abs(c.roll+c.tumbleRoll)<.3&&Math.abs(c.pitch+c.tumblePitch)<.3)imprint(c,h)'
        edit('if(gravel&&coating.mode<2&&'+tail,
             'if(canImprint22(c,gravel)&&'+tail.replace('imprint(c,h)', 'imprint(c,h,gravel)'))

    # RaceAir runs on alternate ticks. Keep q.bank matching the actual wheel
    # even when the camera's car is still on the opposite side of the wave.
    # The original visual front history remains for non-Roulette previews.
    edit(' film(key,s,x){\n  const mode=key>>1;', ''' film(key,s,x,local22=false){
  const mode=key>>1;''')
    edit('  const page=i>=0&&i<256?coating.page(key,j>>3):null;\n  const clear=page?',
         '''  const page=!local22&&i>=0&&i<256?coating.page(key,j>>3):null;
  const clear=local22?coating.sample22(s,x,key):page?''')
    edit('   const kit=c.kit||fitment(gravel,coating.mode,c);',
         '''   const local22=c.rrWave22||c.localKey22!=null;
   const carKey22=c.localKey22!=null&&c.localKey22>=0?c.localKey22:current;
   const kit=c.kit||fitment(!!(carKey22&1),carKey22>>1,c);''')
    edit('    const key=this.front?this.local(x,y,z):current,mode=key>>1,g=key&1;',
         '''    const key=local22?wheelKey22(c,w,ss,sx,current):this.front?this.local(x,y,z):current,mode=key>>1,g=key&1;''')
    edit('    const old=key!==current,terrain=old||w.grit==null?roadSurface(ss,sx,g):w;',
         '    const old=local22?w.waveKey22!==key:key!==current,terrain=old||w.grit==null?roadSurface(ss,sx,g):w;')
    edit('    if(a.material!==mat){a.material=mat;a.stock=1;a.held=a.heldRight=a.heldFine=0}',
         '''    if(a.material!==mat||local22&&a.bank22!==key){a.material=mat;a.stock=1;a.held=a.heldRight=a.heldFine=0}
    a.bank22=key;''')
    edit('    const layer=old||w.layer==null?this.film(key,ss,sx):w.layer;',
         '    const layer=old||w.layer==null?this.film(key,ss,sx,local22):w.layer;')

    # Keep the older Spray controls in the benchmark comparable too.
    edit('  const dirt=gravel||Math.abs(car.hitX)>4.02;',
         '''  if(car.rrWave22||car.localKey22!=null)gravel=!!(coating.waveKey22(car.hitS,car.hitX,car.localKey22??(2*coating.mode+Number(gravel)))&1);
  const dirt=gravel||Math.abs(car.hitX)>4.02;''')
    edit(' wheelSources(car,gravel,dt,speed,r,dx,dz,id,rate,gain){',
         ''' wheelSources(car,base22,dt,speed,r,dx,dz,id,rate,gain){
  const local22=car.rrWave22||car.localKey22!=null,current22=coating.mode*2+Number(base22);''')
    edit('    if(id){\n     // The receiver has wheel rate',
         '''    const key22=local22?wheelKey22(car,w,ss,sx,current22):current22,gravel=!!(key22&1),mode22=key22>>1;
    if(id){
     // The receiver has wheel rate''')
    edit('sweep:lim(coating.sample(ss,sx,gravel))}',
         'sweep:lim(local22?coating.sample22(ss,sx,key22):coating.sample(ss,sx,gravel))}')
    edit('    const wxMode=coating.mode===5?3:coating.mode===6?2:coating.mode;',
         '    const wxMode=mode22===5?3:mode22===6?2:mode22;')
    edit('    const thickness=film?sealedLift(sx,coating.sample(ss,sx,false),sealedDepth(ss,sx)):0;',
         '    const thickness=film?sealedLift(sx,local22?coating.sample22(ss,sx,key22):coating.sample(ss,sx,false),sealedDepth(ss,sx)):0;')
    return s
