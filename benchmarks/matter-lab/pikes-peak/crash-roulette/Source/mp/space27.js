// Immutable broad phase. Groups are packed by the longest spatial axis once.
// Masks encode plane tests that can still change before this page expires.
// The first frame and a cut can query the same tree synchronously, with no
// trip around the mountain and no requirement to wait on a worker.
function packSpace27(src,k){
 const n=src.length,stride=k>=4?6:5,data=new Float64Array(n*stride),order=Uint32Array.from({length:n},(_,i)=>i),nodes=[];
 for(let j=0;j<n;j++){
  const b=src[j],i=j*stride;
  if(k>=4){
   data.set(b.box,i);
   if(k===5&&!b.enlarged)for(let h=3;h<6;h++)data[i+h]+=10
  }else{data[i]=b.x;data[i+1]=b.y;data[i+2]=b.z;data[i+3]=b.r;data[i+4]=b.cat||0}
 }
 function build(lo,hi){
  let x=Infinity,y=x,z=x,X=-x,Y=X,Z=X,max=0,cat=0;
  for(let j=lo;j<hi;j++){
   const i=order[j]*stride,a=data[i],b=data[i+1],c=data[i+2];
   x=Math.min(x,a);X=Math.max(X,a);y=Math.min(y,b);Y=Math.max(Y,b);z=Math.min(z,c);Z=Math.max(Z,c);
   max=Math.max(max,data[i+3]);
   if(k>=4)max=Math.max(max,data[i+4],data[i+5]);
   if(k===0)cat|=1<<data[i+4]
  }
  const at=nodes.length;
  nodes.push((x+X)*.5,(y+Y)*.5,(z+Z)*.5,(X-x)*.5,(Y-y)*.5,(Z-z)*.5,max,cat,lo,hi,0);
  if(hi-lo>10){
   const axis=Y-y>Math.max(X-x,Z-z)?1:X-x>Z-z?0:2,mid=(lo+hi)>>>1;
   order.subarray(lo,hi).sort((a,b)=>data[a*stride+axis]-data[b*stride+axis]);
   build(lo,mid);build(mid,hi);
   nodes[at+8]=-1
  }
  nodes[at+10]=nodes.length
 }
 if(n)build(0,n);
 return {data,order,nodes:new Float64Array(nodes)}
}
function walkSpace27(k,tree,q){
 const {nodes:a,data:d,order}=tree,{m,p,wide,back}=q;
 const bits=new Uint32Array((order.length+31)>>>5),mask=new Uint8Array(order.length);
 const stride=k>=4?6:5;
 const reach=k===1?(back?390:wide?4600:1460):k===2?157:back?520:wide?4930:4700;
 const depth=k===0&&!back?(wide?4930:1200):reach,side=k===0&&!back?(wide?1100:485):reach;
 const planes=[];
 if(k<3&&m)for(let i=0;i<24;i+=4){
  if(Math.abs(m[i]*p[0]+m[i+1]*p[1]+m[i+2]*p[2]+m[i+3])<=50)planes.push(i)
 }
 let nodes=0,leaves=0,n=0;
 outer:for(let u=0;u<a.length;){
  // Test a parent first, then only its surviving subtrees. Node shadows
  // use a conservative box, leaf shadows use the exact three half extents.
  nodes++;
  const x=a[u],y=a[u+1],z=a[u+2],rx=a[u+3],ry=a[u+4],rz=a[u+5],r=a[u+6],cat=a[u+7],end=a[u+10];
  if(k>=4){
   for(let h=0;h<2;h++){
    const c=m[h]*x+m[h+4]*y+m[h+8]*z+m[h+12];
    const radius=Math.abs(m[h])*(r+rx)+Math.abs(m[h+4])*(r+ry)+Math.abs(m[h+8])*(r+rz);
    if(Math.abs(c)>2.011+radius){u=end;continue outer}
   }
  }else if(k===3){
   if(Math.abs(x-p[0])>314.01+rx||Math.abs(z-p[2])>314.01+rz){u=end;continue}
  }else{
   const dx=Math.abs(x-p[0]),dy=Math.abs(y-p[1]),dz=Math.abs(z-p[2]);
   const limit=k===0&&!(cat&1)?(cat&2?depth:side):reach;
   if(Math.max(0,dx-rx)**2+Math.max(0,dy-ry)**2+Math.max(0,dz-rz)**2>(limit+r+25.01)**2){u=end;continue}
   const slack=25.01+r+.0625*(dx+dy+dz+rx+ry+rz);
   for(let j=0;j<planes.length;j++){
    const h=planes[j];
    if(m[h]*x+m[h+1]*y+m[h+2]*z+m[h+3]+Math.abs(m[h])*rx+Math.abs(m[h+1])*ry+Math.abs(m[h+2])*rz<-slack){u=end;continue outer}
   }
  }
  if(a[u+8]<0){u+=11;continue}
  leaf:for(let t=a[u+8];t<a[u+9];t++){
   const j=order[t],i=j*stride,X=d[i],Y=d[i+1],Z=d[i+2],R=d[i+3],b=d[i+4];
   leaves++;
   let test=0;
   if(k>=4){
    for(let h=0;h<2;h++){
     const c=m[h]*X+m[h+4]*Y+m[h+8]*Z+m[h+12];
     const radius=Math.abs(m[h])*R+Math.abs(m[h+4])*b+Math.abs(m[h+8])*d[i+5];
     if(Math.abs(c)>2.01+radius)continue leaf
    }
   }else if(k===3){
    if(Math.abs(X-p[0])>314||Math.abs(Z-p[2])>314)continue
   }else{
    const lim=(b===1?depth:b===2?side:reach)+R;
    const dist=Math.sqrt((X-p[0])**2+(Y-p[1])**2+(Z-p[2])**2);
    if(dist>lim+25)continue;
    if(dist>=lim-25)test=64;
    // A page is valid for 24 m of eye displacement, 24 m of plane
    // offset at its anchor and 1/16 of unit-normal drift. One extra
    // metre absorbs roundoff. Test all omitted (usually far) planes.
    const margin=25+.0625*dist;
    if(m){
     test|=63;
     for(let j=0;j<planes.length;j++){
      const h=planes[j],distPlane=m[h]*X+m[h+1]*Y+m[h+2]*Z+m[h+3]+R;
      if(distPlane < -margin)continue leaf;
      if(distPlane>margin)test&=~(1<<(h>>2))
     }
    }
   }
   bits[j>>>5]|=1<<(j&31);mask[j]=test;n++
  }
  u=end
 }
 // Restore original draw order including equal-depth ties without a sort.
 const out=new Uint32Array(n);let w=0;
 for(let i=0;i<bits.length;i++){
  let word=bits[i];
  while(word){
   const j=(i<<5)+31-Math.clz32(word&-word);
   out[w++]=j*128+mask[j];word&=word-1
  }
 }
 return {out,nodes,leaves}
}
