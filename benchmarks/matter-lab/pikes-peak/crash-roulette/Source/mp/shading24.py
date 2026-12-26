"""Detailed-road material variants. R23 and R24 select the same geometry."""
import json
from pathlib import Path

def apply(s):
    def edit(old,new,n=1):
        nonlocal s
        assert s.count(old)==n,(old,s.count(old))
        s=s.replace(old,new)
    def source(name):
        return Path(__file__).with_name(name+'.js').read_text()
    a=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[a:])
    key='fn shadeWorld(v:V,columns:bool)->vec4f{'
    end=' c=gradeLight(base,n,ao,vis)+sparkle*C.beam.rgb*vis;'
    assert w.count(key)==w.count(end)==1
    # The two isolated diagnostic pipelines are never used for presented frames.
    # Reuse the shader module and bindings, including the column output depth.
    w=w.replace(key,'''override probeStage24:u32=0u;
'''+key+'''
 if(probeStage24==1u){return vec4f(v.n*.5+.5,1.);}
''').replace(end,''' if(probeStage24==2u){return vec4f(base*ao+.125*n,vis);}
'''+end)
    s=s[:a]+json.dumps(w,ensure_ascii=False)+s[a+n:]
    edit('const make=async(v,f,b,mode,ids,ribbon22=false)=>{','const make=async(v,f,b,mode,ids,ribbon22=false,stage24=0)=>{')
    edit("constants:ribbon22?{ribbonOnly22:1}:undefined", "constants:stage24?{ribbonOnly22:1,residentShading24:1,probeStage24:stage24-1}:ribbon22?{ribbonOnly22:1}:undefined")
    edit("label:v+'/'+f+(ribbon22?' · ribbon':'')", "label:v+'/'+f+(stage24?' · R24 / '+stage24:ribbon22?' · ribbon':'')")
    edit(""" const roadPair22=(f,ids)=>Promise.all([
  make('fineRoad',f,null,'shade',ids),
  make('fineRoad',f,null,'shade',ids,true)
 ]);""",""" const ribbonIds24={};
 const roadPair22=(f,ids)=>{
  ribbonIds24[f]=ids;
  return Promise.all([
   make('fineRoad',f,null,'shade',ids),
   make('fineRoad',f,null,'shade',ids,true),
   make('fineRoad',f,null,'shade',ids,true,1)
  ])
 };""")
    edit('[fine,roadOnly22],[bedFace,bedOnly22]','[fine,roadOnly22,road24],[bedFace,bedOnly22,bed24]')
    edit('roadOnly22.link();bedOnly22.link();','roadOnly22.link();bedOnly22.link();road24.link();bed24.link();')
    edit('roadOnly22,bedOnly22])pass.link();','roadOnly22,bedOnly22,road24,bed24])pass.link();')
    edit('roadOnly22,bedOnly22,castCar','roadOnly22,bedOnly22,road24,bed24,castCar')
    edit('  let roadVisible23=0,','''  const path24=ownership23&&!specialRoad22&&g.path24!==0;
  let roadVisible23=0,''')
    edit('const roadPass22=specialRoad22?', 'const roadPass22=path24?road24:specialRoad22?')
    edit('const columnPass22=specialRoad22?', 'const columnPass22=path24?bed24:specialRoad22?')
    edit('   ownership23:+ownership23,','   path24:+path24,ownership23:+ownership23,')
    return s
