 // Offscreen diagnostics. Draw the very same indices against the same car
 // depth, without changing a single gameplay or scene uniform between draws.
 let lab24=null,frames24=null;
 function releaseLab24(){
  if(frames24)for(const s of frames24){s.rgb.destroy();s.z.destroy()}
  frames24=null
 }
 async function prepareLab24(){
  if(lab24)return;
  const module=d.createShaderModule({label:'Road occluder copy',code:`
 @group(0) @binding(0) var src:texture_depth_2d;
 @vertex fn plane(@builtin(vertex_index) id:u32)->@builtin(position) vec4f{
  let p=vec2f(f32((id<<1u)&2u),f32(id&2u));
  return vec4f(p*2.-1.,0.,1.);
 }
 override scale:u32=1u;
 @fragment fn z(@builtin(position) pixel:vec4f)->@builtin(frag_depth) f32{
  return textureLoad(src,vec2i(pixel.xy*f32(scale)),0);
 }`});
  const copy=scale=>d.createRenderPipelineAsync({label:'Road depth / '+scale,layout:'auto',
   vertex:{module,entryPoint:'plane'},fragment:{module,entryPoint:'z',targets:[],constants:{scale}},
   depthStencil:{format:'depth32float',depthCompare:'always',depthWriteEnabled:true}});
  const pair=i=>Promise.all(['shade','bedShade'].map(f=>make('fineRoad',f,null,'shade',ribbonIds24[f],true,i)));
  const [full,half,simple,material]=await Promise.all([copy(1),copy(2),pair(2),pair(3)]);
  lab24={copy:[full,half],pairs:[simple,material,[road24,bed24],[fine,bedFace]]}
 }
 function relinkLab24(){
  if(lab24)for(let i=0;i<2;i++)for(const a of lab24.pairs[i])a.link()
 }
 function targets24(w,h){
  if(frames24&&frames24[0].source===depth)return frames24;
  releaseLab24();
  frames24=lab24.copy.map((copy,i)=>{
   const x=Math.max(1,w>>i),y=Math.max(1,h>>i);
   const rgb=tex(x,y,'rgba16float'),z=tex(x,y,'depth32float');
   return {source:depth,rgb,z,colorView:rgb.createView(),depthView:z.createView(),copy,
    group:d.createBindGroup({layout:copy.getBindGroupLayout(0),entries:[{binding:0,resource:depth.createView()}]})}
  });
  return frames24
 }
 function replay24(pass,commands,pair){
  pass.setIndexBuffer(fineIndex,'uint32');
  let stage=-1;
  for(let i=0;i<commands.length;i+=6){
   const next=commands[i];
   if(stage!==next){pair[next].use(pass);stage=next}
   pass.drawIndexed(commands[i+1],commands[i+2],commands[i+3],commands[i+4],commands[i+5])
  }
 }
 // Variant order rotates and reverses to distribute warm-cache effects.
 const variants24=[
  ['labMesh',0,0],['labMeshHalf',1,0],['labMaterial',0,1],['labMaterialHalf',1,1],
  ['labFull',0,2],['labFullHalf',1,2],['labOpen',0,2],['labRef',0,3]];
 function runLab24(enc,timing,commands,w,h,index){
  const targets=targets24(w,h),n=variants24.length;
  for(let j=0;j<n;j++){
   const i=(index+(index&n?n-j:j))%n;
   const [key,scale,mode]=variants24[i],s=targets[scale];
   // Depth setup is never part of the measured draw. At half size use
   // one native car-depth sample per 2x2. Full-size copies are exact.
   const setup=enc.beginRenderPass({label:'Pixel lab / occluders',colorAttachments:[],
    depthStencilAttachment:{view:s.depthView,depthLoadOp:'clear',depthClearValue:1,depthStoreOp:'store'}});
   if(key!=='labOpen'){
    setup.setPipeline(s.copy);setup.setBindGroup(0,s.group);setup.draw(3)
   }
   setup.end();
   const p=enc.beginRenderPass({label:'Pixel lab / '+key,timestampWrites:timing.stamp(key),
    colorAttachments:[{view:s.colorView,loadOp:'clear',clearValue:[0,0,0,0],storeOp:'store'}],
    depthStencilAttachment:{view:s.depthView,depthLoadOp:'load',depthStoreOp:'store'}});
   replay24(p,commands,lab24.pairs[mode]);p.end()
  }
 }
