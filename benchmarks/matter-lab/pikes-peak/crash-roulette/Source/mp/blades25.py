"""Grass drawing specialization. Neither the index stream nor the population changes."""
import json


def once(text, old, new, count=1):
    assert text.count(old) == count, (old, text.count(old))
    return text.replace(old, new)


def specialize(w):
    start=w.index('struct GrassV{')
    end=w.index('fn vinylAge()',start)
    g=w[start:end]
    # Both material classes use this exact visibility rule. A zero tap can
    # only terminate early after blending the edge of the cascade.
    helpers="""// 0 = original program, 1 = grass, 2 = flowers, shrubs and saplings.
override plantKind25:u32=0u;
// Wind needs the covering at the root but never the rim, detail or echo.
// Keep the same radius and inclusion test on a pair of crossing fronts.
fn plantWeather25(p:vec3f)->f32{
 if(plantKind25==0u){return frontAt(p,false).wx.y;}
 if(C.waveA.w<=0.||ringDistance(p,C.waveA)>=0.){return C.wx.y;}
 if(C.waveB.w<=0.||ringDistance(p,C.waveB)>=0.){return C.beforeA.y;}
 return C.beforeB.y;
}
"""
    g=once(g,'frontAt(p,false).wx.y','plantWeather25(p)')
    g=once(g,'frontAt(base,false).wx.y','plantWeather25(base)')
    # The smoothstep outside the vehicle wake is exactly 1. Avoid the
    # normalisation and speed response there. Do not change the gust.
    g=once(g,'''  let slip=1.-smoothstep(2.,22.,dsq);
  let outward=wake.xz*inverseSqrt(dsq+.1);''','''  var wakeWind=vec2f(0.);
  if(plantKind25==0u||dsq<22.){
   let slip=1.-smoothstep(2.,22.,dsq);
   let outward=wake.xz*inverseSqrt(dsq+.1);
   wakeWind=outward*(slip*smoothstep(3.,25.,abs(C.extra.y))*.89);
  }''')
    g=once(g,'''     outward*(slip*smoothstep(3.,25.,abs(C.extra.y))*.89);''','''     wakeWind;''')
    # Span, dry fraction and seed remain continuously interpolated.
    # All seven vertices of a real blade have positive traits.w, all
    # flower and shrub vertices have zero. This is fixed per pipeline.
    g=once(g,' let blade=select(0.,1.,v.traits.w>0.);',''' let blade=select(select(0.,1.,v.traits.w>0.),select(0.,1.,plantKind25==1u),plantKind25!=0u);''')
    # Derivatives always execute in uniform control flow. At subpixel
    # widths both the pigment ridge and thickness correction vanish.
    g=once(g,''' let rim=abs(v.traits.z);
 let vein=1.-smoothstep(.015,.16,rim);
 let edge=smoothstep(.69,1.,rim);
 let fine=skin*blade;
 let ridge=fine*(.095*vein+.083*edge+.033*cos(17.*rim)*skin);''',''' let fine=skin*blade;
 var vein=0.;var edge=0.;var ridge=0.;
 if(plantKind25==0u||(plantKind25==1u&&fine>0.)){
  let rim=abs(v.traits.z);
  vein=1.-smoothstep(.015,.16,rim);
  edge=smoothstep(.69,1.,rim);
  ridge=fine*(.095*vein+.083*edge+.033*cos(17.*rim)*skin);
 }''')
    # Refracted light and specular response both need the original normal.
    # If the reflected ray misses the solar hemisphere gloss is exactly 0.
    g=once(g,'  let coat=v.traits.w*(1.-dry);','''  let mirror25=sat(dot(reflect(d,n),sun));
  if(plantKind25==0u||mirror25>0.){
  let coat=v.traits.w*(1.-dry);''')
    g=once(g,'let gloss=pow(sat(dot(reflect(d,n),sun)),','let gloss=pow(mirror25,')
    g=once(g,' let straw=vec3f(.274,.188,.092)*',''' }
 if(plantKind25==0u||(plantKind25==1u&&upland>0.)){
 let straw=vec3f(.274,.188,.092)*''')
    g=once(g,' c=treeSkin(c,v.pos,height*.54+.38,height,vis);',''' }
 if(plantKind25==0u||C.waveA.w>0.||C.wx.w!=0.){
  c=treeSkin(c,v.pos,height*.54+.38,height,vis);
 }else if(C.wx.x>=.5){
  c*=1.-.13*C.wx.z;
 }''')
    w=w[:start]+helpers+g+w[end:]
    # Preserve the complete static, local vehicle and convoy shadow taps.
    # Only the 1-sample vegetation programs specialize the uniform branch.
    before=w.index('fn sunVisibility(')
    end=w.index('fn light(',before)
    sh=w[before:end]
    sh=once(sh," let direct=cloudVisibility(p)*ridgeLight(p);", """ var direct=1.;
 let outside25=dist>=.996||c.z<=0.||c.z>=1.;
 if(plantKind25==0u||outside25){direct=cloudVisibility(p)*ridgeLight(p);}""")
    sh=once(sh,' if(C.grid.y>.5){',''' if(plantKind25!=0u){
  if(sky==0.){return 0.;}
  direct=cloudVisibility(p)*ridgeLight(p);
 }
 if(C.grid.y>.5){''')
    sh=once(sh,"    sky=min(sky,mix(car,1.,smoothstep(.89,.98,cover)));",
    """    sky=min(sky,mix(car,1.,smoothstep(.89,.98,cover)));
    if(plantKind25!=0u&&sky==0.){return 0.;}""")
    return w[:before]+sh+w[end:]


def apply(s):
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    s=s[:i]+json.dumps(specialize(w),ensure_ascii=False)+s[i+n:]
    s=once(s,'const make=async(v,f,b,mode,ids,ribbon22=false,stage24=0)=>{',
           'const make=async(v,f,b,mode,ids,ribbon22=false,stage24=0,plantKind25=0)=>{')
    s=once(s,"label:v+'/'+f+(stage24?","label:v+'/'+f+(plantKind25?' · R25':stage24?")
    s=once(s,"entryPoint:v,buffers:v==='cabinVS'?", "entryPoint:v,constants:plantKind25?{plantKind25}:undefined,buffers:v==='cabinVS'?")
    s=once(s,"entryPoint:f,constants:stage24?", "entryPoint:f,constants:plantKind25?{plantKind25}:stage24?")
    s=once(s,' const ribbonIds24={};',''' const plantPair25=async(kind,v,f,b,mode,ids)=>{
  const [reference,fast]=await Promise.all([make(v,f,b,mode,ids),make(v,f,b,mode,ids,false,0,kind)]);
  return {link(){reference.link();fast.link()},use(pass,on){(on?fast:reference).use(pass)}}
 };
 const ribbonIds24={};''')
    s=once(s,"make('botanyVS','grassFS',", "plantPair25(2,'botanyVS','grassFS',")
    s=once(s,"make('grassVS','grassFS',", "plantPair25(1,'grassVS','grassFS',")
    s=once(s,"grass.use(pass);pass.setVertexBuffer(0,blade);","grass.use(pass,g.grass25!==0);pass.setVertexBuffer(0,blade);")
    s=once(s,"groundCover.use(pass);pass.setVertexBuffer(0,botany);","groundCover.use(pass,g.grass25!==0);pass.setVertexBuffer(0,botany);")
    return s
