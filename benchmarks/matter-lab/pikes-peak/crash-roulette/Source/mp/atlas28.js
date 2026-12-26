// Overlapping storage pages have disjoint draw interiors. Extra samples are a
// guard band for filtering warped coordinates, never additional optical mass.
class Atlas28 {
 constructor(){
  this.ids=new Uint16Array(4096);this.links=new Uint16Array(1536);this.pool=[];this.list=[];
  this.grid=new Uint16Array(96*96*288);
  this.last=0;
 }
 page(x,y,z){
  const key=(Math.imul(x,73856093)^Math.imul(y,19349663)^Math.imul(z,83492791))&4095;
  let a;
  for(let h=this.ids[key];h;h=this.links[h-1]){
   a=this.pool[h-1];
   if(a.x===x&&a.y===y&&a.z===z)return a
  }
  const i=this.list.length;
  if(i>=1536){this.overflow++;return null}
  if(i===this.pool.length)this.pool.push({x:0,y:0,z:0,p:[0,0,0],v:[0,0,0],rx:4.16,ry:4.16,rho:1,kind:0,base:0,lift:0,life:1,seed:i,age:0,
   offset:12*((i&7)+96*((i>>3&7)+96*(i>>6)))});
  a=this.pool[i];a.x=x;a.y=y;a.z=z;this.links[i]=this.ids[key];this.ids[key]=i+1;this.list.push(a);
  a.p[0]=(x*8+4)*.6;a.p[1]=(y*8+4)*.6;a.p[2]=(z*8+4)*.6;
  a.x0=a.y0=a.z0=8;a.x1=a.y1=a.z1=0;
  return a
 }
 rebuild(flow){
  const {grid,list}=this;
  this.ids.fill(0);list.length=0;this.overflow=0;
  grid.fill(0,0,this.last);
  let kg=0,birth=0;
  for(let i=0;i<flow.count;i++){
   const m=flow.mass[i];kg+=m;birth+=m*flow.age[i];
   const d=flow.rho[i];if(d<.00012)continue;
   const x=flow.x[i],y=flow.y[i],z=flow.z[i];
   const r=Math.min(255,.5+255*Math.sqrt(d/12))|0;
   const value=r|((.5+r*(flow.tint[i]+1)*.5)<<8);
   const u1=(x+2)>>3,v1=(y+2)>>3,w1=(z+2)>>3;
   for(let w=(z-2)>>3;w<=w1;w++)for(let v=(y-2)>>3;v<=v1;v++)for(let u=(x-2)>>3;u<=u1;u++){
    const b=this.page(u,v,w);if(!b)continue;
    const l=x-8*u,h=y-8*v,k=z-8*w;
    grid[b.offset+(l+2)+96*((h+2)+96*(k+2))]=value;
    b.x0=Math.min(l-2,b.x0);b.y0=Math.min(h-2,b.y0);b.z0=Math.min(k-2,b.z0);
    b.x1=Math.max(l+3,b.x1);b.y1=Math.max(h+3,b.y1);b.z1=Math.max(k+3,b.z1);
   }
  }
  this.kg=kg;this.age=kg?birth/kg:0;
  this.last=96*96*12*Math.ceil(list.length/64);
  this.staged=true
 }
}
