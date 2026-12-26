// R28. Air Study 03 in unbounded world coordinates. The two banks hold
// active cells, never car-local copies. A hash collision is resolved by
// checking all three coordinates. Each slot carries ten additive moments:
// kg, xyz momentum, kg·s, ground height, optical mass, colour moment,
// settling and lifetime. A contribution has no separate life after deposit.
class WakeBank28{
 constructor(n){
  this.n=0;this.cap=n;
  this.map=new Int32Array(65536);this.link=new Int32Array(n);
  this.x=new Int32Array(n);this.y=new Int32Array(n);this.z=new Int32Array(n);
  this.a=new Float64Array(n*10);
 }
 reset(){this.n=0;this.map.fill(0)}
 cell(x,y,z){
  const k=(Math.imul(x,73856093)^Math.imul(y,19349663)^Math.imul(z,83492791))&65535;
  for(let h=this.map[k];h;h=this.link[h-1]){
   const i=h-1;
   if(this.x[i]===x&&this.y[i]===y&&this.z[i]===z)return i
  }
  const i=this.n;
  if(i>=this.cap)return -1;
  this.n++;this.x[i]=x;this.y[i]=y;this.z[i]=z;
  this.link[i]=this.map[k];this.map[k]=i+1;
  const a=this.a,j=10*i;
  a[j]=a[j+1]=a[j+2]=a[j+3]=a[j+4]=a[j+5]=a[j+6]=a[j+7]=a[j+8]=a[j+9]=0;
  return i
 }
}
class Wake28{
 constructor(){
  const n=32768;
  this.cur=new WakeBank28(n);this.out=new WakeBank28(n);
  this.rho=new Float32Array(n);this.tint=new Float32Array(n);
  this.age=new Float32Array(n);this.mass=new Float64Array(n);
  this.hulls=new Float64Array(9*6);this.mask=new Uint16Array(4096);
  this.wave=new Float32Array(4096);
  for(let i=0;i<4096;i++)this.wave[i]=Math.sin(i*Math.PI/2048);
  this.shift=new Float32Array(n);this.from=new Int32Array(n);this.palette=[0,.6,1,-1,.76];this.clear()
 }
 clear(){
  this.cur.reset();this.out.reset();this.axis=0;
  this.lost=this.expired=0;this.bind()
 }
 bind(){
  const g=this.cur;
  this.x=g.x;this.y=g.y;this.z=g.z;this.count=g.n
 }
 read(i){
  const a=this.cur.a,j=i*10,m=a[j],e=a[j+6],h=a[j+4]/m;
  const fade=lim((a[j+4]/a[j+9]-.43)/.57);
  this.age[i]=h;this.mass[i]=m;
  this.tint[i]=a[j+7]/e;
  this.rho[i]=Math.min(14,e*(1-fade*fade*(3-2*fade))/.216)
 }
 add(x,base,z,vx,vy,vz,gx,gz,slot,mat,m,low,lift,row,wx=0,wy=0,wz=0,sx=0,sz=0,dx=0,dz=0){
  if(!(m>0))return;
  const g=this.cur,a=g.a,b=airMedia[mat],tint=this.palette[mat];
  if(!Number.isFinite(x+base+z+vx+vy+vz+dx+dz+gx+gz+wx+wy+wz+sx+sz+m)){this.lost+=m;return}
  const optical=airUnit[mat]*(mat===0?1.36:mat===3?1.42:mat===4?.76:1);
  const steps=Math.min(5,1+Math.floor(Math.max(Math.abs(dx),Math.abs(dz))/.31));
  const ux=vx+.42*wx+.26*sx,uy=vy+.63*wy,uz=vz+.42*wz+.26*sz;
  // Sweep the tyre interval. A footprint straddling a boundary contributes
  // on both sides. The road is banked, so use its local plane for each tap.
  for(let j=0;j<steps;j++){
   const r=(j+.5)/steps-.5,px=x+r*dx,pz=z+r*dz;
   const fx=px/.6-.5,fz=pz/.6-.5,ix=Math.floor(fx),iz=Math.floor(fz);
   const u=fx-ix,v=fz-iz;
   for(let h=0;h<4;h++){
    const w=m/steps*(h&1?u:1-u)*(h&2?v:1-v);
    if(!(w>0))continue;
    const X=ix+(h&1),Z=iz+(h>>1);
    const y=base+gx*((X+.5)*.6-x)+gz*((Z+.5)*.6-z);
    // Interpolate vertically too. The road climbs through the lattice
    // continuously, so the wake must not hop by a cell on each incline.
    const yy=(y+.235)/.6-.5,iy=Math.floor(yy),f=yy-iy;
    for(let n=0;n<2;n++){
     const q=w*(n?f:1-f);
     if(!(q>0))continue;
     const i=g.cell(X,iy+n,Z);
     if(i<0){this.lost+=q;continue}
     const k=i*10,e=q*optical;
     a[k]+=q;a[k+1]+=ux*q;a[k+2]+=uy*q;a[k+3]+=uz*q;
     a[k+5]+=y*q;a[k+6]+=e;a[k+7]+=tint*e;
     a[k+8]+=b[3]*q;a[k+9]+=b[5]*q;
     this.read(i)
    }
   }
  }
  this.count=g.n
 }
 // Cull the convoy by 4.8 m x-z tiles before applying local pressure. The
 // bit mask can alias every 307 m, so retain an exact distance test.
 vehicles(car){
  const fleet=globalThis.peakRivals,b=this.hulls,mask=this.mask;
  mask.fill(0);
  let seen=0;
  for(let i=-1;i<(fleet?.length||0);i++){
   const c=i<0?car:fleet[i];
   if(!c||c.grounded===0||!Number.isFinite(c.s+c.x+c.speed))continue;
   const id=c.netId|0,bit=1<<id;
   if(id<0||id>8||seen&bit)continue;
   seen|=bit;
   const v=Math.abs(c.speed);
   if(v<.5)continue;
   const lane=c.off?fallLane(c):road(c.s),p=at(lane,c.x);
   const ang=lane.heading+(c.course??c.yaw??0),j=id*6,d=c.speed<0?-1:1;
   b[j]=p[0];b[j+1]=p[1];b[j+2]=p[2];
   b[j+3]=Math.sin(ang)*d;b[j+4]=-Math.cos(ang)*d;b[j+5]=Math.min(36,v);
   const X=Math.floor(p[0]/4.8),Z=Math.floor(p[2]/4.8);
   const ax=b[j+3],az=b[j+4],pad=2.4*(Math.abs(ax)+Math.abs(az));
   for(let z=Z-3;z<=Z+3;z++)for(let x=X-3;x<=X+3;x++){
    const u=x*4.8+2.4-p[0],v=z*4.8+2.4-p[2],s=ax*u+az*v,c=ax*v-az*u;
    if(s<=4+pad&&s>=-11.5-pad&&Math.abs(c)<=4.2+pad)mask[(x&63)+((z&63)<<6)]|=bit
   }
  }
 }
 transfer(x,y,z,w,j){
  const i=this.out.cell(x,y,z),a=this.cur.a,b=this.out.a;
  if(i<0){this.lost+=w*a[j];return}
  const k=i*10;
  b[k]+=w*a[j];b[k+1]+=w*a[j+1];b[k+2]+=w*a[j+2];
  b[k+3]+=w*a[j+3];b[k+4]+=w*a[j+4];b[k+5]+=w*a[j+5];
  b[k+6]+=w*a[j+6];b[k+7]+=w*a[j+7];b[k+8]+=w*a[j+8];b[k+9]+=w*a[j+9]
 }
 step(dt,t,car){
  const g=this.cur,o=this.out,a=g.a,b=this.hulls,w=this.wave;
  const side=this.axis;this.axis=(side+1)%3;
  this.vehicles(car);o.reset();
  const wx=.63+.27*Math.sin(t*.63),wz=.19*Math.cos(t*.42)-.26;
  const q=t*632|0,p=t*419|0,r=t*892|0;
  const cut=.0028*Math.max(1,(g.n-10240)*.00036);
  const d=o.a,shift=this.shift;
  for(let i=0;i<g.n;i++){
   const j=i*10,m=a[j],inv=1/m,h=a[j+4]*inv+dt;
   if(this.rho[i]<cut||h*m>=a[j+9]){
    this.expired+=m;continue
   }
   const X=g.x[i],Y=g.y[i],Z=g.z[i];
   const x=(X+.5)*.6,y=(Y+.5)*.6,z=(Z+.5)*.6;
   const H=y-a[j+5]*inv;
   // Divergence-free ambient shears. Angular speeds and wavelengths
   // differ on each axis. New releases inherit the momentum already here.
   const u=w[(Z*231+Y*197-q)&4095],v=w[(X*170-Z*239+p)&4095];
   const f=w[(X*295+Y*317-r)&4095],l=w[(X*321+Z*137-q)&4095];
   const gain=Math.min(1,dt*(5.25+2.3*Math.min(1,h*2)));
   let vx=a[j+1]*inv,vy=a[j+2]*inv,vz=a[j+3]*inv;
   vx+=gain*(wx+u*.73-vx);
   vy+=gain*(.53*v+.48*l+.18-a[j+8]*inv-vy);
   vz+=gain*(wz+.9*f-vz);
   let cars=this.mask[((X>>3)&63)+(((Z>>3)&63)<<6)];
   while(cars){
    const k=(31-Math.clz32(cars&-cars))*6;
    cars&=cars-1;
    const dx=x-b[k],dy=y-b[k+1],dz=z-b[k+2];
    if(dx*dx+dz*dz>153||dy< -1.65||dy>5.1)continue;
    const ax=b[k+3],az=b[k+4],s=dx*ax+dz*az,c=dz*ax-dx*az;
    if(Math.abs(c)>4.2||s>4||s< -11.5)continue;
    const speed=b[k+5],C=Math.abs(c);
    const nose=lim((s+1.85)*.52)*lim((4-s)*.61)*lim(1.58-.82*C)*lim(1.72-dy*.73);
    const trail=lim((-s-.88)*.54)*lim((s+11.5)*.136)*lim(1.6-C*.42);
    const amp=speed*dt;
    const push=amp*(3.9*nose+.61*trail);
    const spread=amp*(9.5*c/(.24+C)*nose+trail*(.39*u+.45*l+.38*c*(1.5-H)));
    vx+=ax*push-az*spread;vz+=az*push+ax*spread;
    vy+=amp*(3.5*nose+trail*(1.36+.66*v+.68*l-.4*C-.31*H))
   }
   if(H<.31&&vy<0){
    if(a[j+8]>.24*m&&h>.20){this.expired+=m;continue}
    vy=0
   }
   a[j+1]=vx*m;a[j+2]=vy*m;a[j+3]=vz*m;a[j+4]=h*m;
   // Rotating first-order flux split. Each axis advances three substeps
   // once per cycle. Limit outflow to keep every occupied cell nonnegative.
   const vel=side===0?vx:side===1?vy:vz,dir=vel<0?-1:1;
   const n=o.n++,k=n*10;
   const key=(Math.imul(X,73856093)^Math.imul(Y,19349663)^Math.imul(Z,83492791))&65535;
   o.link[n]=o.map[key];o.map[key]=n+1;
   o.x[n]=X;o.y[n]=Y;o.z[n]=Z;
   const moved=Math.min(.985,Math.abs(vel)*dt*5);
   shift[n]=moved*dir;
   const keep=1-Math.abs(shift[n]);
   d[k]=m*keep;d[k+1]=a[j+1]*keep;d[k+2]=a[j+2]*keep;d[k+3]=a[j+3]*keep;
   d[k+4]=a[j+4]*keep;d[k+5]=a[j+5]*keep;d[k+6]=a[j+6]*keep;
   d[k+7]=a[j+7]*keep;d[k+8]=a[j+8]*keep;d[k+9]=a[j+9]*keep;
   this.from[n]=j
  }
  // Surviving cells retain their own slot. Only the outgoing flux needs
  // a spatial lookup.
  for(let i=0,n=o.n;i<n;i++){
   const v=shift[i];
   if(!v)continue;
   const dir=v>0?1:-1;
   const j=this.from[i],moved=Math.abs(v);
   this.transfer(o.x[i]+(side===0?dir:0),o.y[i]+(side===1?dir:0),o.z[i]+(side===2?dir:0),moved,j)
  }
  this.cur=o;this.out=g;this.bind();
  for(let i=0;i<o.n;i++)this.read(i)
 }
}
