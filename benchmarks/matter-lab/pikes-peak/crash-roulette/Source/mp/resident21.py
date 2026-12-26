"""R21. Prepared road geometry, live detail and front-to-back opaque drawing."""
from pathlib import Path
import json

def apply(s):
    def once(src, a, b, n=1):
        assert src.count(a)==n,(a,src.count(a))
        return src.replace(a,b)
    def js(a,b,n=1):
        nonlocal s
        s=once(s,a,b,n)
    i=s.index("const shader=")+len("const shader=")
    w,n=json.JSONDecoder().raw_decode(s[i:])
    def shader(a,b):
        nonlocal w
        w=once(w,a,b)
    shader("1.07-.11*C.quality.y","1.07-.11*select(C.quality.y,-1.-C.quality.y,useResident21())")
    shader("fn profileRow(",Path(__file__).with_suffix('.wgsl').read_text()+"\nfn profileRow(")
    shader(" let a=spine[tile+j/12u];", """ if(useResident21()){return ribbonVertex21(i,tile,x,s,j);}
 let a=spine[tile+j/12u];""")
    p=w.index(' let a=profileRow(k-1u,g);')
    q=w.index(' let w=pressBasis(t);',p)
    w=w[:p]+""" var h:vec4f;var m:vec4f;
 if(useResident21()){
  let bundle=spine[262600u+k];
  h=mix(bundle.pos,bundle.x,g);m=bundle.n;
 }else{
"""+w[p:q].replace('let h=','h=').replace('let m=','m=')+' }\n'+w[q:]
    shader('  let height=tread(f,s)*g;', '''  var height=0.;
  if(!useResident21()||g>0.){height=tread(f,s)*g;}''')
    shader('  columnStamp=stamp;let lip=(tread(f+.065,s)-tread(f-.065,s))*g;', '''  columnStamp=stamp;
  var lip=0.;
  if(!useResident21()||(g>0.&&near<1.)){lip=(tread(f+.065,s)-tread(f-.065,s))*g;}''')
    shader('  let bed=roadLayer(uv,g);','''  var bed=vec4f(0.);
  if(!useResident21()||near>0.){bed=roadLayer(uv,g);}''')
    for prefix,var,cond,init in [('   ','fines','projected<.055','vec3f(0.)'),('   ','crumbs','projected<.018','vec3f(0.)'),('    ','pores','projected<.027','0.')]:
        a=prefix+'let '+var+'=clodField('
        start=w.index(a);end=w.index('\n',start)
        line=w[start:end]
        shader(line,prefix+'var '+var+'='+init+';\n'+prefix+'if(!useResident21()||'+cond+'){'+line[len(prefix)+4:]+'}')
    s=s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]
    js('create(spine.byteLength,U.STORAGE,spine)','create(spine.byteLength*14,U.STORAGE,spine)')
    js(' const storeReady=(async()=>{',''' bindings[77]=bindings[15];
 const storeReady=(async()=>{''')
    js("const [bake,map]=await Promise.all([","const [bake,map,ribbon]=await Promise.all([")
    js("kernel('buildFrames',[76])","kernel('buildFrames',[76]),kernel('prepareRibbon21',[77])")
    js("  map(pass,5760);","  ribbon(pass,3788);map(pass,5760);")
    js("  const roadCache=g.roadCache===0?0:1;",'''  const resident21=g.resident21!==0&&g.roadCache==null;
  if(resident21)frame[141]=-1-frame[141];
  const roadCache=g.roadCache===0?0:1;''')
    js('g.meadow||0,+!!g.resident);','g.meadow||0,+!!g.resident,resident21);')
    # Preserve render ordering for blended livery particles. Opaque draws
    # share one pass outside Detailed mode, including the original depth.
    js('  const split=!!(prof?.split&&timing);','''  const split=!!(prof?.split&&timing);
  // A peel in the mirror or on another side of the hill cannot affect this view.
  const earlyTerrain21=resident21&&!(cam.roulette&&cam.roulette.skinFX!==false&&((liveVinyl&&!rigCam.inCar)||peers.some(a=>a.peel&&a.main)));
  let terrainTris21=0,terrainFull21=0;
  // Only static ground. Test the existing box against exactly the four
  // side planes of worldClip. Keep a guard for f32 raster edge roundoff.
  function outsideGround21(b,m){
   const x=b[0]-m[32],y=b[1]-m[33],z=b[2]-m[34];
   const u=b[3]+.25,v=b[4]+.25,w=b[5]+.25;
   for(let j=0;j<4;j++){
    const k=j>>1,s=1-2*(j&1);
    const a=m[3]+s*m[k],c=m[7]+s*m[4+k],d=m[11]+s*m[8+k];
    if(a*x+c*y+d*z+Math.abs(a)*u+Math.abs(c)*v+Math.abs(d)*w<0)return true
   }
   return false
  }''')
    js("  function drawSet(pass){","""  function drawSet(pass){
   const deferGround=resident21&&!rearPass;
   const groundJobs=deferGround?visibleTerrain21:null;
   if(groundJobs)groundJobs.length=0;""")
    js(" const terrain=combine(env.meshes,true)"," const visibleTerrain21=[];\n const terrain=combine(env.meshes,true)")
    js("    pass.drawIndexed(a.n,1,a.offset,a.base);drawCount++\n   }\n   if(isolate){pass=resumeScene(pass,'cars');scene.use(pass)}","""    if(a.cat===0){
     terrainFull21+=a.n/3;
     if(resident21&&outsideGround21(a.box,rearPass?rearFrame:frame))continue;
     terrainTris21+=a.n/3
    }
    if(deferGround){groundJobs.push(a);continue}
    pass.drawIndexed(a.n,1,a.offset,a.base);drawCount++
   }
   if(isolate&&!deferGround){pass=resumeScene(pass,'cars');scene.use(pass)}""")
    js("split?'terrain':'scene'","split?(resident21?'cars':'terrain'):'scene'")
    # Draw the ground behind opaque cars before any visible fire sprites.
    # With no active peel the detailed road can also occlude the ground.
    js("   if(cam.roulette&&cam.roulette.skinFX!==false){", """   function submitGround21(){
    if(isolate)pass=resumeScene(pass,'terrain');
    scene.use(pass);
    pass.setVertexBuffer(0,terrain.buf);pass.setIndexBuffer(terrain.ind,'uint32');
    for(const a of groundJobs){pass.drawIndexed(a.n,1,a.offset,a.base);drawCount++}
   }
   if(deferGround&&!earlyTerrain21)submitGround21();
   if(cam.roulette&&cam.roulette.skinFX!==false){""")
    js("   if(isolate)pass=resumeScene(pass,'chips');","""   if(deferGround&&earlyTerrain21)submitGround21();
   if(isolate)pass=resumeScene(pass,'chips');""")
    js('   roadCache,weatherRow,skyLayer:frame[146],','''   resident21:+resident21,earlyTerrain21:+earlyTerrain21,terrainTris21,terrainFull21,roadTris21,roadFull21,grassBlocks21,grassFull21,
   roadCache,weatherRow,skyLayer:frame[146],''')
    js("book={build:'R20',","book={build:'R21',")
    js(" / &nbsp; R20<"," / &nbsp; R21<",2)
    return s
