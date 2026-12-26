 // Distinct road histories survive a switch. Empty pages are identical across
 // snapshots. The revision counter never resets on a clear or room change.
 const conditions=Array.from({length:14},(_,id)=>{
  const m=id>>1,p=profiles[m];
  return new Float32Array([m===5?3:m===6?2:m,m===4&&!(id&1)?0:p[5],p[6],p[7]])
 });
 function makeGPU(d,q){
  const texture=d.createTexture({label:'Weather pressure · 14 road histories',size:[256,4096,14],format:'r8unorm',usage:GPUTextureUsage.TEXTURE_BINDING|GPUTextureUsage.COPY_DST});
  const versions=new Float64Array(128*14),used=new Int32Array(14);
  const empty=new Uint8Array(256*4096).fill(128);
  for(let b=0;b<14;b++)q.writeTexture({texture,origin:[0,0,b]},empty,{bytesPerRow:256},[256,4096]);
  let cursor,source;const changed=new Float64Array(14);
  function update(frame,g,s){
   const id=mode*2+Number(g);
   frame.set(conditions[id],176);
   const first=Math.floor(s*12/32)-64;
   const moved=first!==cursor||banks!==source;
   cursor=first;source=banks;
   let writes=0;
   for(let b=0;b<14;b++){
    // A render may span a pickup and several simulation ticks. Revisit
    // any bank written by local wheels, rain, network traffic or a reset.
    const bank=banks[b];
    if(!moved&&changed[b]===(bank.changed||0))continue;
    changed[b]=bank.changed||0;
    if(!bank.size&&!used[b])continue;
    for(let row=first;row<first+128;row++){
     const slot=row&127,at=b*128+slot,page=bank.get(row),rev=page?.rev??0;
     if(versions[at]===rev)continue;
     q.writeTexture({texture,origin:[0,slot*32,b]},page?.bytes??neutral,{bytesPerRow:256},[256,32]);
     used[b]+=Number(!!rev)-Number(!!versions[at]);
     versions[at]=rev;writes++
    }
   }
   return writes
  }
  return {view:texture.createView({dimension:'2d-array'}),update}
 }
