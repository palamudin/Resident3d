 // Once per device. Neither the material texels nor their lattice depend
 // on pressure, race time, camera, weather or the graphics preset.
 const maxima=d.createTexture({label:'Road height bounds',size:[1024,1024,2],mipLevelCount:11,
  format:'rgba8unorm',usage:T.TEXTURE_BINDING|T.STORAGE_BINDING});
 bindings[73]=maxima.createView({dimension:'2d-array'});
 bindings[75]=bindings[76]={buffer:create(20*18432*16,U.STORAGE)};
 const storeReady=(async()=>{
  const [bake,map]=await Promise.all([
   d.createComputePipelineAsync({layout:'auto',label:'Immutable road heights',compute:{module:code,entryPoint:'buildCeilings'}}),
   kernel('buildFrames',[76])
  ]);
  const enc=d.createCommandEncoder({label:'Prepare road materials'});
  const pass=enc.beginComputePass({label:'Road material levels'});
  map(pass,5760);
  pass.setPipeline(bake);
  for(let j=0;j<=10;j++){
   const view=maxima.createView({dimension:'2d-array',baseMipLevel:j,mipLevelCount:1});
   const group=d.createBindGroup({layout:bake.getBindGroupLayout(0),
    entries:[{binding:4,resource:bindings[4]},{binding:74,resource:view}]});
   const k=Math.max(1,64>>j);
   pass.setBindGroup(0,group);pass.dispatchWorkgroups(k,k,2)
  }
  pass.end();q.submit([enc.finish()])
 })();
