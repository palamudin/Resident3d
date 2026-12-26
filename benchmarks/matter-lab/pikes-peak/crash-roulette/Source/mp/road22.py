"""Specialize the detailed ribbon's material tag at pipeline creation."""
import json


def apply(s):
    def sub(src, old, new, count=1):
        assert src.count(old) == count, (old, src.count(old))
        return src.replace(old, new)

    start = s.index('const shader=') + len('const shader=')
    w, size = json.JSONDecoder().raw_decode(s[start:])
    # Both ribbon implementations terminate with material tag 1.
    assert w.count('localS,row.x.y,1.') == 1
    marker = 'fn shadeWorld(v:V,columns:bool)->vec4f{'
    w = sub(w, marker, '''// Only the fine-road pipelines can select this override. Leave surface
// waves, pressure, Contact Bed, tyre marks and weather decisions per fragment.
override ribbonOnly22:bool=false;
''' + marker)
    w = sub(w, 'let kind=i32(round(v.a.w));var n=normalize(v.n);',
            'let kind=select(i32(round(v.a.w)),1,ribbonOnly22);var n=normalize(v.n);')
    s = s[:start] + json.dumps(w, ensure_ascii=False) + s[start+size:]

    # The original and specialized pipelines use the same statically accessed
    # resources. Each owns its auto-layout groups, including its mirror group.
    def edit(old, new, count=1):
        nonlocal s
        s = sub(s, old, new, count)

    edit(' const make=async(v,f,b,mode,ids)=>{',
         ' const make=async(v,f,b,mode,ids,ribbon22=false)=>{')
    edit("label:v+'/'+f,layout:'auto'", "label:v+'/'+f+(ribbon22?' · ribbon':''),layout:'auto'")
    edit('fragment:f?{module:code,entryPoint:f,targets:',
         'fragment:f?{module:code,entryPoint:f,constants:ribbon22?{ribbonOnly22:1}:undefined,targets:')
    edit(' const ready=Promise.all([\n  make(\'fullscreen\',\'skyBake\'',
         """ const roadPair22=(f,ids)=>Promise.all([
  make('fineRoad',f,null,'shade',ids),
  make('fineRoad',f,null,'shade',ids,true)
 ]);
 const ready=Promise.all([
  make('fullscreen','skyBake'""")
    for name in ('shade','bedShade'):
        edit("make('fineRoad','"+name+"',null,'shade',[", "roadPair22('"+name+"',[")
    edit('clouds,post,fine,bedFace,castCar', 'clouds,post,[fine,roadOnly22],[bedFace,bedOnly22],castCar')
    edit('scene.link();fine.link();bedFace.link();',
         'scene.link();fine.link();bedFace.link();roadOnly22.link();bedOnly22.link();')
    edit('grass,groundCover,scene,fine,bedFace]', 'grass,groundCover,scene,fine,bedFace,roadOnly22,bedOnly22]')
    edit('scene,grove,fine,bedFace,castCar', 'scene,grove,fine,bedFace,roadOnly22,bedOnly22,castCar')
    edit('   (underWheel.live?bedFace:fine).use(pass);',
         '''   const roadPass22=specialRoad22?roadOnly22:fine;
   const columnPass22=specialRoad22?bedOnly22:bedFace;
   (underWheel.live?columnPass22:roadPass22).use(pass);''')
    edit('    fine.use(pass);','    roadPass22.use(pass);')
    return s
