"""Conservative strip culling for the near road and its Contact Bed overlay."""
from pathlib import Path


def apply(s):
    def edit(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    index = " const fineIndex=create(patch.byteLength,U.INDEX,patch);"
    edit(index, index + "\n" + Path(__file__).with_suffix('.js').read_text())
    anchor = "  function drawSet(pass){"
    edit(anchor, "  let roadTris21=0,roadFull21=0;\n" + anchor)
    anchor = "   if(underWheel.live){\n    const row=(stride-1)*6;"
    edit(anchor, """   const spanCount21=resident21?selectStrips21(tiles,rearPass?rearFrame:frame):0;
   function drawRange21(tile,start,end){
    roadFull21+=(end-start)/3;
    if(!resident21){
     pass.drawIndexed(end-start,1,start,0,tile);drawCount++;roadTris21+=(end-start)/3;
     return
    }
    for(let i=0;i<spanCount21;i+=3){
     if(strips21[i]!==tile)continue;
     const lo=Math.max(start,strips21[i+1]),hi=Math.min(end,strips21[i+2]);
     if(lo<hi){
      pass.drawIndexed(hi-lo,1,lo,0,tile);drawCount++;roadTris21+=(hi-lo)/3
     }
    }
   }
""" + anchor)
    edit('if(end>begin){pass.drawIndexed(end-begin,1,begin,0,tile);drawCount++}',
         'if(end>begin)drawRange21(tile,begin,end)')
    edit('if(head>0){pass.drawIndexed(head,1,0,0,tile);drawCount++}',
         'if(head>0)drawRange21(tile,0,head)')
    edit('if(tail<patch.length){pass.drawIndexed(patch.length-tail,1,tail,0,tile);drawCount++}',
         'if(tail<patch.length)drawRange21(tile,tail,patch.length)')
    edit('for(let tile of tiles){pass.drawIndexed(patch.length,1,0,0,tile);drawCount++}',
         'for(let tile of tiles)drawRange21(tile,0,patch.length);')
    return s
