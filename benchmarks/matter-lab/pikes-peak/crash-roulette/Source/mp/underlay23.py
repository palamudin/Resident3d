"""R23. Remove the buried core only for road tiles selected by this view."""
from pathlib import Path

def apply(s):
    def edit(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old))
        s=s.replace(old,new)
    add=Path(__file__).with_suffix('.js').read_text()
    edit(' const visibleTerrain21=[];',add+''' const covered23=new Uint8Array(211);
 packUnderlay23(env.meshes,spine);
 const visibleTerrain21=[];''')
    edit('  let terrainTris21=0,terrainFull21=0;', '''  let buriedTris23=0;
  let terrainTris21=0,terrainFull21=0;''')
    edit('   const deferGround=resident21&&!rearPass;', '''   const deferGround=resident21&&!rearPass;
   if(ownership23)covered23.fill(0);''')
    edit('   const groundJobs=deferGround?visibleTerrain21:null;', '''   const groundJobs=(deferGround||ownership23)?visibleTerrain21:null;''')
    edit('    if(a.cat===1&&Math.abs(a.start+48-car.s)<87&&','''    if(ownership23&&a.cat===1)covered23[(a.start+24)/96]=1;
    if(a.cat===1&&Math.abs(a.start+48-car.s)<87&&''')
    edit('    if(deferGround){groundJobs.push(a);continue}', '    if(groundJobs){groundJobs.push(a);continue}')
    edit("   if(isolate&&!deferGround){pass=resumeScene(pass,'cars');scene.use(pass)}",'''   // Mirrors keep their original ground-first order, after selection.
   if(ownership23&&!deferGround)emitGround23();
   if(isolate&&!deferGround){pass=resumeScene(pass,'cars');scene.use(pass)}''')
    edit('    for(const a of groundJobs){pass.drawIndexed(a.n,1,a.offset,a.base);drawCount++}', '''    emitGround23()
   }
   function emitGround23(){
    for(const a of groundJobs){
     const spans=ownership23&&a.buried23;
     let next=0;
     if(spans)for(let i=0;i<spans.length;i+=3){
      if(!covered23[spans[i]])continue;
      const start=spans[i+1],end=spans[i+2];
      if(next<start){pass.drawIndexed(start-next,1,a.offset+next,a.base);drawCount++}
      const count=(end-start)/3;
      buriedTris23+=count;terrainTris21-=count;
      next=end
     }
     if(next<a.n){pass.drawIndexed(a.n-next,1,a.offset+next,a.base);drawCount++}
    }''')
    return s
