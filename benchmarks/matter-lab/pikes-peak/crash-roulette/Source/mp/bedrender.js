// One 6.4 x 8 m torus of columns. Tile origins are integer multiples of
// 16 by 3 physics samples, or 160 by 100 GPU samples. A camera cut never
// changes the seed. Compare overlapping ledger rows before sending work.
async function makeColumnBed(d,code,bindings,create){
 const W=264,H=100,q=d.queue,T=GPUTextureUsage,U=GPUBufferUsage;
 const ring=d.createTexture({size:[2560,3200],format:'rgba16float',usage:T.TEXTURE_BINDING|T.STORAGE_BINDING});
 const raw=d.createTexture({size:[W,H],format:'rgba8unorm',usage:T.TEXTURE_BINDING|T.COPY_DST});
 const jobs=new Int32Array(1024),region=new Int32Array(4),dirty=new Uint8Array(512);
 const bytes=new Uint8Array(W*H*4),words=new Uint32Array(bytes.buffer);
 let previous=words.slice(),x0=-9999,z0=-9999,revision=-1;
 const jobsGPU=create(jobs.byteLength,U.STORAGE),view=create(16,U.UNIFORM);
 bindings[60]=ring.createView();bindings[61]={buffer:view};
 const pipe=await d.createComputePipelineAsync({label:'Contact Bed columns',layout:'auto',compute:{module:code,entryPoint:'fillColumns'}});
 const group=d.createBindGroup({layout:pipe.getBindGroupLayout(0),entries:[
  {binding:2,resource:bindings[2]},{binding:61,resource:bindings[61]},
  {binding:62,resource:bindings[60]},{binding:63,resource:raw.createView()},{binding:64,resource:{buffer:jobsGPU}}
 ]});
 const bed={live:false,bedBytes:0,encode(enc,timing,g,car,gravel,frame){
  this.bedBytes=0;
  const m=coating.mode,kind=m===3||m===5?3:m===6?2:!m&&gravel?1:0;
  // The projection of the lens onto the road determines the focus. Cut
  // updates altogether when the lens is high above the readable surface.
  if(!kind||!(g.bed??1)||Math.abs(frame[33]-frame[69])>11||car.off){
   this.live=false;return 0
  }
  const r=road(car.s);
  const x=frame[32]-r.p[0]+2*frame[36],z=frame[34]-r.p[2]+2*frame[38];
  const a=Math.round(lim((x*r.right[0]+z*r.right[2])*2.5,-7,7))-8;
  const b=Math.round(4*(car.s+lim(x*r.right[2]-z*r.right[0],-14,14)))-16;
  const i0=a*16-4,j0=b*3-2;
  const stamp=bedMemory.stamp(j0,j0+H-1,gravel);
  if(this.live&&a===x0&&b===z0&&revision===stamp)return 0;
  const reset=!this.live||region[2]!==kind||stamp%16!==revision%16||Math.abs(a-x0)>=16||Math.abs(b-z0)>=32;
  this.live=true;this.row=b*3;
  bedMemory.fill(bytes,i0,j0,W,H,gravel);
  dirty.fill(+reset);
  if(!reset){
   const di=(a-x0)*16,dj=(b-z0)*3;
   for(let j=0;j<H;j++){
    const old=(j+dj)*W+di;
    for(let i=0;i<W;i++){
     if(j+dj>=0&&j+dj<H&&i+di>=0&&i+di<W&&words[j*W+i]===previous[old+i])continue;
     // Include the support of the neighbouring chip centres and taps.
     const first=Math.max(0,(i-8)>>4),last=Math.min(15,i>>4);
     for(let v=Math.max(0,Math.floor((j-4)/3));v<=Math.min(31,Math.floor(j/3));v++)
      for(let u=first;u<=last;u++)dirty[v*16+u]=1
    }
   }
  }
  revision=stamp;previous.set(words);
  if(reset||a!==x0||b!==z0){
   x0=a;z0=b;region.set([a,b,kind,0]);
   q.writeBuffer(view,0,region);this.bedBytes+=16
  }
  let n=0;
  for(let i=0;i<512;i++)if(dirty[i]){jobs[n++]=a+(i&15);jobs[n++]=b+(i>>4)}
  if(!n)return 0;
  q.writeTexture({texture:raw},bytes,{bytesPerRow:W*4},[W,H]);
  q.writeBuffer(jobsGPU,0,jobs,0,n);this.bedBytes+=bytes.byteLength+4*n;
  const pass=enc.beginComputePass({label:'Contact Bed',timestampWrites:timing?.stamp('bed')});
  pass.setPipeline(pipe);pass.setBindGroup(0,group);
  pass.dispatchWorkgroups(20,25,n>>1);pass.end();
  return n>>1
 }};
 return bed
}
