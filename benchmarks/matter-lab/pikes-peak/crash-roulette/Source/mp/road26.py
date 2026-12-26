"""Tile the static road index stream to shorten vertex reuse distances.
The R23 metre masks, displacements, ownership boundaries and winding stay fixed."""
from pathlib import Path
def apply(s):
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a))
        s=s.replace(a,b)
    edit('const edges=[0,57,105,153,201,249,297,345,402],formats=[],pieces=[];', '''const edges=[0,57,105,153,201,249,297,345,402],formats=[],blocks26=[],pieces=[];
  // Bucket existing triangles only. Never rebuild a diagonal, or change
  // the index order inside a triangle. One stripe is six regular quads
  // across and has the same 12 rows even on the two shoulder fans.
  function bucket26(ids,start,step){
   const bins=[];
   for(let i=0;i<ids.length;i+=3){
    const x=Math.min(ids[i]%stride,ids[i+1]%stride,ids[i+2]%stride);
    const k=Math.floor((x-start)/(6*step));
    (bins[k]??=[]).push(ids[i],ids[i+1],ids[i+2])
   }
   return bins.flat()
  }''')
    edit('   formats.push(offsets)\n','''   formats.push(offsets)
   const local=[cursor];
   for(let b=0;b<bands.length;b++){
    add(bucket26(bands[b],edges[b],step));local.push(cursor)
   }
   blocks26.push(local)
''')
    edit('  return {buffer,formats}', '  return {buffer,formats,blocks26}')
    edit('  let roadVisible23=0,','''  const road26=path24&&g.road26===1&&!prof?.job?.settings?.lab24;
  let grouped26=0;
  let roadVisible23=0,''')
    edit('    const level=mask>>8,offsets=roadAtlas23.formats[level],lo=(mask>>4)&15,hi=mask&15;','''    const level=mask>>8,lo=(mask>>4)&15,hi=mask&15;
    if(road26&&!rearPass){
     // The vertex shader already accepts a whole-metre instance offset.
     // Fractional strips outside this function stay on the row-major path.
     const map=roadAtlas23.blocks26[level],size=map[hi]-map[lo];
     grouped26+=size*n/3;
     emit23(tile+start,map[lo],size,0,!level,n);
     return
    }
    const offsets=roadAtlas23.formats[level];''')
    edit(',labOrder24,labCount24,path24:',',road26:+road26,grouped26,labOrder24,labCount24,path24:')
    return s
