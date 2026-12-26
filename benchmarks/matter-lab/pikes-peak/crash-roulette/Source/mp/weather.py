"""Prepare solar windows, pressure banks and switch diagnostics for WebGPU."""
from pathlib import Path
import json

def apply(s):
    def source(name):
        return Path(__file__).with_name(name).read_text()
    def once(text,a,b):
        assert text.count(a)==1,(a,text.count(a))
        return text.replace(a,b)
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    def shader(a,b):
        nonlocal w
        w=once(w,a,b)
    shader('var dome:texture_2d<f32>;', 'var dome:texture_2d_array<f32>;')
    for uv in ['uv','domeUV(d,false)','domeUV(incident,true)','domeUV(cloudColumn(C.eye.xyz,d),true)']:
        assert w.count('textureSampleLevel(dome,sm,'+uv+',0.)')==(2 if uv=='domeUV(d,false)' else 1)
        w=w.replace('textureSampleLevel(dome,sm,'+uv+',0.)','weatherSky('+uv+')')
    shader('vec2f(u,(k+.5)/C.info.w),0.);','vec2f(u,(k+.5)/C.info.w),0,0.);')
    shader('fn cloudColumn(',source('weather.wgsl')+'fn cloudColumn(')
    shader('var roadSkin:texture_2d<f32>;','var roadSkin:texture_2d_array<f32>;\nvar<private> pressureLayer:i32;')
    shader('textureSampleLevel(roadSkin,sm,uv,0.)','textureSampleLevel(roadSkin,sm,uv,pressureLayer,0.)')
    shader('textureGather(0,roadSkin,sm,uv)','textureGather(0,roadSkin,sm,uv,pressureLayer)')
    shader('if(C.wx.x<.5){return vec3f(0.,0.,contact*intact);}', 'if(pressureLayer<2){return vec3f(0.,0.,contact*intact);}')
    w=w[:w.index('fn skinLift(')]+source('pressurebank.wgsl')+w[w.index('fn coveRand('):]
    shader('let zone=frontAt(p,true);let g=zone.g;', '''let zone=frontAt(p,true);let g=zone.g;
 pressureLayer=select(i32(C.detail.w),weatherBank(zone.wx,g),zone.band>0.);''')
    shader('return motion*h*(.009+.005*C.wx.y)*(1.-.44*C.wx.w);','let wx=frontAt(root,false).wx;\n return motion*h*(.009+.005*wx.y)*(1.-.44*wx.w);')
    shader('(.17+.05*C.wx.y)*wind','(.17+.05*frontAt(p,false).wx.y)*wind')
    shader('(.135+.04*C.wx.y)*gust','(.135+.04*frontAt(base,false).wx.y)*gust')
    shader('var color=gradeLight(select(v.tint,v.tint*vec3f(.47,.33,.24),C.wx.x==4.),n,occlusion,vis);\n let wet=C.wx.z*(1.-sat(C.wx.w));',
           '''let localWX=frontAt(v.p,false).wx;
 var color=gradeLight(select(v.tint,v.tint*vec3f(.47,.33,.24),localWX.x==4.),n,occlusion,vis);
 let wet=localWX.z*(1.-sat(localWX.w));''')
    s=s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]
    def js(a,b):
        nonlocal s
        s=once(s,a,b)
    i=s.index(' function makeGPU(d,q){',s.index('const coating='))
    j=s.index('  swap(snapshot){',i)
    s=s[:i]+source('pressurebank.js')+' return {conditions,\n'+s[j:]
    js('if(cold)bedMemory.finish(d,rev,neutral);\n  }','if(cold)bedMemory.finish(d,rev,neutral);\n  }\n  d.changed=revision')
    js('p.rev=++revision;\n   if(!live)', 'p.rev=p.bank.changed=++revision;\n   if(!live)')
    js('page.bytes.set(bytes,(k&3)*2048);page.rev=++revision;', 'page.bytes.set(bytes,(k&3)*2048);page.rev=++revision;bank.changed=revision;')
    js('map.clear();serial++},\n  name:g=>','map.clear();map.changed=++revision;serial++},\n  name:g=>')
    js('async function makeRenderer(',source('weather.js')+'\nasync function makeRenderer(')
    js(" let shadow=tex(shadowSide,shadowSide,'depth32float'),skySize=", """ const climate=weatherTable(coating.conditions,peakSuns);
 const skyTexture=size=>d.createTexture({label:'Atmosphere · weather states',size:[...size,climate.amounts.length],
   format:'rgba16float',usage:T.RENDER_ATTACHMENT|T.TEXTURE_BINDING});
 let shadow=tex(shadowSide,shadowSide,'depth32float'),skySize=""")
    assert s.count("sky=tex(...skySize,'rgba16float')")==2
    s=s.replace("sky=tex(...skySize,'rgba16float')","sky=skyTexture(skySize)")
    js(' function writeTracks(){',source('skybank.js')+' function writeTracks(){')
    js('let L=Vnorm(peakSuns[cam.light]),warm=cam.light===1;', 'const L=Vnorm(peakSuns[cam.light]);')
    js('''...L,warm?.734:.759, .295,.395,.545,.11,...(warm?[1.56,.784,.38]:[1.35,1.134,.898]),time,
   .16,9,cam.light===2?.79:1,steeringRotation(car),''','''...climate.lights[cam.light][0],steeringRotation(car),''')
    js('  skin.update(frame,gravel,car.s);','  const pressureWrites=skin.update(frame,gravel,car.s);')
    i=s.index('  if(coating.mode||pulse?.[3]){')
    j=s.index('  for(let i=0;i<4;i++){',i)
    s=s[:i]+'''  const weatherRow=coating.mode*2+Number(gravel);
  climate.select(frame,cam.light,weatherRow,pulse);
'''+s[j:]
    i=s.index('  const skyKey=cam.light')
    j=s.index('  const readGrass=',i)
    s=s[:i]+'''  const skyBakes=primeSky(enc,timing,cam.light,g.sky);
  drawCount+=skyBakes;
'''+s[j:]
    js('return {render,dust,releaseStill,stopWorkers:', 'return {render,dust,prepareWeather,releaseStill,stopWorkers:')
    js('  lensMode(lim(Number(params.get(\'cam\'))|0,0,7),true);',"""  if(hasGPU){
   await report('Preparing all weather at this sun angle',97);
   await renderer.prepareWeather(cam)
  }
  lensMode(lim(Number(params.get('cam'))|0,0,7),true);""")
    js('return {calls:drawCount+2,...views.report(),','''return {calls:drawCount+2,...views.report(),
   weatherRow,skyLayer:frame[146],skyGeneration,skyBakes,skyLayers:skyJobs.length,
   skyBytes:skySize[0]*skySize[1]*8*skyJobs.length,pressureWrites,''')
    js("'shadowUpdate','shadowArea','air',...wakeMetrics", "'shadowUpdate','shadowArea','weatherRow','skyLayer','skyGeneration','skyLayers','skyBakes','skyBytes','pressureWrites','air',...wakeMetrics")
    js("'visibilityMs','visibilityJobs'].map(k=>[k,sum", "'visibilityMs','visibilityJobs','skyBakes','pressureWrites'].map(k=>[k,sum")
    js('const warmup={frames:a.warm.length,cpu:', 'const warmup={frames:a.warm.length,skyBakes:sum(a.warm.map(v=>v.skyBakes||0)),cpu:')
    js("book={build:'R18.1',", "book={build:'R19',")
    js('    \'Dust CPU totals',"""    'Weather row = 2 × covering + gravel. Fractional skyLayer interpolates two stored skies at a moving front. skyBakes counts full maps encoded during this frame. A cold window is prepared during loading. pressureWrites counts 8 KiB road pages.',
    'Dust CPU totals""")
    js('if(gpu&&a.metrics.wakeMode.n){',"""if(gpu&&a.metrics.skyLayers.n){
    s+='<h3>Stored weather</h3>'+table(['Sky maps','Atlas MiB','Warm-up bakes','Timed bakes','Road page uploads'],[
     [a.metrics.skyLayers.max,fmt(a.metrics.skyBytes.max/1048576,1),a.warmup.skyBakes,a.totals.skyBakes,a.totals.pressureWrites]])+
     '<p>Loading prepares the initial sky maps. Each road upload is one changed 8 KiB page. Sky integration samples the local canopy and wind live.</p>'
   }
   if(gpu&&a.metrics.wakeMode.n){""")
    js('cpu_wake_total_mean_per_frame_ms:r.wakeCpu.mean,',"""sky_bakes:r.metrics.skyLayers.n?r.totals.skyBakes:null,sky_maps:r.metrics.skyLayers.max,sky_bytes:r.metrics.skyBytes.max,pressure_uploads:r.metrics.pressureWrites.n?r.totals.pressureWrites:null,
    cpu_wake_total_mean_per_frame_ms:r.wakeCpu.mean,""")
    return s.replace(' / &nbsp; R18.1',' / &nbsp; R19')
