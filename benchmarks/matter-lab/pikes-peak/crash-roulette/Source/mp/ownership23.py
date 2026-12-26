"""Cut lateral strips against the projection and keep the live surface full rate."""
from pathlib import Path
def apply(s):
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a))
        s=s.replace(a,b)
    def js(n):return Path(__file__).with_name(n+'.js').read_text()
    edit(' const fineIndex=create(patch.byteLength,U.INDEX,patch);',js('ownership23'))
    anchor='  const specialRoad22=isolate22===2;'
    edit(anchor,anchor+'''
  const ownership23=resident21&&g.resident21==null&&(g.ownership23==null?g.isolate22==null:g.ownership23===1);
  let roadVisible23=0,roadDraws23=0,fullDetail23=0;''')
    edit('   function drawRange21(tile,start,end){',js('submit23')+'   function drawRange21(tile,start,end){')
    edit('pass.drawIndexed(end-start,1,start,0,tile);drawCount++;roadTris21+=(end-start)/3;', 'drawVisible23(tile,start,end);')
    edit('pass.drawIndexed(hi-lo,1,lo,0,tile);drawCount++;roadTris21+=(hi-lo)/3','drawVisible23(tile,lo,hi)')
    edit('   isolate22,resident21:+resident21,earlyTerrain21:', '''   ownership23:+ownership23,roadVisible23,roadDraws23,fullDetail23,buriedTris23,
   isolate22,resident21:+resident21,earlyTerrain21:''')
    # Canonicalize the vertex address before ANY world/UV arithmetic.
    # Old single-instance tiles are multiples of 96, so the mapping is identity.
    edit(' return patchVertex(i,tile);',r' let metre=tile%96u;\n return patchVertex(i+metre*4836u,tile-metre);')
    return s
