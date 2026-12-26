// Read-only 60 Hz bridge from the solved tyre patches to the airborne field.
// Units are world metres, seconds and kg. Y is the actual support point.
// A wheel owns its own stream and tread inventory even when the camera cuts.
class AirContacts {
 constructor(){
  this.slots=Array.from({length:36},()=>({wheel:null,record:null,seq:0,seed:0,
   wet:0,gust:0,drift:0,held:0,heldRight:0,heldFine:0,stock:1,material:-1}));
  this.key=-1;this.clock=-Infinity;this.front=this.older=this.event=null;
 }
 clear(){
  // Preserve the front history when resetting the release buffers.
  for(const a of this.slots){a.wheel=a.record=null;a.seq=a.held=a.heldRight=a.heldFine=0}
 }
 fronts(car,key,t){
  const source=coating.pulse;
  const change=source!==this.event?source:null;
  if(this.key<0||change?.reset||t<this.clock||t-this.clock>1.2){
   this.older=this.front=null
  }else if(this.key!==key){
   const p=change?.key===key?at(road(change.s),change.x):at(car.off?fallLane(car):road(car.s),car.x);
   this.older=this.front;this.front={p,key:this.key,start:t,r2:0}
  }
  this.event=source;this.key=key;this.clock=t;
  for(let f=this.front;f;f=f===this.front?this.older:null){
   const age=t-f.start,r=1.1+54*age+19*age*age+69*Math.max(0,age-1.4)**4;
   if(r>26000){
    if(f===this.front)this.front=null;
    this.older=null;break
   }
   f.r2=r*r
  }
 }
 local(x,y,z){
  let key=this.key;
  for(let f=this.front;f;f=f===this.front?this.older:null){
   const u=x-f.p[0],v=.8*(y-f.p[1]),w=z-f.p[2];
   if(u*u+v*v+w*w<=f.r2)break;
   key=f.key
  }
  return key
 }
 // A not-yet-reached patch sees the previous signed pressure page. Never
 // switch game weather or apply another imprint for a remote visual sample.
 film(key,s,x){
  const mode=key>>1;
  if(!mode)return 0;
  const i=Math.round(x*20+128),j=Math.round(s*12);
  const page=i>=0&&i<256?coating.page(key,j>>3):null;
  const clear=page?(page.bytes[((j&31)<<8)+i]-128)/127:0;
  if(mode===4&&!(key&1))return sealedLift(x,clear,sealedDepth(s,x));
  return Math.max(0,AirContacts.depth[mode]-AirContacts.cut[mode]*clear)
 }
 gather(car,gravel,dt,t,emit){
  if(!(dt>0))return 0;
  const current=coating.mode*2+Number(gravel),others=globalThis.peakRivals;
  this.fronts(car,current,t);
  let count=0,seen=0;
  for(let n=-1;n<(others?.length||0);n++){
   const c=n<0?car:others[n];
   if(!c||!c.wheels)continue;
   const slot=c.netId|0;
   if(slot<0||slot>8||seen&(1<<slot))continue;
   seen|=1<<slot;
   const ca=Math.cos(c.yaw),sa=Math.sin(c.yaw),rate=c.yawRate||0;
   const kit=c.kit||fitment(gravel,coating.mode,c);
   for(let i=0;i<4;i++){
    const w=c.wheels[i];
    if(!w)continue;
    const id=slot*4+i,a=this.slots[id],patch=w.contact?.active?w.contact:null;
    if(a.wheel!==w){
     a.wheel=w;a.record=null;a.seq=a.held=a.heldRight=a.heldFine=a.gust=a.drift=0;
     a.seed=Math.imul(id+1,0x9e3779b9);a.stock=1
    }
    const q=bedMemory.airFor(w),steps=q?(q===a.record?q.seq-a.seq:q.seq):0;
    a.record=q;a.seq=q?.seq||0;
    if(c.grounded===0||trailOpen(w,patch)){
     a.held=a.heldRight=a.heldFine=0;continue
    }
    const theta=patch?.heading??c.yaw+(w.steer||0);
    const spin=w.spin??0,radius=patch?.radius||kit.radius,turn=spin*radius;
    let speed=w.airAlong,side=w.sideSpeed,slip=w.airSlip,scrub=w.scrub;
    if(speed==null){
     // Pose-only peers and previews may have no solved wheel this tick.
     const steer=theta-c.yaw,co=Math.cos(steer),si=Math.sin(steer);
     const vf=(c.longSpeed??c.speed)-rate*(patch?.x??w.x),vs=(c.vLat||0)+rate*(patch?.z??w.z);
     speed=vf*co+vs*si;side=vs*co-vf*si;slip=turn-speed;scrub=Math.sqrt(slip*slip+side*side)
    }
    const roll=Math.abs(speed);
    const act=roll+scrub;
    if(!(act>.22)&&a.held<1e-5)continue;
    const sx=patch?patch.across:c.x+w.x*ca+w.z*sa,ss=patch?patch.s:c.s+w.z*ca-w.x*sa;
    const lane=c.off?fallLane(c,c.runout+ss-c.s):road(ss);
    const rx=lane.right[0],rz=lane.right[2],x=lane.p[0]+rx*sx,z=lane.p[2]+rz*sx;
    let y=lane.p[1]+lane.bank*sx+(patch?.y??(c.off?0:edgeSupport(ss,sx,w.road,lane)));
    if(c.off&&patch?.y==null)y=ground(x,z);
    const key=this.front?this.local(x,y,z):current,mode=key>>1,g=key&1;
    const edge=c.off?1:smooth(3.98,4.64,Math.abs(sx));
    const old=key!==current,terrain=old||w.grit==null?roadSurface(ss,sx,g):w;
    const grit=terrain.grit||0,dirt=g?Math.max(.56*edge,terrain.fines??.62):Math.max(edge,grit*(.18+.55*grit));
    const rim=patch?.type==='rim',loaded=lim(Math.sqrt(w.load/3250),0,1.65);
    const gross=lim((kit.width||.22)/.22,.5,1.8)*trailSpan(patch)*loaded;
    const activity=act/(act+7),shear=scrub/(scrub+6);
    const work=!mode&&!g&&!rim&&edge<.6?smooth(1.3,6.8,scrub)*smooth(1100,17500,w.watts||w.load*scrub):0;
    const mat=mode===4?3:mode===1?1:mode?2:work>dirt?4:0;
    if(a.material!==mat){a.material=mat;a.stock=1;a.held=a.heldRight=a.heldFine=0}
    if(!mat&&!dirt&&!a.held)continue;
    const layer=old||w.layer==null?this.film(key,ss,sx):w.layer;
    a.wet=layer>.008?2:layer>.0003?1:0;
    if(old&&!c.off&&Math.abs(sx)<5.95)y+=terrain.height+layer-(w.road||0);
    const wheel=Math.abs(turn);
    // A swept area, not a distance timer. Sliding scrubs the patch while
    // a spinning, stationary wheel only has a small footprint to scavenge.
    const advance=Math.sqrt(speed*speed+side*side);
    const impulse=dt*gross*(advance+.28*Math.min(10,scrub));
    let kg=0,bias=.5;
    if(mat===4){
     kg=.14*dt*gross*work*(1-grit)
    }else if(mat===1||mat===3||mode===2){
     const depth=Math.max(layer,edge*AirContacts.depth[mode]*.42);
     const dose=mat===1?84:mat===3?19.5:7.6;
     kg=impulse*dose*depth*(.72+.38*activity+.72*shear)
    }else if(!old&&!c.off&&q&&q.bank===key&&steps>0){
     // The bed reports solid litres. Net export escapes permanently.
     // Some of the bank transfer also travels briefly above ground before
     // settling at the shoulder. Straight snow sweeps bank virtually 100%.
     // This is a visual path for that transfer, never a second subtraction.
     const moved=q.moved+(steps>1?q.prev:0),net=q.net+(steps>1?q.prevNet:0);
     const right=q.right+(steps>1?q.prevR:0),outR=q.outR+(steps>1?q.prevOutR:0);
     // Coarse, unbanked stones mostly stay low. Powder has a much
     // larger mobile fraction. These are game-tuned airborne shares.
     const escape=mat===0?.115:1;
     const transit=(mat===0?.046:mode===6?.52:.82)*lim(.34+activity+.15*shear);
     const amount=net*escape+(moved-net)*transit;
     if(amount>1e-8){
      const direction=Math.sign(speed)||1;
      bias=.5+direction*((outR*escape+(right-outR)*transit)/amount-.5);
      kg=amount*(mat===0?(.67+.48*lim(dirt)):mode===6?.77:.95)
     }
    }else{
     // The network transmits wheel state and signed pressure, not the
     // sender's solver history. Sample the remaining supply without edits.
     kg=impulse*(mat===0?.035*lim(dirt):.0043*layer*1000)*(.82+.23*activity+.92*shear)
    }
    // At a standstill the solver doesn't sweep a new cell. Limit the
    // visual fallback to the stock within the existing footprint. Smoke
    // is supplied by rubber, so it remains available during burnouts.
    if(mat!==4){
     a.stock+=(1-a.stock)*lim(advance*dt/.21);
     kg*=a.stock;
     if(advance<1&&scrub>0)a.stock*=Math.exp(-dt*scrub*.53*(1-advance))
    }
    // Correlate throw and shoulder loading over short, independent spans.
    // The sequence depends only on this wheel, never on draw order or FPS.
    let seed=a.seed;
    seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;
    a.gust+=(seed/2147483648-a.gust)*Math.min(1,dt*13);
    seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;
    a.drift+=(seed/2147483648-a.drift)*Math.min(1,dt*8);
    a.seed=seed;
    kg*=lim(1+1.23*a.gust,.38,1.91)*smooth(.22,3,act);
    const tilt=lim((w.camberBias||0)+(c.roll||0),-.7,.7);
    bias=lim(bias-.29*side/(3+Math.abs(side))+.27*tilt+.48*a.drift,.035,.965);
    const fine=mat===4?1:lim(AirContacts.fines[mat]*(.3+.65*activity+.4*shear+.14*a.gust));
    const delay=rim?0:wheel/(wheel+4)*AirContacts.tread[mat];
    const release=1-Math.exp(-dt*(1.3+wheel/(mat===3?.74:.42)));
    const dropped=a.held*release,dr=a.heldRight*release,df=a.heldFine*release,stored=kg*delay;
    a.held+=stored-dropped;a.heldRight+=stored*bias-dr;a.heldFine+=stored*fine-df;
    const direct=kg-stored,total=direct+dropped;
    if(!(total>1e-7&&Number.isFinite(total+x+y+z+theta)))continue;
    const bank=lane.bank+(c.off?0:(terrain.slope||0)-.012*Math.sign(sx));
    const gx=rz*lane.grade+rx*bank,gz=-rx*lane.grade+rz*bank;
    emit(x,y,z,Math.sin(lane.heading+theta),-Math.cos(lane.heading+theta),gx,gz,
     speed,slip,side,spin,radius,total,(direct*fine+df)/total,(direct*bias+dr)/total,dropped/total,mat,id);
    count++
   }
  }
  return count
 }
}
AirContacts.depth=[0,.0016,.024,.086,.016,.150,.004];
AirContacts.cut=[0,.0015,.020,.065,.043,.117,.002];
AirContacts.tread=[.08,.24,.18,.31,0];
AirContacts.fines=[.081,.115,.185,.015,1];
