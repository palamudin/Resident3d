"""Reuse weather values within the road fragment, including live fronts.
Run after the wet-road port and optimize24, before diagnostic stages."""
import json

def apply(s):
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    def edit(old,new):
        nonlocal w
        assert w.count(old)==1,(old,w.count(old))
        w=w.replace(old,new)
    assert 'let wetCover' not in w and 'var freeWater=0.;' in w
    # Before invoking the 4x4 cubic interpolant, check the full stencil.
    # Testing the centre alone would incorrectly smooth the wall of a rut.
    edit(' let resolve=1.-smoothstep(.020,.085,max(foot.x,.60*foot.y));',''' if(residentShading24&&all(abs(lu)+abs(ru)+abs(ld)+abs(rd)==vec4f(0.))){return vec3f(0.);}
 let resolve=1.-smoothstep(.020,.085,max(foot.x,.60*foot.y));''')
    # Untouched material still needs all grain layers, including the
    # displacement derivatives. Remove only the pressure-dependent terms.
    edit(' let rimNoise=.007*b.x*wide+', ''' if(residentShading24&&all(press==vec3f(0.))){
  let grainNormal=(tooth+.003*b.yz*wide)*.46;
  return RutRelief(0.,vec2f(0.),0.,0.,0.,0.,vec3f(0.),fracture,grit,grainNormal,0.);
 }
 let rimNoise=.007*b.x*wide+''')
    # Ice crust uses fleck. Rain uses only the lower-frequency grit term,
    # and no ice row except the glazed one uses the analytic grain lobes.
    edit('  let fleck=mix(noise(plane*41.),.5,smoothstep(.009,.031,wetFoot))*detailFade;', '''  var fleck=0.;
  if(!residentShading24||(ice&&driving)){
   fleck=mix(noise(plane*41.),.5,smoothstep(.009,.031,wetFoot))*detailFade;
  }''')
    edit('   if(resolve>.001){\n    gritFX=', '''   if(resolve>.001&&(!residentShading24||!ice||zone.wx.y<.006)){
    gritFX=''')
    edit('    if(fineScale>.001){saltFX=', '    if(fineScale>.001&&(!residentShading24||zone.wx.x!=1.)){saltFX=')
    edit('    let wetTrace=skinSample(acrossRoad,station);','''    var wetTrace=0.;
    if(!residentShading24||ice){wetTrace=skinSample(acrossRoad,station);}''')
    edit('    let crystal=smoothstep(.87,.99,noise(plane*138.))','''    if(!residentShading24||(wetFoot<.009&&dist<8.)){
    let crystal=smoothstep(.87,.99,noise(plane*138.))''')
    edit('    sparkle+=crystal*pow(sat(dot(n,normalize(L-ray))),12.)*.34*(1.-smoothstep(2.,8.,dist));','''    sparkle+=crystal*pow(sat(dot(n,normalize(L-ray))),12.)*.34*(1.-smoothstep(2.,8.,dist));
    }''')
    # The wet-road solver and mud already replace both water terms.
    # The verge still uses them in the transition to ordinary terrain.
    edit('  let marbling=noise(plane*.49+.31*noise(plane*.078));','''  let inLane24=driving&&edgeWeight(acrossRoad)==1.;
  var marbling=0.;
  if(!residentShading24||!inLane24||zone.wx.x!=1.){marbling=noise(plane*.49+.31*noise(plane*.078));}''')
    edit('  let well=.61*marbling+.36*(1.-grains)+.18*noise(plane*2.8);','''  var well=0.;
  if(!residentShading24||!inLane24||(!mud&&zone.wx.x!=1.)){
   well=.61*marbling+.36*(1.-grains)+.18*noise(plane*2.8);
  }''')
    edit('    if(dist<39.){\n     let dx0=rainHeight', '''    if(dist<39.&&(!residentShading24||roadSpan<.18)){
     let dx0=rainHeight''')
    # No observable ring outside the radius or after its distance fade.
    edit(' let edge=len-.235*sqrt(age);',''' if(residentShading24&&len>=.25){return vec3f(0.);}
 let edge=len-.235*sqrt(age);''')
    edit('   let drops=rainNormal(p.xz,wetFoot,zone.wx)*(1.-smoothstep(6.,20.,dist));','''   var drops=vec3f(0.);
   if(!residentShading24||dist<20.){drops=rainNormal(p.xz,wetFoot,zone.wx)*(1.-smoothstep(6.,20.,dist));}''')
    # The wet reflection and diffuse GI query the same sky table except
    # if the Contact Bed changes the normal between them.
    edit(' if(zone.wx.x>.5&&(kind==1||kind==0)){', ''' var filmLight24=vec4f(0.);var cacheLight24=false;
 if(zone.wx.x>.5&&(kind==1||kind==0)){''')
    edit('   let skyAccess=tableLight(n).a;', '''   filmLight24=tableLight(n);
   cacheLight24=residentShading24&&!columns;
   let skyAccess=filmLight24.a;''')
    edit('  let incident=tableLight(n);\n  let access=sat(n.y*.5+.5);','''  var incident=filmLight24;
  if(!cacheLight24){incident=tableLight(n);}
  let access=sat(n.y*.5+.5);''')
    return s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]
