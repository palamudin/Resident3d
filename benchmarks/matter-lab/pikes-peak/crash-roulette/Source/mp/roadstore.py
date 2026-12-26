"""R20 immutable material store and exact first-hit acceleration."""
import json
from pathlib import Path

def apply(s):
    def once(text, a, b, count=1):
        assert text.count(a)==count,(a,text.count(a))
        return text.replace(a,b)
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    def shader(a,b):
        nonlocal w
        w=once(w,a,b)
    source=Path(__file__).with_suffix
    shader('fn stoneAt(',source('.wgsl').read_text()+'\nfn stoneAt(')
    shader('let chart=mosaic(uv*.782','let chart=roadCell(uv*.782')
    shader('let rockChart=grainChart(mosaic(uv*.296)','let rockChart=grainChart(roadCell(uv*.296)')
    shader('let nearRange=select(14.,select(19.,24.,C.quality.z>13.),C.quality.z>8.);',
           '''let stored=C.quality.z<0.;
  let detail=abs(C.quality.z);
  let nearRange=select(14.,select(19.,24.,detail>13.),detail>8.);''')
    shader('let steps=i32(C.quality.z);','let steps=i32(detail);')
    shader('var pos=at-shift*.48;', '''if(stored&&steps>=7){
    at=storedIntersection(at-shift*.48,stepUv,blocks,layer,lod,steps);
   }else{
   var pos=at-shift*.48;''')
    shader('   at=pos;\n  }\n  var stone=', '   at=pos;\n   }\n  }\n  var stone=')
    shader('if(minerals&&dist<26.){','if(minerals&&dist<26.&&(!stored||blendTaps>0.)){')
    shader('    let sampleHeight=mixStone(sm,at+rayDir', '''    if(stored&&1.-stone.r-t*rise<.0159){break;}
    let sampleHeight=mixStone(sm,at+rayDir''')
    s=s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]
    def js(a,b,n=1):
        nonlocal s
        s=once(s,a,b,n)
    js(' const rainPass=await make(',source('.js').read_text()+' const rainPass=await make(')
    js('55,56,57,58,59,60,61])','55,56,57,58,59,60,61,73,75])',3)
    js('sowCached,integrateSky,prepareSkyBasis]=await ready;', 'sowCached,integrateSky,prepareSkyBasis]=await ready;\n await storeReady;')
    js('  // The eight extra effects are opt-in.', '''  const roadCache=g.roadCache===0?0:1;
  if(roadCache)frame[142]*=-1;
  // The eight extra effects are opt-in.''')
    js('   weatherRow,skyLayer:frame[146],','   roadCache,weatherRow,skyLayer:frame[146],')
    js("'shadowArea','weatherRow','skyLayer'", "'shadowArea','roadCache','weatherRow','skyLayer'")
    js("book={build:'R19',","book={build:'R20',")
    js(' / &nbsp; R19<',' / &nbsp; R20<',2)
    return s
