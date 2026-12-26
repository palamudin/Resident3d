 // Each bake has a private uniform. Queue writes to one shared buffer before
 // submit would otherwise make all six passes see the last atmosphere.
 const skyJobs=climate.amounts.map((_,i)=>{
  const buffer=create(uniformBytes,U.UNIFORM);
  const group=d.createBindGroup({layout:bake.pip.getBindGroupLayout(0),
    entries:[0,1,2,10,11].map(binding=>({binding,resource:binding?bindings[binding]:{buffer}}))});
  return {buffer,group,data:new Float32Array(frame.length)}
 });
 let skyGeneration=0;
 function primeSky(enc,timing,light,level){
  if(epoch===light)return 0;
  const values=climate.lights[light];
  for(let i=0;i<skyJobs.length;i++){
   const {group,buffer,data}=skyJobs[i];
   data.set(values[i],48);data.set(skySize,106);
   data[146]=[40,88,112,144][level];data[147]=[31,48,68,88][level];
   q.writeBuffer(buffer,0,data);
   const target=sky.createView({dimension:'2d',baseArrayLayer:i,arrayLayerCount:1});
   const pass=enc.beginRenderPass({label:'Weather sky '+i,timestampWrites:timing?.stamp('sky'),
    colorAttachments:[{view:target,loadOp:'clear',storeOp:'store',clearValue:[0,0,0,0]}]});
   pass.setPipeline(bake.pip);pass.setBindGroup(0,group);pass.draw(3);pass.end()
  }
  epoch=light;skyGeneration++;
  return skyJobs.length
 }
 async function prepareWeather(cam){
  const g=cam.graphics||baseQuality;
  configure(g,packedGrid);
  if(epoch===cam.light)return;
  const enc=d.createCommandEncoder({label:'Prepare all weather at this sun angle'});
  primeSky(enc,null,cam.light,g.sky);
  q.submit([enc.finish()]);await q.onSubmittedWorkDone()
 }
