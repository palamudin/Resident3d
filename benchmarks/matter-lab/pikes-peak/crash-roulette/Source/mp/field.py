"""Projected compact supports with an analytic depth integral and a near particle layer."""
from pathlib import Path
import json

def apply(s):
    def src(ext):
        return Path(__file__).with_suffix(ext).read_text()
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a))
        s=s.replace(a,b)
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    s=s[:i]+json.dumps(w+'\n'+src('.wgsl'),ensure_ascii=False)+s[i+n:]
    edit('class Spray{',src('.js')+'\nclass Spray{')
    # Use a separate renderer. Keep the 3-D R16 storage out of a fresh
    # session until the first visible frame in legacy mode.
    i=s.index(' const cells=create((128*48*256')
    j=s.index(' bindings[58]={buffer:tyreBuffer};',i)
    s=s[:i]+''' bindings.push({buffer:kernels},null,null,null,null);
 let legacyActive=false;
 function legacyField(){
  if(legacyActive)return;
  const cells=create((128*48*256+16*12*64)*16,U.STORAGE);
  const cloud=d.createTexture({size:[128,48,256],dimension:'3d',format:'rgba16float',usage:T.TEXTURE_BINDING|T.STORAGE_BINDING});
  bindings[17]={buffer:cells};bindings[18]=bindings[19]=cloud.createView();
  clearWake.link();seedWake.link();lightWake.link();march.link();legacyActive=true
 }
'''+s[j:]
    edit('if(!ids.includes(48)&&!ids.includes(54))run.link();', 'if(!ids.includes(17)&&!ids.includes(48)&&!ids.includes(54))run.link();')
    edit(' const crowns=await makeCrownAtlas(d,code,bindings,small);',''' const projectedWake=await makeWakeField(d,code,bindings,create,tex);
 const crowns=await makeCrownAtlas(d,code,bindings,small);''')
    assert s.count('lightWake.link();changed=true')==3
    s=s.replace('lightWake.link();changed=true','if(legacyActive)lightWake.link();projectedWake.dirty();changed=true')
    edit('bounce.resize(w,h,post,post2);march.link()', 'bounce.resize(w,h,post,post2);if(legacyActive)march.link()')
    edit('  let airRect=null;\n  if(count){','''  prof?.mark('prepare');
  const fieldMode=g.wake!==0;
  let airRect=null,field=null;
  if(count&&fieldMode){
   field=projectedWake.prepare(frame,dust,car.presentPhase??1,Math.ceil(w/dustDiv),Math.ceil(h/dustDiv),near,
    !cam.lockedOrbit&&Math.abs(cam.orbit||0)<.68)
  }else if(count){''')
    edit('  frame[103]=airRect?count:0;', '  frame[103]=field?.sources||(airRect?count:0);')
    edit('if(airRect)q.writeBuffer(kernels,0,dust.field,0,count*8);',"""if(airRect)q.writeBuffer(kernels,0,dust.field,0,count*8);
  prof?.mark('wakePrep');""")
    edit("""  if(prof){prof.count('rivals',peers.filter(a=>a.main).length);prof.count('airPixels',airRect?airRect[2]*airRect[3]:0)}
  if(airRect){""", """  if(prof)prof.count('rivals',peers.filter(a=>a.main).length);
  if(field?.sources){
   drawCount+=projectedWake.render(enc,timing,Math.ceil(w/dustDiv),Math.ceil(h/dustDiv))
  }else if(airRect){
   legacyField();""")
    edit('  const finishPass=bounce.render(', "  prof?.mark('wakeEncode');\n  const finishPass=bounce.render(")
    edit('return {calls:drawCount+2,...views.report(),', '''return {calls:drawCount+2,...views.report(),
   wakeMode:+fieldMode,airPixels:field?.area??(airRect?airRect[2]*airRect[3]:0),
   wakeCulled:fieldMode?count-(field?.sources||0):undefined,
   wakeNearCount:fieldMode?(field?.close||0)*16:undefined,
   wakeFarCount:fieldMode?(field?.sources||0):undefined,
   wakeBoundsPx:fieldMode?field?.pixels||0:undefined,
   wakeTiles:fieldMode?field?.tiles||0:undefined,wakeArea:fieldMode?field?.area||0:undefined,
   ''')
    return s.replace(' / &nbsp; R16',' / &nbsp; R17')
