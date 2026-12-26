 // Relative packet coordinates are independent of camera translation. Keep
 // the candidate envelope until lens drift consumes its guard band. The GPU
 // still runs the original 3D tests on every retained two-metre square.
 function meadowEnvelope21(){
  const list=new Uint32Array(36*36),prior=new Float64Array(20),current=new Float64Array(20);
  const cuts=new Float64Array(45);
  let count=0,previousSize=0;
  function update(f,size){
   const reach=size+5,guard=6;
   let changed=previousSize!==size;
   // Reproduce inLens as five inequalities n·r <= m. Normalise to metres.
   for(let i=0;i<5;i++){
    const k=i*4,axis=i<2?40:44;
    const scale=i<2?f[39]*f[43]:i<4?f[39]:1;
    const sign=i===4?0:(i&1)?1:-1;
    const nx=f[axis]*sign-f[36]*scale,ny=f[axis+1]*sign-f[37]*scale,nz=f[axis+2]*sign-f[38]*scale;
    const inv=1/Math.sqrt(nx*nx+ny*ny+nz*nz);
    current[k]=nx*inv;current[k+1]=ny*inv;current[k+2]=nz*inv;
    current[k+3]=5*(i===4?1:scale+1)*inv;
    if(!changed){
     const dx=current[k]-prior[k],dy=current[k+1]-prior[k+1],dz=current[k+2]-prior[k+2];
     const allowance=guard-Math.abs(current[k+3]-prior[k+3]);
     if(allowance<=0||(dx*dx+dy*dy+dz*dz)*reach*reach>allowance*allowance)changed=true;
    }
   }
   if(!changed)return false;
   previousSize=size;prior.set(current);
   // Every packet spans eight group centres on each axis, with a further
   // two metres of possible drift from snapping the eye to the world grid.
   // The nominal centre is relative to the middle of that two-metre cell.
   let n=0;
   function plane(x,z,m){
    cuts[n++]=x;cuts[n++]=z;cuts[n++]=m+8*(Math.abs(x)+Math.abs(z))
   }
   for(let i=0;i<20;i+=4){
    const h=current[i+1],m=current[i+3]+guard+.05;
    plane(current[i],current[i+2],m+Math.abs(h)*reach);
    // Eliminate unknown elevation using positive combinations of planes
    // with opposite Y signs. This also works for banked or vertical views.
    for(let j=0;j<i;j+=4)if(h*current[j+1]<0){
     const a=Math.abs(current[j+1]),b=Math.abs(h);
     plane(a*current[i]+b*current[j],a*current[i+2]+b*current[j+2],
           a*m+b*(current[j+3]+guard+.05))
    }
   }
   count=0;
   const radius2=(reach+.05)**2;
   for(let z=0;z<size;z+=8){
    const dz=z*2+7-size,zNear=Math.max(0,Math.abs(dz)-8);
    // Each projected half-plane retains one interval on a row. Intersect
    // with the reach disk before enumerating the remaining packets.
    let high=Math.sqrt(radius2-zNear*zNear)+8,low=-high;
    for(let i=0;i<n;i+=3){
     const x=cuts[i],rhs=cuts[i+2]-dz*cuts[i+1];
     if(x>0)high=Math.min(high,rhs/x);
     else if(x<0)low=Math.max(low,rhs/x);
     else if(rhs<0){high=-Infinity;break}
    }
    const begin=8*Math.max(0,Math.ceil((low+size-7)/16));
    const last=Math.min(size-8,(high+size-7)*.5);
    for(let x=begin;x<=last;x+=8)list[count++]=x|(z<<16)
   }
   return true
  }
  return {list,update,get count(){return count}}
 }
 const grassWindow21=meadowEnvelope21();
 let grassBlocks21=0,grassFull21=0;
