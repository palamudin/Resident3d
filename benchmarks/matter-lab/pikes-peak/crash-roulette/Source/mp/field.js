// Camera-relative sparse wake. Each material point keeps its physical lifetime,
// position and stable release seed. The compacted index is never a random ID.
function fieldBins(){
 const near=new Float32Array(4096*20),far=new Float32Array(near.length);
 let mask,rect,width,height;
 const result={near,far,prepare,rect};
 function prepare(f,spray,phase,w,h,nearPlane){
  const tw=Math.ceil(w/64),th=Math.ceil(h/64),stride=(tw+31)>>5;
  if(width!==w||height!==h){
   width=w;height=h;
   mask=new Uint32Array(stride*th);
   result.rect=rect=new Float32Array(4*tw*th)
  }else mask.fill(0);
  const substep=phase;
  result.study=spray.mode===2;
  if(result.study)phase=(1-(spray.stepId&1)+phase)*.5;
  let front=0,back=0,projected=0;
  const sy=.5/f[39],sx=sy/f[43],nx=Math.hypot(1,.5/sx),ny=Math.hypot(1,.5/sy);
  const fx=.5/sx,fy=.5/sy,guardX=5/w,guardY=5/h;
  for(let k=0;k<spray.air.length;k++){
   const a=spray.air[k],p=a.p;
   const x=lerp(a.oldX??p[0],p[0],phase)-f[32],y=lerp(a.oldY??p[1],p[1],phase)-f[33],z=lerp(a.oldZ??p[2],p[2],phase)-f[34];
   const d=x*f[36]+y*f[37]+z*f[38],rx=a.rx,ry=a.ry;
   const r=Math.max(rx,ry);
   if(d+r<=nearPlane||a.rho*r<.00012)continue;
   const u=x*f[40]+y*f[41]+z*f[42],v=-(x*f[44]+y*f[45]+z*f[46]);
   if(Math.abs(u)>d*fx+r*nx||Math.abs(v)>d*fy+r*ny)continue;
   // Exact tangent slopes of the anisotropic support in camera space.
   // A low ribbon of grit should not cost the same as a sphere of its width.
   // Where it crosses the eye plane, use conservative half-space bounds.
   let l=0,t=0,b=1,e=1;
   const r2=rx*rx,dy=ry*ry-r2,zz=r2+dy*f[37]*f[37],s=d*d-zz;
   if(d>0&&s>.00001){
    const mx=d*u-dy*f[41]*f[37],my=d*v+dy*f[45]*f[37];
    const ex=Math.sqrt(Math.max(0,mx*mx+s*(r2+dy*f[41]*f[41]-u*u)));
    const ey=Math.sqrt(Math.max(0,my*my+s*(r2+dy*f[45]*f[45]-v*v)));
    l=Math.max(0,.5+(mx-ex)*sx/s-guardX);e=Math.min(1,.5+(mx+ex)*sx/s+guardX);
    t=Math.max(0,.5+(my-ey)*sy/s-guardY);b=Math.min(1,.5+(my+ey)*sy/s+guardY)
   }else{
    if(u>r)l=Math.max(0,.5+(u-r)*sx/(d+r)-guardX);
    if(u< -r)e=Math.min(1,.5+(u+r)*sx/(d+r)+guardX);
    if(v>r)t=Math.max(0,.5+(v-r)*sy/(d+r)-guardY);
    if(v< -r)b=Math.min(1,.5+(v+r)*sy/(d+r)+guardY)
   }
   if(e<=l||b<=t)continue;
   projected+=(e-l)*(b-t);
   const px=sy*h*r/Math.max(.085,d),dist=Math.sqrt(x*x+y*y+z*z);
   const amount=(1-smooth(8,24,dist-r))*smooth(1.6,7,px)*smooth(.001,.023,a.rho*r);
   const close=amount>.0005;
   let n=close?front:back;
   const out=close?near:far;
   out[n++]=x;out[n++]=y;out[n++]=z;out[n++]=rx;
   out[n++]=ry;out[n++]=a.rho;out[n++]=a.kind;out[n++]=p[1]-a.base;
   out[n++]=l;out[n++]=t;out[n++]=e;out[n++]=b;
   out[n++]=a.seed;out[n++]=a.age;out[n++]=amount;out[n++]=a.age/a.life;
   out[n++]=a.v[0];out[n++]=a.v[1];out[n++]=a.v[2];out[n++]=a.lift;
   if(close)front=n;else back=n;
   // Union of occupied tiles, including the reconstruction footprint.
   const i0=Math.max(0,(l*w-6)>>6),i1=Math.min(tw-1,(e*w+6)>>6);
   const j0=Math.max(0,(t*h-6)>>6),j1=Math.min(th-1,(b*h+6)>>6);
   const first=i0>>5,last=i1>>5,lo=-1<<(i0&31),hi=0xffffffff>>>(31-(i1&31));
   for(let j=j0*stride;j<=j1*stride;j+=stride){
    if(first===last){mask[j+first]|=lo&hi;continue}
    mask[j+first]|=lo;mask[j+last]|=hi;
    for(let n=j+first+1;n<j+last;n++)mask[n]=-1
   }
  }
  if(back)near.set(far.subarray(0,back),front);
  result.sources=(front+back)/20;result.close=front/20;
  // A launch record carries a whole fan of grains. Clip it before
  // uploading, without ever enumerating its individual droplets on CPU.
  let jets=0;
  if(result.study&&result.sources){
   const b=spray.jets,cap=b.length/20;
   for(let i=1;i<=spray.jetCount;i++){
    const j=((spray.jetHead+cap-i)%cap)*20;
    const age=(spray.stepId+substep-b[j+13])/120;
    if(age>.76)break;
    if(age>(b[j+6]===1?.49:.73))continue;
    const x=b[j]-f[32],y=b[j+1]-f[33],z=b[j+2]-f[34];
    if(x*x+y*y+z*z>1024)continue;
    const r=1+age*(7+Math.abs(b[j+16])+b[j+17]+b[j+18]+.5*Math.abs(b[j+19]));
    const d=x*f[36]+y*f[37]+z*f[38];
    if(d+r<nearPlane||Math.abs(x*f[40]+y*f[41]+z*f[42])>d*fx+r*nx||
      Math.abs(x*f[44]+y*f[45]+z*f[46])>d*fy+r*ny)continue;
    const o=front+back+jets++*20;
    near[o]=x;near[o+1]=y;near[o+2]=z;
    for(let k=3;k<20;k++)near[o+k]=b[j+k];
    near[o+13]=age
   }
  }
  result.jets=jets;result.debris=result.study?jets*16+result.close*8:result.close*16;
  let runs=0,area=0,tiles=0;
  for(let j=0;j<th;j++){
   const row=j*stride,y=j*64,endY=Math.min(y+64,h);
   for(let i=0;i<tw;){
    if(!(mask[row+(i>>5)]&(1<<(i&31)))){i++;continue}
    const begin=i++;
    while(i<tw&&(mask[row+(i>>5)]&(1<<(i&31))))i++;
    const x=begin*64,endX=Math.min(i*64,w);
    tiles+=i-begin;area+=(endX-x)*(endY-y);
    rect[runs++]=x/w;rect[runs++]=y/h;rect[runs++]=endX/w;rect[runs++]=endY/h
   }
  }
  result.pixels=Math.round(projected*Math.ceil(w/4)*Math.ceil(h/4));
  result.runs=runs/4;result.bytes=(result.sources+jets)*80+runs*4;result.area=area;result.tiles=tiles;
  return result
 }
 return result
}

// No grid clear, density injection or view-ray loop. Coarse optical depth,
// a tiled lighting resolve, and depth-soft particles on top of that field.
async function makeWakeField(d,code,bindings,create,tex){
 const q=d.queue,bins=fieldBins(),gpu=create(bins.near.byteLength,GPUBufferUsage.STORAGE);
 bindings[65]={buffer:gpu};
 // Periodic random lattice, never an image or a baked smoke stamp. Hardware
 // trilinear interpolation gives a continuous vector field from a single tap.
 const flow=d.createTexture({size:[32,32,32],dimension:'3d',format:'rgba8unorm',usage:GPUTextureUsage.TEXTURE_BINDING|GPUTextureUsage.COPY_DST});
 const random=new Uint32Array(32*32*32);
 for(let i=0,s=218;i<random.length;i++){
  s^=s<<13;s^=s>>>17;s^=s<<5;random[i]=s
 }
 q.writeTexture({texture:flow},random,{bytesPerRow:128,rowsPerImage:32},[32,32,32]);
 bindings[68]=flow.createView();
 const add={srcFactor:'one',dstFactor:'one',operation:'add'},over={...add,dstFactor:'one-minus-src-alpha'};
 async function build(v,f,ids,op){
  const target={format:'rgba16float'};
  if(op)target.blend={color:op,alpha:op};
  const pipeline=await d.createRenderPipelineAsync({label:'Wake / '+f,layout:'auto',vertex:{module:code,entryPoint:v},
    fragment:{module:code,entryPoint:f,targets:[target]},primitive:{topology:'triangle-strip'}});
  let group;
  return {
   link(){group=d.createBindGroup({layout:pipeline.getBindGroupLayout(0),entries:ids.map(binding=>({binding,resource:bindings[binding]}))})},
   draw(enc,timer,key,view,n){
    const pass=enc.beginRenderPass({label:key,timestampWrites:timer?.stamp(key),colorAttachments:[{view,loadOp:op===over?'load':'clear',clearValue:[0,0,0,0],storeOp:'store'}]});
    pass.setPipeline(pipeline);pass.setBindGroup(0,group);pass.draw(4,n);pass.end()
   }
  }
 }
 const [sun,far,near,resolve,fringe]=await Promise.all([
  build('tauVS','tauFS',[0,65],add),
  build('fieldVS','fieldFS',[0,1,2,6,7,9,12,28,56,65,68,69],add),
  build('finesVS','finesFS',[0,2,9,65,66],over),
  build('runsVS','scatterFS',[0,1,2,9,66,67,68,69]),
  build('shardsVS','shardsFS',[0,2,9,65,66,69],over)
 ]);
 bindings[69]=tex(448,320,"rgba16float").createView();sun.link();
 let image,ranges,depth,stale=true;
 function prepare(f,dust,phase,w,h,n,free){
  const data=bins.prepare(f,dust,phase,w,h,n);
  f[132]=+data.study;f[133]=data.sources;f[134]=data.close;
  f[135]=dust.flow;f[139]=+free;
  f[156]=w;f[157]=h;f[158]=Math.ceil(w/4);f[159]=Math.ceil(h/4);
  if(data.sources){
   q.writeBuffer(gpu,0,data.near,0,(data.sources+data.jets)*20);
   if(!ranges||ranges.size<data.rect.byteLength){
    ranges?.destroy();ranges=create(data.rect.byteLength,GPUBufferUsage.STORAGE);bindings[67]={buffer:ranges};stale=true
   }
   q.writeBuffer(ranges,0,data.rect,0,data.runs*4);
  }
  return data
 }
 function render(enc,timer,w,h){
  if(depth!==bindings[9]||!image||image.width!==Math.ceil(w/4)||image.height!==Math.ceil(h/4)){
   depth=bindings[9];image?.destroy();image=tex(Math.ceil(w/4),Math.ceil(h/4),'rgba16float');
   bindings[66]=image.createView();stale=true
  }
  if(stale){far.link();resolve.link();near.link();fringe.link();stale=false}
  sun.draw(enc,timer,'wakeSun',bindings[69],bins.sources);
  far.draw(enc,timer,'wakeFar',bindings[66],bins.sources);
  resolve.draw(enc,timer,'wakeResolve',bindings[20],bins.runs);
  if(bins.debris)(bins.study?fringe:near).draw(enc,timer,'wakeNear',bindings[20],bins.debris);
  return 3+(bins.debris?1:0)
 }
 return {prepare,render,dirty(){stale=true}}
}
