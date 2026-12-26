 const probes24={labMesh:'Mesh',labMeshHalf:'Mesh ½',labMaterial:'Material',labMaterialHalf:'Material ½',labFull:'Full',labFullHalf:'Full ½',labOpen:'Full · no cars in depth',labRef:'R23 full'};
 function stats24(list){
  const keys=Object.keys(probes24);
  const shots=list.filter(r=>r.labCount24>0);
  const samples=shots.filter(r=>keys.every(k=>Number.isFinite(r.gpu?.[k])));
  function measure(rows){
   const result={n:rows.length};
   for(const k of keys)result[k]=summary(rows.map(r=>r.gpu[k]));
   for(const [key,l,r] of [
    ['materialExtra','labMaterial','labMesh'],['finishExtra','labFull','labMaterial'],
    ['resolution','labFull','labFullHalf'],['carDepth','labOpen','labFull'],['candidate','labFull','labRef']
   ])result[key]=summary(rows.map(row=>row.gpu[l]-row.gpu[r]));
   return result
  }
  return {attempted:shots.length,all:measure(samples),
   surfaces:surfaces.map((surface,i)=>({surface,...measure(samples.filter(r=>r.surface===i))})),
   orders:Array.from({length:16},(_,i)=>samples.filter(r=>r.labOrder24===i).length),
   sample:samples.map(r=>[r.i,Math.round(r.time*120)-180,r.surface,r.camera,r.driver,r.labOrder24,r.roadTris21,r.labCount24,...keys.map(k=>r.gpu[k])]),
   columns:['frame','tick','surface','camera','driver','order','triangles','draws',...keys]}
 }
 function showLab24(a){
  const report=a.pixels24,q=report.all;
  let s='<h3>Road pixel lab · '+q.n+' / '+report.attempted+' matched samples</h3>'+
   '<p>Every sampled frame adds eight offscreen draws of the same road. FPS, CPU and overall GPU time include that diagnostic load. Use Shading · R23 vs R24 for gameplay costs.</p>';
  if(!q.n)return s+'<p>No complete GPU samples. Check WebGPU timestamps and run the test again.</p>';
  s+=table(['Pass','Mean ms','Median','P95','Max'],Object.entries(probes24).map(([key,title])=>[title,...['mean','p50','p95','max'].map(k=>fmt(q[key][k],3))]));
  const half=a.size.map(x=>Math.max(1,x>>1)).join(' × ');
  s+='<p>Native '+a.size.join(' × ')+' · ½ '+half+'. Mesh keeps the vertex shader and rasterization with simple colour and mesh depth. Material keeps the surface, normals, weather and column depth. Full includes lighting and fog. Half size changes derivatives and samples the same car depth at half resolution. The main view stays native.</p>';
  s+=table(['Surface','N','Mesh','Material','Full','Full ½','No cars','R23','R24 − R23'],[...report.surfaces,{surface:'All',...q}].map(z=>[z.surface,z.n,...['labMesh','labMaterial','labFull','labFullHalf','labOpen','labRef','candidate'].map(k=>fmt(z[k].mean,3))]));
  return s+'<p>Mean paired differences in ms. Material − mesh '+fmt(q.materialExtra.mean,3)+' · Full − material '+fmt(q.finishExtra.mean,3)+' · Full − half '+fmt(q.resolution.mean,3)+' · Without car depth − full '+fmt(q.carDepth.mean,3)+'. These are controlled differences. Compiler pruning, cache and depth behaviour can change across variants.</p>'
 }
