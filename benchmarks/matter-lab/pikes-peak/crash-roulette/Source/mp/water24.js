// Surface water. SI at the vehicle boundary. Cell heights in mm internally,
// so a change of 1 mm over 1 m² is exactly one litre (~1 kg).
// The neutral texture is a deterministic equilibrium (matched by rainRest).
// Store only departures from that equilibrium on the existing road pages.
const roadWater=(()=>{
 const cell=1/240, maxRise=12.7, hz=30;
 const pool=[],zero=new Uint8Array(8192);
 let receipts=new WeakMap(),clock=0,dt=1/120,profile=0;
 const account={moved:0,spray:0,returned:0,exchange:0,landed:0,runoff:0};
 // One representative of the low ballistic fraction per shoulder. The
 // remainder leaves the local sheet as tread carry, spray and suspended mist.
 // Schedule by physics tick independently of graphics quality and camera.
 const falling=Array.from({length:64},()=>[]);
 // The two controlled cases are full-width instrumented runs. Normal driving
 // gets depressions of different lengths offset from the road centreline.
 function rest(s,x,g){
  if(profile)return profile===1?.25:5;
  const catchment=.62*valnoise(.68*x+.076*s,.31*s-.24*x)+
   .28*valnoise(1.73*x-.13*s,.83*s+.19*x)+.10*valnoise(.35*x,.074*s);
  const verge=smooth(3.4,5.3,Math.abs(x));
  const pool=smooth(.48,.74,catchment+.074*verge);
  return (g?.72:1)*(.22+.42*catchment+4.95*pool*pool+.37*verge)
 }
 function level(s,x,g,cut){
  const b=rest(s,x,g);
  return (b-Math.max(0,cut)*(b-.054)+Math.max(0,-cut)*maxRise)*.001
 }
 function setProfile(n){
  profile=lim(n|0,0,2);clear()
 }
 function clear(){
  receipts=new WeakMap();
  account.moved=account.spray=account.returned=account.exchange=account.landed=account.runoff=0;
  for(const bucket of falling)bucket.length=0
 }
 // Pages are on four staggered phases, avoiding a simultaneous burst of
 // all cars' return flow. Wheel sampling and displacement stay at 120 Hz.
 function begin(delta){dt=delta;clock++;return clock&3}
 function alloc(p,g){
  if(p.flow)return p.flow;
  const f=pool.pop()||{bed:new Float32Array(8192),d:new Float32Array(8192),
   u:new Float32Array(8192),v:new Float32Array(8192),foam:new Uint8Array(8192),
   lo:new Uint16Array(32),hi:new Uint16Array(32)};
  f.g=g;f.bed.fill(0);f.d.fill(0);f.u.fill(0);f.v.fill(0);f.foam.fill(0);
  f.lo.fill(256);f.hi.fill(0);f.age=0;f.turn=0;p.flow=f;return f
 }
 function free(p){
  if(p.flow&&pool.length<96)pool.push(p.flow);
  p.flow=null
 }
 function bed(p,f,i,j,k){
  if(f.bed[k])return f.bed[k];
  const b=f.bed[k]=rest(j/12,(i-128)*.05,f.g);
  const n=p.bytes[k]-128;
  f.d[k]=n>0?-n*(b-.054)/127:-n*.1;
  return b
 }
 function encode(f,k){
  const d=f.d[k];
  return 128+Math.round(lim(d<0?-127*d/(f.bed[k]-.054):-10*d,-127,127))
 }
 function span(f,i,j){
  const r=j&31;
  if(i-3<f.lo[r])f.lo[r]=Math.max(10,i-3);
  if(i+3>f.hi[r])f.hi[r]=Math.min(246,i+3);
  f.age=0
 }
 function page(d,j,rev,g,wet,neutral){
  const key=j>>5;
  let p=d.get(key);
  if(!p){p={bytes:neutral.slice(),bank:d,key,rainAge:0};d.set(key,p)}
  if(!p.flow){alloc(p,g);wet.add(p)}
  p.rev=rev;return p
 }
 // Each shoulder receives a share of exactly the volume removed. The
 // impulse biases the initial sheet velocity, independent of gravity waves.
 function deposit(d,rev,g,wet,neutral,x,s,mm,energy,ux,uz){
  const fx=x*20+128,fz=s*12,i0=Math.floor(fx),j0=Math.floor(fz);
  let out=0;
  for(let j=j0;j<=j0+1;j++){
   const wz=1-Math.abs(j-fz);if(wz<=0)continue;
   for(let i=i0;i<=i0+1;i++){
    if(i<11||i>245)continue;
    const dose=mm*wz*(1-Math.abs(i-fx));if(dose<=0)continue;
    const p=page(d,j,rev,g,wet,neutral),f=p.flow,k=((j&31)<<8)+i;
    bed(p,f,i,j,k);span(f,i,j);
    const add=Math.min(dose,Math.max(0,maxRise-f.d[k]));
    f.d[k]+=add;out+=add;
    f.u[ux<0?k-1:k]+=ux*add;
    if(uz>=0)f.v[k]+=uz*add;
    else if(k>=256)f.v[k-256]+=uz*add;
    else {
     const prev=page(d,j-1,rev,g,wet,neutral).flow;
     span(prev,i,j-1);prev.v[7936+i]+=uz*add
    }
    f.foam[k]=Math.min(255,f.foam[k]+Math.round(215*energy*add/(add+.86)));
    p.bytes[k]=encode(f,k)
   }
  }
  return out
 }
 function land(banks,rev,wet,neutral,active){
  const q=falling[clock&63];
  for(let n=0;n<q.length;n+=5){
   const g=q[n],d=banks[g?3:2],dose=q[n+3];
   if(active&&!active(q[n+2],q[n+1],g))continue;
   const amount=deposit(d,rev,g,wet,neutral,q[n+1],q[n+2],dose,q[n+4],0,0);
   account.landed+=amount*cell;
   d.changed=rev
  }
  q.length=0
 }
 // Integrate the newly swept strip, including fractional cell coverage.
 // Overlapping passes read actual residual water. No time-based source.
 function sweep(c,w,patch,a,b,u,v,ds,slip,g,d,rev,wet,neutral){
  if(!Number.isFinite(ds+a+b)||!(w.load>0)||ds<.00005||ds>2.6)return;
  const theta=patch?.heading??(c.yaw+(w.steer||0)),ct=Math.cos(theta),st=Math.sin(theta);
  const tx=u/ds,tz=v/ds,side=tx*ct-tz*st,travel=tx*st+tz*ct;
  const load=lim(Math.sqrt(w.load/3200),0,1.25),kit=c.kit;
  const width=(kit?.width||.22)*trailSpan(patch);
  const half=.5*Math.hypot(width*travel,(.118+.06*load)*side);
  const flow=ds/dt,spin=Math.abs((w.spin||0)*(patch?.radius||kit?.radius||.338));
  const throwSpeed=lim((.78*flow+.22*spin)/38);
  const groove=[.30,1.46,1.12,1.24,1.08,.94,.87,1.31][kit?.id]??1.05;
  const shove=lim(.76*load+.13*smooth(2,24,flow)+.065*slip,0,.96);
  const kinetic=smooth(.9,18,flow+.25*Math.abs(spin-flow));
  const laneBias=lim(side*Math.sign(travel||1)*.88,-.74,.74);
  // Project a cell onto the travel axes. Partial end cells are shared by
  // adjacent substeps, including at crawling speeds or in reverse.
  const along=Math.max(.05*Math.abs(tx),Math.abs(tz)/12);
  const cross=Math.max(.05*Math.abs(tz),Math.abs(tx)/12);
  const pad=half+.066;
  let volume=0,air=0,water=0,left=0,right=0,area=0;
  const i0=Math.max(11,Math.ceil((a+Math.min(0,u)-pad)*20+128));
  const i1=Math.min(245,(a+Math.max(0,u)+pad)*20+128);
  for(let j=Math.ceil((b+Math.min(0,v)-pad)*12);j<=(b+Math.max(0,v)+pad)*12;j++){
   const z=j/12-b;
   for(let i=i0;i<=i1;i++){
    const x=(i-128)*.05,dx=x-a;
    const r=dx*tz-z*tx,h=dx*tx+z*tz;
    const w0=Math.min(cross,half+.5*cross-Math.abs(r));
    const l0=Math.min(ds,h+.5*along)-Math.max(0,h-.5*along);
    if(w0<=0||l0<=0)continue;
    const apron=1-smooth(5.45,5.95,Math.abs(x));
    if(apron<=0)continue;
    const p=page(d,j,rev,g,wet,neutral),f=p.flow,k=((j&31)<<8)+i;
    const B=bed(p,f,i,j,k),depth=B+f.d[k];
    const coverage=w0*l0/(along*cross);
    const free=Math.max(0,depth-.054),pond=free/(free+groove);
    const full=(w0/cross)*apron*shove*(.62+.38*B/(B+groove));
    // Fractional end cells compose as (1-full)^a * (1-full)^(1-a).
    // The hydraulic pass must not depend on where a 120 Hz step ends.
    const removed=free*(l0>=along-1e-9?full:-Math.expm1((l0/along)*Math.log1p(-full)));
    if(removed<=0)continue;
    f.d[k]-=removed;span(f,i,j);p.bytes[k]=encode(f,k);
    // A loaded groove can eject mist from thin water. Bow/side sheets
    // grow with excess depth. At walking pace almost all water stays low.
    const fraction=lim(throwSpeed*(.105+.15*pond+.064*slip)+.14*pond*kinetic,0,.49);
    const thrown=removed*fraction;
    const portion=lim(.5+.36*r/half+.56*laneBias);
    left+=(removed-thrown)*(1-portion);right+=(removed-thrown)*portion;
    volume+=removed;air+=thrown;water+=depth*coverage*apron;area+=coverage;
    f.foam[k]=Math.max(f.foam[k],Math.round(66*kinetic*pond*coverage))
   }
  }
  if(volume<=0)return;
  // A two-row halo lets a wake cross page boundaries even at a stop.
  for(const j of [Math.floor(12*(b+Math.min(0,v)))-1,Math.ceil(12*(b+Math.max(0,v)))+1]){
   const i=lim(Math.round(128+20*(a+.5*u)),14,242);
   for(let h=-1;h<=1;h++){
    const f=page(d,j+h,rev,g,wet,neutral).flow;
    span(f,i-4,j+h);span(f,i+4,j+h)
   }
  }
  const depth=water/area,energy=kinetic*smooth(.31,3.8,depth);
  const offset=half+.042+.035*energy;
  const cx=a+.5*u,cs=b+.5*v;
  let stayed=0;
  for(let sign=-1;sign<=1;sign+=2){
   const push=sign*offset,x=cx+push*tz,z=cs-push*tx;
   const part=sign<0?left:right;
   // Keep streams continuous over a long sweep. Some fluid bulges forward
   // beside the tread, and is available for capture on the next pass.
   if(air>.004&&energy>.035){
    const sample=hash01(Math.round(cx*100)+sign*43,Math.round(cs*100));
    const jet=Math.min(62,flow)*(.143+.239*smooth(.5,4.5,depth));
    // Same 9 mm launch height, velocity envelope and linear drag as
    // liquidVS. Invert y(t)=0 with a bounded bisection for low spray.
    const lift=jet*(.08+.12*sample),tau=.24;
    let lo=0,hi=.49;
    for(let pass=0;pass<7;pass++){
     const t=(lo+hi)*.5;
     if(.009+(lift+9.81*tau)*tau*(1-Math.exp(-t/tau))>9.81*tau*t)lo=t;
     else hi=t
    }
    const travel=tau*(1-Math.exp(-hi/tau));
    const arc=sign*jet*(.38+.55*sample)*travel;
    const lead=.08+flow*(.04+.074*sample)*travel;
    const dose=air*.39*energy*part/Math.max(.0001,left+right);
    const dest=falling[(clock+lim(Math.round(hi/dt),1,63))&63];
    dest.push(g,x+tx*lead+tz*arc,z+tz*lead-tx*arc,dose,energy*.73)
   }
   const n=Math.ceil(ds/.063);
   for(let l=0;l<n;l++){
    const t=(l+.5)/n-.5;
    const force=sign*(.045+.19*energy)*hz*.05;
    stayed+=deposit(d,rev,g,wet,neutral,x+t*u,z+t*v,part/n,energy,
     force*tz+.038*tx,(-force*tx+.038*tz))
   }
  }
  // Saturated shoulders and off-apron runoff leave the local sheet.
  const spill=Math.max(0,volume-air-stayed);
  account.moved+=volume*cell;account.returned+=stayed*cell;
  account.spray+=air*cell;account.runoff+=spill*cell;account.exchange-=spill*cell;
  let rec=receipts.get(w);
  if(!rec){rec={tick:-3,kg:0,litres:0,export:0,depth:0,bias:0,steps:0};receipts.set(w,rec)}
  if(clock-rec.tick>1||rec.steps>=2)rec.steps=rec.kg=0;
  const kg=air*cell;
  rec.litres+=volume*cell;rec.export+=kg;
  const share=rec.kg>0?kg/(rec.kg+kg):1;
  // Both 120 Hz contributions belong to the next 60 Hz release.
  rec.depth=lerp(rec.depth,depth*.001,share);
  const split=(right-left)/Math.max(.000001,right+left);
  rec.bias=lerp(rec.bias,lim(tz*split,-1,1),share);
  rec.kg+=kg;rec.tick=clock;rec.steps++
 }
 function consume(w){
  const r=receipts.get(w);
  if(!r||!r.steps||clock-r.tick>1)return null;
  const out={kg:r.kg,depth:r.depth,bias:r.bias};
  r.kg=r.steps=0;return out
 }
 // Linearised shallow-water pressure gradient on the anomaly, staggered
 // face discharge in mm m/s. Only the wetted bed connects neighbouring
 // cells. Each face transfers the same volume out and in. 30 Hz gives
 // CFL < .4 at the deepest supported depth. Viscous losses dominate on film.
 function flux(f,k,to,h,b1,b2,vel,step){
  const a=f.d[k],b=to.d[h];
  if(Math.abs(a-b)<.0004&&Math.abs(vel[k])<.0001)return;
  const depth=Math.min(b1+a,b2+b);
  const sea=Math.max(.02,Math.min(b1,b2)+.5*(a+b));
  const q=lim((vel[k]+.00981*step*sea*(a-b))*(depth<.34?.50:.88),-2.6,2.6);
  const sent=lim(q*step,-Math.min(b2+b-.054,maxRise-a),Math.min(b1+a-.054,maxRise-b));
  f.d[k]=a-sent;to.d[h]=b+sent;vel[k]=sent/step;
  if(Math.abs(sent)<.002||!(f.foam[k]|to.foam[h]))return;
  const forward=sent>0,donor=forward?f.foam:to.foam,taker=forward?to.foam:f.foam;
  const from=forward?k:h,dest=forward?h:k;
  const carried=Math.round(donor[from]*Math.min(.4,Math.abs(sent)/Math.max(.1,forward?b1+a:b2+b)));
  donor[from]-=carried;taker[dest]=Math.min(255,taker[dest]+carried)
 }
 function update(p,active,split){
  const f=p.flow,next=p.bank.get(p.key+1);
  f.age+=1/hz;f.turn++;
  if(f.age>.94){free(p);return false}
  const first=p.key*32;
  for(let r=0;r<32;r++){
   if(f.hi[r]<f.lo[r])continue;
   const j=first+r,below=r===31?next:p,other=below?.flow;
   if((f.turn&7)===0){
    if(f.lo[r]>10)f.lo[r]--;
    if(f.hi[r]<246)f.hi[r]++
   }
   for(let i=f.lo[r],k=(r<<8)+i;i<=f.hi[r];i++,k++){
    if(split&&!active(j/12,(i-128)*.05,f.g))continue;
    const b1=f.bed[k]||bed(p,f,i,j,k);
    if(i<f.hi[r]&&(!split||active(j/12,(i-127)*.05,f.g)))flux(f,k,f,k+1,b1,f.bed[k+1]||bed(p,f,i+1,j,k+1),f.u,20/hz);
    if(other&&other.lo[(r+1)&31]<=i&&i<=other.hi[(r+1)&31]&&(!active||!split&&r!==31||active((j+1)/12,(i-128)*.05,f.g))){
     const h=(k+256)&8191;
     flux(f,k,other,h,b1,other.bed[h]||bed(below,other,i,j+1,h),f.v,12/hz)
    }
   }
  }
  return true
 }
 function finish(p,active){
  const f=p.flow;
  // Open system. Rain and drainage relax toward the undisturbed map.
  const loss=f.g?.026:.014;
  let delta=0;
  for(let r=0;r<32;r++){
   for(let i=f.lo[r],k=(r<<8)+i;i<=f.hi[r];i++,k++){
    if(active&&!active((p.key*32+r)/12,(i-128)*.05,f.g))continue;
    delta-=f.d[k]*loss;f.d[k]*=1-loss;
    if(f.foam[k])f.foam[k]=Math.floor(f.foam[k]*(f.g?.856:.919));
    p.bytes[k]=encode(f,k)
   }
  }
  account.exchange+=delta*cell
 }
 return {level,rest,sweep,clear,consume,land,get profile(){return profile},setProfile,begin,
  update,finish,free,zero,account,receipt:w=>receipts.get(w)}
})();

