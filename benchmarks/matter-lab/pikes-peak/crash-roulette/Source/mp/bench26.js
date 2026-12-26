 const plans26=[
  ['visibility26','Visibility','R25 → R26. Reuse road vertices and remove offscreen blades. Water, soil cache and Contact Bed settings stay fixed.'],
  ['soil26','Ground cache','Ground cache off → on. Same R25 draw shaders and resident roots. Both R26 visibility changes stay off.'],
  ['road26','Road vertex reuse','Rows → short strips. Reuse nearby vertices with exactly the same triangles. Grass stays on R25.'],
  ['guard26','Contact Bed depth','Depth guard off → on. Both runs enable Contact Bed. The test copies opaque depth and checks hidden road samples.'],
  ['grass26','Blade culling','Blade culling off → on. The same grass roots grow in both versions. Only fully offscreen blades are eligible.'],
  ['scene26','Unsplit visibility','R25 → R26 with the normal scene pass. Measures total GPU time without material timing boundaries.']
 ];
 function config26(id,on){
  const combined=id==='visibility26'||id==='scene26';
  return {road26:combined||id==='road26'?on:0,grass26:combined||id==='grass26'?on:0,
    guard26:id==='guard26'?on:0,soil25:id==='soil26'?on:1}
 }
 function show26(rows){
  const v=rows.map(r=>r.field25),id=rows[0].settings.variant26,m=v[0].matched;
  let s='<h3>'+rows[0].name+' · R26</h3>';
  if(!m)return s+'<p>Finish all four runs at one resolution to compare matching views.</p>';
  s+='<p>'+m.ticks+' matching views · '+m.gpuN+' complete GPU samples. Negative changes mean less time. Runs 1 and 4 are the reference.</p>';
  const fields=[['spanMs','GPU frame span']];
  if(rows[0].split){
   fields.push(['totalMs','Grass total'],['bladesMs','Blades and flowers'],['meadowMs','Grass selection'],
    ['roadMs','Road total'],['fineMs','Near road'],['columnsMs','Contact Bed'],['terrainMs','Terrain']);
   if(id==='guard26')fields.push(['copyMs','Depth copy · live bed'],['bedMs','Bed + copy · live bed'])
  }
  if(m.gpuN){
   s+=table(['Matched GPU · ms','Reference','Candidate','Δ mean','2 − 1','3 − 4'],fields.map(([k,label])=>{
    const x=v.map(r=>r.matched[k]);
    if(!x.every(Number.isFinite))return [label,'—','—','—','—','—'];
    const [a,b,c,d]=x;
    return [label,...[(a+d)*.5,(b+c)*.5,(b+c-a-d)*.5,b-a,c-d].map(t=>fmt(t,4))]
   }));
   if(id==='guard26')s+='<p>Live bed rows use '+m.bedN+' views with active Contact Bed. Road total includes the depth copy across all matched views. Compare the frame span to include pass transitions.</p>'
  }else s+='<p>No matched GPU queries. Compare pacing and workload only.</p>';
  const ratio=(a,b)=>b?fmt(100*a/b,2)+'%':'—';
  return s+table(['Run','FPS','CPU P95','GPU P95','Skipped','Grouped tris','Blade samples','Culled','Soil hits','Depth copies'],
   rows.map((r,i)=>{
    const f=v[i];
    return [r.id+' · '+r.value,fmt(r.fps,1),fmt(r.cpu.p95),fmt(r.gpu.p95),r.skipped,ratio(f.grouped,f.tris),f.bladeSamples,
      ratio(f.culled,f.drawn+f.culled),ratio(f.hits,f.hits+f.fills),f.guarded]
   }))+'<p>Grouped tris counts near-road triangles submitted in short strips. Culled and soil hits use sparse GPU samples counted once. The camera and road workload must match across all four runs.</p>'
 }
