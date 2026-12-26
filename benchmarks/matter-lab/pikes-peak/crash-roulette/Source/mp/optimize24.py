"""R24 fragment work elimination. The same shader serves both timed paths."""
import json

def apply(s):
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    def edit(old,new):
        nonlocal w
        assert w.count(old)==1,(old,w.count(old))
        w=w.replace(old,new)
    edit('fn sampleColumns(at:', '''// R24 gates only contributions outside their original support.
override residentShading24:bool=false;
fn sampleColumns(at:''')
    # Grain has two independent uses. A smooth ice scar can retain speck at
    # distance, so keep it in that case even as detail reaches zero.
    edit('let speck=grainNoise(q,vec2i(0,158720))-.5;', '''var speck=0.;
if(!residentShading24||detail>0.||kind==2){speck=grainNoise(q,vec2i(0,158720))-.5;}
var pigment=.92*fine;
if(!residentShading24||detail>0.){''')
    edit('let pigment=.92*fine+detail*','pigment=.92*fine+detail*')
    edit('let scar=smoothstep(.659,.892,grainNoise(','''}
var scar=0.;
if(!residentShading24||((kind==1||kind==2)&&pack>.56)){
scar=smoothstep(.659,.892,grainNoise(''')
    edit('let stone=smoothstep(.065,.56,grain);','}\nlet stone=smoothstep(.065,.56,grain);')
    # Inside the dry ribbon no shoulder sample or weather cover reads m.
    edit('let m=textureSampleLevel(material,sm,fract(plane*.35),1,clamp(log2(max(.001,dist*.157)),0.,8.));', '''var m=vec4f(0.);
 if(!residentShading24||kind==0||(kind==1&&(zone.wx.x>.5||abs(v.a.x)>4.56))){
  m=textureSampleLevel(material,sm,fract(plane*.35),1,clamp(log2(max(.001,dist*.157)),0.,8.));
 }''')
    edit('let cloud=mix(.68,1.,smoothstep(.19,.61,noise(p.xz*.00104+C.eye.w*.0013)));', '''var cloud=1.;
 if(!residentShading24||C.apex.w<=.5){cloud=mix(.68,1.,smoothstep(.19,.61,noise(p.xz*.00104+C.eye.w*.0013)));}''')
    # Lane seal support <= .046 + .036 + .017 + .00864. Bounds for
    # hairlines and reseals include the pixel footprint and the .0007 m
    # minimum AA filter. In the worst case every grain noise is 0 or 1.
    edit('   let seal=abs(f+.072*(wide-.5)', '''   if(!residentShading24||side<.112){
   let seal=abs(f+.072*(wide-.5)''')
    edit('   let joint=roadJoint(uv,roadFoot,grain)*.63;', '   }\n   let joint=roadJoint(uv,roadFoot,grain)*.63;')
    edit('   let wander=(noise(vec2f(s*.23,sign(f)+8.1))-.5)*.29+.061*(patchTone-.5);', '''   var hairline=0.;
   let span24=.64*roadFoot.x+.09*roadFoot.y;
   let edge24=abs(side-2.85)<.34+span24;
   let seal24=side>1.-span24&&side<2.66+span24;
   if(!residentShading24||(detailFade>0.&&(edge24||seal24))){
   let wander=(noise(vec2f(s*.23,sign(f)+8.1))-.5)*.29+.061*(patchTone-.5);
   if(!residentShading24||edge24){''')
    edit('   let hairline=roadStrip(side-', '   hairline=roadStrip(side-')
    edit('   let fractureLine=side-1.353-', '''   }
   if(!residentShading24||seal24){
   let fractureLine=side-1.353-''')
    edit('   tar=max(tar,reseal*runout);','   tar=max(tar,reseal*runout);\n   }\n   }')
    edit('   let striae=noise(vec2f(f*15.7+', '''   if(!residentShading24||wear>0.){
   let striae=noise(vec2f(f*15.7+''')
    edit('   let back=mat2x2f(vec2f(.884,.468)', '   }\n   let back=mat2x2f(vec2f(.884,.468)')
    # Water and gravel features read bite beyond the dust range. Keep
    # those terms alive where they affect chips. Tarmac has no such read.
    edit('  if(projected<.015&&dist<14.&&zone.wx.x<1.5&&liveGrains<.999){','''  if(projected<.015&&dist<14.&&zone.wx.x<1.5&&liveGrains<.999&&
     (!residentShading24||g>.5||projected<.007)){''')
    edit('   let curve=ridgeGrain(localRoad,vec2f(391,-311),bite.xx*.38);','''   var curve=vec3f(0.);
   if(!residentShading24||projected<.0025){curve=ridgeGrain(localRoad,vec2f(391,-311),bite.xx*.38);}''')
    # Conservative attenuation, independent of the selected material and
    # whether the immutable material store is enabled.
    edit('    block=max(block,smoothstep(-.001,.0035+.018*t,obstruction));','''    block=max(block,smoothstep(-.001,.0035+.018*t,obstruction));
    if(residentShading24&&block>=1.){break;}''')
    edit('    if(stored&&1.-stone.r-t*rise<.0159){break;}','''    if((stored||residentShading24)&&1.-stone.r-t*rise<.0159){break;}
    if(residentShading24&&gritCast>=1.){break;}''')
    edit('if(minerals&&dist<26.&&(!stored||blendTaps>0.)){','if(minerals&&dist<26.&&((!stored&&!residentShading24)||blendTaps>0.)){')
    return s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]
