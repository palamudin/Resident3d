"""R27. Specialize the scene, road and finish shaders without changing targets.

Both paths share the same entry points, bindings, depth tests and draw order.
The switch is per renderer, so a benchmark and a running game can alternate
pipelines without compiling new code or making a second copy of the textures.
"""
import json


def apply(s):
    start = s.index('const shader=') + len('const shader=')
    w, n = json.JSONDecoder().raw_decode(s[start:])

    def wg(old, new):
        nonlocal w
        assert w.count(old) == 1, (old, w.count(old))
        w = w.replace(old, new)

    def js(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    wg('override residentShading24:bool=false;',
       'override residentShading24:bool=false;\noverride shade27:bool=false;')

    # Fully obscured by the mountain. Every scene and vehicle shadow is a
    # multiplier of direct. Once coverage is zero no other vehicle can lower it.
    wg('if(dist>=.996||c.z<=0.||c.z>=1.){return direct;}',
       'if(outside25||(shade27&&direct==0.)){return direct;}')
    wg('if(plantKind25!=0u&&sky==0.){return 0.;}',
       'if((plantKind25!=0u||shade27)&&sky==0.){return 0.;}')

    # The auxiliary mineral read has no consumer on props, dry lane centres
    # or the unblended part of a rain-covered lane. Keep all rain substrate
    # and sediment reads, as clear water transmits the base and road paint.
    wg('if(!residentShading24||kind==0||(kind==1&&(zone.wx.x>.5||abs(v.a.x)>4.56))){',
       '''if((!residentShading24&&!shade27)||kind==0||
    (kind==1&&((zone.wx.x>.5&&(!shade27||zone.wx.x!=1.))||abs(v.a.x)>4.56))){''')
    wg('if(!residentShading24||C.apex.w<=.5){cloud=',
       'if((!residentShading24&&!shade27)||C.apex.w<=.5){cloud=')
    wg('cacheLight24=residentShading24&&!columns;',
       'cacheLight24=(residentShading24||shade27)&&!columns;')

    # Preserve normalization even where both rock masks are zero.
    wg('   let split=vec2f(noise(p.xz*.223',
       '''   var slopeCrack=vec2f(0.);
   if(!shade27||(stoneWeight>0.&&span<4.2)){
   let split=vec2f(noise(p.xz*.223''')
    wg('   let slopeCrack=(split-.5)*stoneWeight*(1.-smoothstep(1.4,4.2,span));',
       '''   slopeCrack=(split-.5)*stoneWeight*(1.-smoothstep(1.4,4.2,span));
   }''')
    wg('   if(minerals){\n    let deposit=noise(land',
       '''   if(minerals){
    // Zero stoneWeight implies both tree and slope are zero.
    // Thus granite, fan, soilRock and the density-gated plates all vanish.
    if(shade27&&stoneWeight==0.){n=normalize(n);}else{
    let deposit=noise(land''')
    wg('   let topo=highland(p.xz,1);',
       '''   }
   if(!shade27||(dist>196.&&v.a.x>9.&&slope<.86)){
   let topo=highland(p.xz,1);''')
    wg('   ao*=1.-.28*pine;', '   ao*=1.-.28*pine;\n   }')

    # Paint stripes and their worn edges share the same projected half-width.
    # Their support before filtering is [0.055,0.2365] or [3.972,4.164].
    # Preserve the edge value for the powder blend outside this block.
    wg('   let stripe=roadStrip(paintEdge-.107,.052,width);',
       '''   var edge=0.;
   if(!shade27||paintEdge<=.24+width||abs(paintEdge-4.07)<=.11+width){
   let stripe=roadStrip(paintEdge-.107,.052,width);''')
    wg('   let edge=roadStrip(paintEdge-4.037,.065,width);',
       '   edge=roadStrip(paintEdge-4.037,.065,width);')
    wg('   if(abs(s-3.)<.29||abs(s-19986.)<.39)',
       '   }\n   if(abs(s-3.)<.29||abs(s-19986.)<.39)')

    # The longitudinal kerf is at least abs(run)-radius minus <.046 m
    # for the two noise terms. Include the join half-width (<.026 m) and
    # the greater projected width. No road-space or screen-space LOD change.
    wg('    let saw=abs(off+.028*run*(handed-.5))-halfSpan;',
       '''    var fresh=0.;
    if(!shade27||(bedPatch.x>0.&&crosscut<=.09+.60*max(roadFoot.x,roadFoot.y))){
    let saw=abs(off+.028*run*(handed-.5))-halfSpan;''')
    wg('    let fresh=bedPatch.x*sealable*', '    fresh=bedPatch.x*sealable*')
    wg('    let cell=floor(r.y*.125);', '    }\n    let cell=floor(r.y*.125);')

    # Dry gravel without an impression still uses strain, wall and rock light.
    wg('   let clumps=noise(uv*vec2f(39.,16.));',
       '''   var clumps=0.;
   if(!shade27||cut>0.||raised>0.){clumps=noise(uv*vec2f(39.,16.));}''')
    # The complete cubic pressure profile, including both derivatives, is
    # multiplied by this attenuation. Reject before four texture gathers.
    key=' let attenuation=edgeWeight(q.x)*(1.-smoothstep(141.,164.,abs(q.y+roadOrigin()-C.extra.x)));'
    wg(key+'\n', '')
    wg('fn pressProfile(q:vec2f,foot:vec2f)->vec3f{',
       'fn pressProfile(q:vec2f,foot:vec2f)->vec3f{\n'+key+
       '\n if(shade27&&attenuation==0.){return vec3f(0.);}')
    wg('fn skinSample(x:f32,s:f32)->f32{',
       '''fn skinSample(x:f32,s:f32)->f32{
 if(shade27&&(abs(s-C.extra.x)>=164.||abs(x)>=5.95)){return 0.;}''')

    # Finish normally maps each pixel to one scene texel. If a future pass
    # changes that mapping, keep the independent uv-addressed reads.
    wg('fn resolveEdges(c:vec3f,uv:vec2f,px:vec2f)->vec3f{',
       'fn resolveEdges(c:vec3f,uv:vec2f,px:vec2f,frag:vec2i,dep:f32)->vec3f{')
    wg(' let z=edgeDepth(p);',
       ''' var z=viewScale()-dep;
 if(!shade27||any(p!=frag)){z=edgeDepth(p);}''')
    wg(' let dep=textureLoad(depth,vec2i(v.clip.xy),0);\n let center=linearDepth(dep);',
       ' let center=linearDepth(dep);')
    wg(' if(C.optics.y>.5){c=resolveEdges(c,uv,px);}else{',
       ''' let frag=vec2i(v.clip.xy);
 let dep=textureLoad(depth,frag,0);
 if(C.optics.y>.5){c=resolveEdges(c,uv,px,frag,dep);}else{''')
    wg('fn reflectedScene(c:vec3f,uv:vec2f,center:f32)->vec3f{',
       'fn reflectedScene(c:vec3f,uv:vec2f,center:f32,frag:vec2i,alpha:f32)->vec3f{')
    wg(' let tag=specCode(pixel);',
       ''' var tag=pack2x16float(vec2f(abs(alpha),0.));
 if(!shade27||any(pixel!=frag)){tag=specCode(pixel);}''')
    wg('c=reflectedScene(c,uv,center);', 'c=reflectedScene(c,uv,center,frag,tag);')
    # No AO depth reads after the distance fade has completely closed.
    wg('  if(C.apex.y>.5&&C.tune.x>.5){continue;}',
       '  if((C.apex.y>.5&&C.tune.x>.5)||(shade27&&center>=49.)){continue;}')
    # Each subsequent test is <=1 and its multiplier strictly decreases.
    wg('   hit=max(hit,test*(1.-.68*f));',
       '''   hit=max(hit,test*(1.-.68*f));
   if(shade27&&hit>=1.-.68*f){break;}''')

    s = s[:start] + json.dumps(w, ensure_ascii=False) + s[start+n:]
    # Compile separate variants once. No per-pixel flag, extra bind slots,
    # depth copies or duplicated render passes. R24 diagnostics keep their
    # original specializations, and the two history targets retain own groups.
    js(' const make=async(v,f,b,mode,ids,ribbon22=false,stage24=0,plantKind25=0)=>{',
       ''' let useShade27=false;
 const make=async(v,f,b,mode,ids,ribbon22=false,stage24=0,plantKind25=0,variant27=null)=>{
  if(variant27===null&&(stage24===1||f==='finish'||(v==='geo'&&f==='shade'))){
   const pair=await Promise.all([false,true].map(on=>make(v,f,b,mode,ids,ribbon22,stage24,plantKind25,on)));
   return {link(){pair[0].link();pair[1].link()},
    use(pass,stamp,peer){pair[+useShade27].use(pass,stamp,peer)}}
  }''')
    constants = 'plantKind25?{plantKind25}:stage24?{ribbonOnly22:1,residentShading24:1,probeStage24:stage24-1}:ribbon22?{ribbonOnly22:1}:undefined'
    js('constants:'+constants+',targets:shadowOnly?',
       'constants:variant27?{...constants27,shade27:1}:constants27,targets:shadowOnly?')
    js("  const pip=await d.createRenderPipelineAsync({label:v+'/'+f+(plantKind25?",
       "  const constants27="+constants+";\n  const pip=await d.createRenderPipelineAsync({label:v+'/'+f+(variant27?' · R27':'')+(plantKind25?")
    js('  views.begin(g.workers);', '  useShade27=g.shade27===1;\n  views.begin(g.workers);')
    js('  return {calls:drawCount+2,...views.report(),',
       '  return {calls:drawCount+2,...views.report(),shade27:+useShade27,')
    return s
