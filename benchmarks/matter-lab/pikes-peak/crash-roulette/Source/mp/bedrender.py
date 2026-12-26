"""Stream Contact Bed columns on the near road, after the CPU ledger patch."""
from pathlib import Path
import json

def apply(s):
    def src(ext):
        return '\n'.join(line.strip() for line in Path(__file__).with_suffix(ext).read_text().splitlines()
                         if line.strip() and not line.strip().startswith('//'))
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a))
        s=s.replace(a,b)
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    def wg(a,b):
        nonlocal w
        assert w.count(a)==1,(a,w.count(a))
        w=w.replace(a,b)
    wg('@fragment fn shade(v:V)->@location(0)vec4f{',src('.wgsl')+'\nfn shadeWorld(v:V,columns:bool)->vec4f{')
    wg(' let uv=v.a.xy;let zone=frontAt(p,true);let g=zone.g;', ' var columnStamp=vec3f(0.);let uv=v.a.xy;let zone=frontAt(p,true);let g=zone.g;')
    wg('  let lip=(tread(f+.065,s)-tread(f-.065,s))*g;', '  columnStamp=stamp;let lip=(tread(f+.065,s)-tread(f-.065,s))*g;')
    wg('    let fold=rut.print.z*(.14+.11*pack);','    columnStamp=rut.print;let fold=rut.print.z*(.14+.11*pack);')
    # The crossing is relative to the already displaced macro road. Never
    # change depth on the distant road, on sealed mud or during stale fronts.
    wg(' c=gradeLight(base,n,ao,vis)+sparkle*C.beam.rgb*vis;', ''' if(columns&&kind==1&&dist<10.&&zone.band==0.){
  let uvCol=v.a.xy*400.;
  let offset=uvCol-vec2f(windowBed.xy*tilePitch-vec2i(0,i32(roadOrigin())*400));
  let margin=min(offset,fieldSize-offset);
  let foot=max(length(dpdx(v.a.xy)),length(dpdy(v.a.xy)));
  let fade=smoothstep(87.,305.,min(margin.x,margin.y))*(1.-smoothstep(.0025,.012,foot))*
           (1.-smoothstep(6.,10.,dist))*edgeWeight(v.a.x)*smoothstep(0.,1.2,zone.edge);
  if(fade>.001){
   let station=v.a.y+roadOrigin();
   let k=u32(clamp(station+24.,0.,20198.));
   let axis=normalize(mix(spine[k].x.xyz,spine[k+1u].x.xyz,fract(station)));
   let sample=sampleColumns(uvCol,ray,axis,normalize(v.n),L,foot);
   let deep=windowBed.z==3;
   let glaze=windowBed.z==2;
   let strength=fade*select(.92,.67,deep||glaze);
   let normalMix=fade*select(.93,.76,deep||glaze)*(1.-.37*sample.press);
   let support=normalize(cross(v.n,axis));
   let lip=axis*columnStamp.x+support*columnStamp.y;
   base=mix(base,sample.rgb*(1.+.31*columnStamp.z),strength);
   n=normalize(mix(n,sample.n+.81*lip,normalMix));
   vis*=mix(1.,sample.levels.y,fade);
   ao*=mix(1.,sample.levels.x,fade);
   sparkle=mix(sparkle,sample.levels.z,normalMix);
   if(glaze){
    let reflectedSun=pow(sat(dot(reflect(ray,n),L)),65.);
    reflected+=fade*vec3f(.21,.29,.37)*sample.levels.w*reflectedSun;
   }
   let viewZ=linearDepth(v.clip.z)+fade*sample.bias*dot(ray,C.aim.xyz);
   columnDepth=sat(viewScale()*(1.-viewNear()/max(viewNear(),viewZ)));
  }
 }
 c=gradeLight(base,n,ao,vis)+sparkle*C.beam.rgb*vis;''')
    # Do not draw R15's additional two optical gravel chip layers beneath
    # the near geometry. Keep the same transitions outside the moving patch.
    wg('  if(projected<.015&&dist<14.&&zone.wx.x<1.5){','''  var liveGrains=0.;
  if(columns&&g>.5&&zone.band==0.){
   let offset=localRoad*400.-vec2f(windowBed.xy*tilePitch-vec2i(0,i32(roadOrigin())*400));
   let margin=min(offset,fieldSize-offset);
   liveGrains=smoothstep(87.,305.,min(margin.x,margin.y))*(1.-smoothstep(.0025,.012,projected))*smoothstep(0.,1.2,zone.edge);
  }
  if(projected<.015&&dist<14.&&zone.wx.x<1.5&&liveGrains<.999){''')
    wg('let reach=(1.-smoothstep(.003,.015,projected))','let reach=(1.-liveGrains)*(1.-smoothstep(.003,.015,projected))')
    s=s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]
    edit('async function makeRenderer(d,shader,assets,format,report,small=false){',src('.js')+'\nasync function makeRenderer(d,shader,assets,format,report,small=false){')
    edit('bindings[59]=skin.view;', 'bindings[59]=skin.view;\n const underWheel=await makeColumnBed(d,code,bindings,create);')
    edit("make('geo','shade',geo,'shade',[0,1,2,4,5,6,7,12,13,14,15,22,23,28,42,50,55,56,57,58,59])",
         "make('geo','shade',geo,'shade',[0,1,2,4,5,6,7,12,13,14,15,22,23,28,42,50,55,56,57,58,59,60,61])")
    fine="make('fineRoad','shade',null,'shade',[0,1,2,4,5,6,7,12,13,14,15,22,23,28,50,55,56,57,58,59])"
    patched=fine.replace('59]','59,60,61]')
    edit(fine,patched+',\n  '+patched.replace("'shade',null","'bedShade',null"))
    edit('grove,clouds,post,fine,castCar,chips','grove,clouds,post,fine,bedFace,castCar,chips')
    edit('scene.link();fine.link();','scene.link();fine.link();bedFace.link();')
    edit('grass,groundCover,scene,fine]', 'grass,groundCover,scene,fine,bedFace]')
    edit('[skyg,scene,grove,fine,castCar,','[skyg,scene,grove,fine,bedFace,castCar,')
    edit('  const skyKey=cam.light+4*frame[163]+16*coating.mode;', '''  const bedTiles=underWheel.encode(enc,timing,g,car,gravel,frame);
  const skyKey=cam.light+4*frame[163]+16*coating.mode;''')
    edit('fine.use(pass);pass.setIndexBuffer(fineIndex,','(underWheel.live?bedFace:fine).use(pass);pass.setIndexBuffer(fineIndex,')
    draw='   for(let tile of tiles){pass.drawIndexed(patch.length,1,0,0,tile);drawCount++}'
    edit(draw,"""   if(underWheel.live){
    const row=(stride-1)*6;
    for(let tile of tiles){
     const k=(underWheel.row-12*(tile-24))*row;
     const begin=Math.max(0,k),end=Math.min(patch.length,k+96*row);
     if(end>begin){pass.drawIndexed(end-begin,1,begin,0,tile);drawCount++}
    }
    fine.use(pass);
    for(let tile of tiles){
     const k=(underWheel.row-12*(tile-24))*row;
     const head=Math.min(patch.length,k),tail=Math.max(0,k+96*row);
     if(head>0){pass.drawIndexed(head,1,0,0,tile);drawCount++}
     if(tail<patch.length){pass.drawIndexed(patch.length-tail,1,tail,0,tile);drawCount++}
    }
   }else """+draw.strip())
    edit('...views.report(),grassDraws' ,'...views.report(),bedTiles,bedBytes:underWheel.bedBytes,bedCapacity:underWheel.live?512:0,grassDraws')
    return s
