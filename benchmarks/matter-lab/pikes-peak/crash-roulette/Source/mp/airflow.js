// Air Study 02 / race transport. One shared, sparse material field, in metres.
// A cell follows its mass rather than a fixed grid on the winding road. Nearby
// contributions merge by material, conserving mass and momentum. No per-car
// volume, camera-space injection, or distance gate on tyre releases.
const AIR_CELLS=2560,AIR_JETS=1536;
const airMedia=[
 // density, fine radius µm, settling, roll strength, relaxation, life, spread
 [2550,2.25,.075,1.12,.13,4.32,1.06],
 [1000,56,.41,.59,.095,1.75,.91],
 [680,144,.37,.95,.19,2.68,1.08],
 [1530,90,1.15,.28,.08,.91,.72],
 [1380,1.36,-.56,.85,.14,3.84,1.02]
];
const airUnit=airMedia.map(a=>1.5e6/(a[0]*a[1]));
// A flight is a weighted sum of launch, trailing roll, settling and
// ambient transport. Bake the velocity response once for each material,
// mountain pressure band and wetness class. One row per 1/60 second.
// Altitude is metres above sea level. Wetness is the solved road film,
// not an independent measurement of atmospheric humidity.
const airCurve=new Float32Array(5*4*3*320*6);
for(let mat=0;mat<5;mat++)for(let high=0;high<4;high++)for(let wet=0;wet<3;wet++){
 const m=airMedia[mat],density=Math.exp(-high*390/8400);
 const damp=1+.13*wet,relax=m[4]/density;
 const span=(mat===1?.59:mat===3?.36:mat===2?.85:1.03)/damp;
 let gain=0,swirl=0;
 for(let i=0;i<320;i++){
  const t=(i+.5)/60,io=(((mat*4+high)*3+wet)*320+i)*6;
  const slip=Math.exp(-t/relax);
  const response=1-Math.exp(-1/(60*relax));
  gain+=response*((1-Math.exp(-t*7))*Math.exp(-t/span)-gain);
  swirl+=response*(Math.sin(t*4.25)*Math.exp(-t/(1.38*span))-swirl);
  airCurve[io]=slip;
  airCurve[io+1]=gain*density;
  airCurve[io+2]=swirl*density;
  airCurve[io+3]=(1-slip)*m[2]*damp/density;
  airCurve[io+4]=(1-slip)*(.31+.69*(1-Math.exp(-t*1.67)));
  airCurve[io+5]=m[6]*(.78+.43/(1+8*t))/(60*damp);
 }
}
class RaceAir extends Spray{
 constructor(){
  super();
  this.inlet=new AirContacts();
  this.take=this.emit.bind(this);
  this.freePool=Array.from({length:AIR_CELLS},()=>({
   p:[.1,.1,.1],v:[.1,.1,.1],oldX:.1,oldY:.1,oldZ:.1,seed:.1,age:.1,kind:0,slot:0,life:.1,
   rx:.1,ry:.1,rho:.1,base:.1,gx:.1,gz:.1,lift:.1,m:.1,width:.1,drift:.1,rise:.1,
   row:0,ix:.1,iy:.1,iz:.1,wx:.1,wy:.1,wz:.1,sx:.1,sz:.1,mix:0,next:0,keyX:0,keyY:0,keyZ:0
  }));
  this.hash=new Int32Array(4096);this.burstState=new Float32Array(36*6);

  this.jets=new Float32Array(AIR_JETS*20);
  this.mode=2;this.clear();
 }
 clear(){
  if(this.freePool&&this.mode===2)for(const a of this.air)this.freePool.push(a);
  super.clear();
  this.inlet?.clear();this.burstState?.fill(0);
  this.jetHead=this.jetCount=this.stepId=0;this.contacts=this.deposits=this.grams=0;
  this.gatherMS=this.flowMS=0;this.released=this.expired=this.clipped=0;
 }
 setMode(mode){
  if(mode===this.mode)return;
  if(mode===2||this.mode===2||mode<0||this.mode<0)this.clear();
  this.mode=mode
 }
 // Air and water leaving the tread have a common origin and speed. Store
 // the source once, evaluate the short ballistics per visible sample on GPU.
 emit(x,y,z,dx,dz,gx,gz,speed,slip,side,spin,radius,kg,fine,bias,carried,mat,id){
  if(!(kg>0))return;
  const slot=id>>>2,v=Math.abs(speed);
  const sn=speed<0?-1:1,tx=dx*sn,tz=dz*sn;
  // Read the resolved velocity in the wheel frame. It already includes
  // yaw, steering and lateral slip. Do not solve the car or its wake again.
  const line=(id&1)?1:-1;
  const wet=this.inlet.slots[id]?.wet||0;
  const row=((mat*4+lim(Math.floor((y-2660)/390),0,3))*3+wet)*1920;
  const draft=Math.min(34,v+.12*Math.abs(slip))*airMedia[mat][3];
  const scrub=Math.min(38,Math.hypot(slip,side)),act=Math.min(62,v+scrub);
  const out=(mat===1?.21:mat===2?.155:mat===3?.095:.12)*act;
  const kick=Math.min(11,(mat===1?.053:mat===2?.098:mat===3?.052:.078)*act+.21*scrub+.12*Math.abs(spin)*radius*carried);
  const aft=lim(-.56*slip-.045*speed+.08*speed*carried,-16,16);
  const off=.088+.13*carried;
  x-=tx*off+speed*dx/120;z-=tz*off+speed*dz/120;
  const amount=kg*fine;
  this.grams+=1000*kg;this.deposits++;
  if(mat!==4){
   const b=this.jets,j=this.jetHead*20;
   b[j]=x;b[j+1]=y;b[j+2]=z;b[j+3]=radius;
   b[j+4]=dx;b[j+5]=dz;b[j+6]=mat;b[j+7]=speed;
   b[j+8]=gx;b[j+9]=gz;b[j+10]=spin;b[j+11]=carried;
   b[j+12]=this.rand();b[j+13]=this.stepId;b[j+14]=kg;b[j+15]=bias;
   b[j+16]=aft;b[j+17]=kick;b[j+18]=out;b[j+19]=side;
   this.jetHead=(this.jetHead+1)%AIR_JETS;
   if(this.jetCount<AIR_JETS)this.jetCount++;
  }
  const b=this.burstState;
  for(let e=0;e<2;e++){
   const m=amount*(e?bias:1-bias);
   if(!(m>1e-9))continue;
   const shoulder=e?1:-1,j=id*6+e*3,fan=mat===1?.65:.49;
   for(let k=j;k<j+3;k++)b[k]=.79*b[k]+(this.rand()-.5)*.82;
   const forward=aft*(1+fan*b[j])-.32*b[j+2];
   const lateral=(shoulder*out-.44*side)*(1+fan*b[j+2])+.4*b[j];
   const up=Math.max(.02,kick*(1+fan*b[j+1]));
   const across=.104*shoulder;
   const px=x-dz*across,pz=z+dx*across;
   // The delayed fraction takes a short saltation hop before breaking
   // free. Pair alternate shoulders with low and high releases by mass.
   const low=this.rand()<(mat===1?.38:mat===2?.27:mat===3?.21:.31);
   this.addAir(px,y+gx*(px-x)+gz*(pz-z),pz,dx*forward-dz*lateral,low?up*.26:up,dz*forward+dx*lateral,
     gx,gz,slot,mat,m,low,lim(act/34),row,
     tx*draft*(.059+.027*b[j])-dz*(draft*(.048*line+.055*b[j+2])-.22*side),
     draft*Math.max(-.02,.108+.109*b[j+1]+.05*b[j])*(low?.35:1),
     tz*draft*(.059+.027*b[j])+dx*(draft*(.048*line+.055*b[j+2])-.22*side),
     -dz*draft*(.038*line+.088*b[j+1]),dx*draft*(.038*line+.088*b[j+1]))
  }
 }
 addAir(x,base,z,vx,vy,vz,gx,gz,slot,mat,m,low,lift,row=mat*23040,wx=0,wy=0,wz=0,sx=0,sz=0){
  this.released+=m;
  const a=this.freePool.pop();
  if(!a){this.clipped+=m;return}
  const p=a.p,v=a.v,s=this.rand();
  a.oldX=p[0]=x;a.oldY=p[1]=base+.087;a.oldZ=p[2]=z;
  a.ix=v[0]=vx;a.iy=v[1]=vy;a.iz=v[2]=vz;
  a.row=row;a.wx=wx;a.wy=wy;a.wz=wz;a.sx=sx;a.sz=sz;
  a.seed=s;a.age=0;a.slot=slot;a.kind=mat;a.life=airMedia[mat][5]*(.78+.42*s);
  a.m=m;a.gx=gx;a.gz=gz;a.base=base;a.lift=lift;
  a.width=.31+.09*s;a.drift=low?.095+.12*s:0;a.rise=low?.41:1;
  a.rx=a.width;a.ry=.21;a.rho=0;a.mix=-1;
  this.air.push(a)
 }
 // Impact dust and smoke still follow the original collision energy and
 // travel direction. Transfer only these bursts into the moving field.
 release(p,v,kind,load,lift,tyre){
  if(this.mode!==2)return super.release(p,v,kind,load,lift,tyre);
  this.addAir(p[0],p[1]-.085,p[2],v[0],v[1],v[2],0,0,0,kind===2?4:0,.0027*load,false,lift)
 }
 // One merge in a spatial bucket, with an exact cell and material check
 // after hashing. Never merge a fresh wet jet with hot rubber or powder.
 combine(a,b){
  const total=b.m+a.m,u=a.m/total,ap=a.p,bp=b.p;
  const dx=ap[0]-bp[0],dy=ap[1]-bp[1],dz=ap[2]-bp[2];
  const width=b.width*b.width;
  b.width=Math.sqrt(width+u*(a.width*a.width-width)+1.65*u*(1-u)*(dx*dx+dy*dy+dz*dz));
  for(let k=0;k<3;k++){bp[k]+=u*(ap[k]-bp[k]);b.v[k]+=u*(a.v[k]-b.v[k])}
  b.oldX+=u*(a.oldX-b.oldX);b.oldY+=u*(a.oldY-b.oldY);b.oldZ+=u*(a.oldZ-b.oldZ);
  b.age+=u*(a.age-b.age);b.base+=u*(a.base-b.base);b.life+=u*(a.life-b.life);
  b.gx+=u*(a.gx-b.gx);b.gz+=u*(a.gz-b.gz);b.drift+=u*(a.drift-b.drift);
  b.rise+=u*(a.rise-b.rise);b.lift+=u*(a.lift-b.lift);
  b.ix+=u*(a.ix-b.ix);b.iy+=u*(a.iy-b.iy);b.iz+=u*(a.iz-b.iz);
  b.wx+=u*(a.wx-b.wx);b.wy+=u*(a.wy-b.wy);b.wz+=u*(a.wz-b.wz);
  b.sx+=u*(a.sx-b.sx);b.sz+=u*(a.sz-b.sz);
  if(u>.5){b.slot=a.slot;b.row=a.row}
  b.m=total
 }
 advanceAir(dt){
  const t=this.flow,c=airCurve,gas=this.air,hash=this.hash;
  const pressure=gas.length>2290?2.53:gas.length>2020?1.81:gas.length>1500?1.29:1;
  hash.fill(0);
  let n=0;
  const wind=.63+.27*Math.sin(t*.63),wz=.19*Math.cos(t*.42)-.26;
  for(let j=0;j<gas.length;j++){
   const a=gas[j],p=a.p,v=a.v,h=a.age+=dt,mat=a.kind;
   if(h>=a.life){this.expired+=a.m;this.freePool.push(a);continue}
   const x=p[0],z=p[2],y=Math.max(.04,p[1]-a.base);
   const row=a.row+6*Math.min(319,(60*h-.5)|0);
   const kick=c[row],pulse=c[row+1],roll=c[row+2],ambient=c[row+4];
   // Only two shared wind components change with the clock. Burst shape
   // and spin are inherited at launch and advect even after a camera cut.
   v[0]=a.ix*kick+a.wx*pulse+a.sx*roll+ambient*(wind+a.sx*.4);
   v[2]=a.iz*kick+a.wz*pulse+a.sz*roll+ambient*(wz+a.sz*.4);
   if(h<a.drift)v[1]-=9.81*dt;
   else v[1]=a.iy*kick+a.wy*pulse-c[row+3]+ambient*(a.seed-.34)*.88;
   a.oldX=x;a.oldY=p[1];a.oldZ=z;
   a.base+=dt*(a.gx*v[0]+a.gz*v[2]);
   p[0]+=v[0]*dt;p[1]=a.base+Math.max(.052,y+v[1]*dt);p[2]+=v[2]*dt;
   if(p[1]<a.base+.055){
    if(h<a.drift){a.drift=0;v[1]=.32+.52*Math.abs(v[1]);a.iy=v[1]}
    else if(mat===3&&h>.21){this.expired+=a.m;this.freePool.push(a);continue}
    else v[1]=Math.max(0,v[1])
   }
   a.width=Math.min(3.95,a.width+c[row+5]*(.53+.50*a.lift)*(1+.32*a.seed));
   const level=h<.15?0:h<.48?1:h<1.12?2:h<2?3:4;
   const inv=1/(pressure*(level===0?.44:level===1?.72:level===2?1.08:level===3?1.56:2.21));
   const u=Math.floor(p[0]*inv),b=Math.floor(p[1]*inv),w=Math.floor(p[2]*inv);
   const k=(Math.imul(u,73856093)^Math.imul(b,19349663)^Math.imul(w,83492791)^mat*17^level*311)&4095;
   let linked=false;
   for(let l=hash[k];l;l=gas[l-1].next){
    const other=gas[l-1];
    if(other.keyX!==u||other.keyY!==b||other.keyZ!==w||other.mix!==level||other.kind!==mat)continue;
    this.combine(a,other);this.freePool.push(a);linked=true;break
   }
   if(linked)continue;
   a.keyX=u;a.keyY=b;a.keyZ=w;a.mix=level;a.next=hash[k];gas[n++]=a;hash[k]=n;
  }
  gas.length=n;
  for(let j=0;j<n;j++){
   const a=gas[j],s=a.age,k=s/a.life,r=a.rx=Math.min(4.35,a.width),m=a.kind;
   a.ry=r*(.51+.22*a.rise+.14*a.seed+.10*a.lift)*(m===1?.84:1);
   // Integral of (1 - r²)² over a unit ball = 32π/105. Expansion
   // redistributes a fixed optical mass, only settling fades it.
   const depth=a.m*airUnit[m]*(m===0?1.36:m===3?1.42:m===4?.76:1);
   a.rho=Math.min(14,depth*(1-smooth(.36,1,k))*lim(.37+s*8)/(.95744*r*r*a.ry));
  }
 }
 tick(car,gravel,dt,t,mode=2){
  if(!(dt>0))return;
  this.setMode(mode);
  if(mode===0||mode===1){super.tick(car,gravel,dt,t);return}
  this.verge?.tick(car,mode===2?this:null);
  if(mode<0)return;
  const work=car.chassisJ||0;
  if(work-this.chassisJ>240&&car.hitKind&&Number.isFinite(car.hitS+car.hitX+car.hitY)){
   const lane=car.off?fallLane(car):road(car.s);
   const heading=lane.heading+(car.course??car.yaw)+(car.speed<0?PI:0);
   this.burst(car,gravel,work-this.chassisJ,{speed:Math.abs(car.speed),dir:[Math.sin(heading),0,-Math.cos(heading)]})
  }
  this.chassisJ=work;
  let n=0;
  for(const b of this.bits){
   if((b.age+=dt)>=b.life)continue;
   b.v[1]-=dt*11;
   for(let i=0;i<3;i++)b.p[i]+=dt*b.v[i];
   b.alpha=(1-b.age/b.life)**1.3;this.bits[n++]=b
  }
  this.bits.length=n;
  if(n>448)this.bits.splice(0,n-448);
  this.stepId++;this.flow+=dt;
  // Split intake and transport over adjacent 120 Hz physics ticks.
  // Project from the two latest transport positions on every display frame.
  if(this.stepId&1){
   if(this.air.length){
    const start=performance.now();
    this.advanceAir(dt*2);
    this.flowMS+=performance.now()-start
   }
   return
  }
  const mark=performance.now();
  this.deposits=this.grams=0;
  this.contacts=this.inlet.gather(car,gravel,dt*2,t,this.take);

  while(this.jetCount){
   const idx=(this.jetHead+AIR_JETS-this.jetCount)%AIR_JETS;
   if(this.stepId-this.jets[idx*20+13]<96)break;
   this.jetCount--
  }
  this.gatherMS+=performance.now()-mark;
 }
}
