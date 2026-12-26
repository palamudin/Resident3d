 // R23 road indices. All layouts address the same 403-column patchVertex
 // lattice. At each metre the complete cross section is identical, including
 // when adjacent metres disagree on density. Interior rows can omit 1/2 or
 // 3/4 of regular columns. Keep centre, shoulder breaks and all 12 rows/m.
 // A compact atlas of short runs is shared by every view and surface.
 function makeRoadAtlas23(){
  const edges=[0,57,105,153,201,249,297,345,402],formats=[],pieces=[];
  let cursor=patch.length;
  function add(list){
   const indices=new Uint32Array(list),at=cursor;
   pieces.push(indices);cursor+=indices.length;return at
  }
  for(let level=0;level<3;level++){
   const bands=[],step=1<<level;
   for(let band=0;band<8;band++){
    const a=edges[band],end=edges[band+1],ids=[];
    function next(x,y){
     return x>=end?Infinity:x+((y===0||y===12||x<9||x>=393)?1:step)
    }
    for(let y=0;y<12;y++){
     const u=y*stride,v=u+stride;
     let x=a,z=a;
     while(x<end||z<end){
      const X=next(x,y),Z=next(z,y+1);
      if(X===Z){
       ids.push(u+x,u+X,v+Z,u+x,v+Z,v+z);x=X;z=Z
      }else if(X<Z){ids.push(u+x,u+X,v+z);x=X}
      else{ids.push(u+x,v+Z,v+z);z=Z}
     }
    }
    bands.push(ids)
   }
   // Reuse one metre per layout. The instance advances one metre and
   // firstIndex/indexCount select the visible contiguous band interval.
   const offsets=[cursor];
   for(const band of bands){add(band);offsets.push(cursor)}
   formats.push(offsets)
  }
  const buffer=create(cursor*4,U.INDEX,patch);
  let at=patch.byteLength;
  const packed=new Uint32Array(cursor-patch.length);
  for(const indices of pieces){packed.set(indices,at/4-patch.length);at+=indices.byteLength}
  q.writeBuffer(buffer,patch.byteLength,packed)
  return {buffer,formats}
 }
 const roadAtlas23=makeRoadAtlas23(),fineIndex=roadAtlas23.buffer;
 // Two endpoints of one metre, evaluated on the same five planes and
 // vertical envelope as selectStrips21. For fixed lateral x, the entire
 // metre lies between endpoint extrema. Reject a band only if BOTH
 // endpoints exclude the entire interval on the SAME plane.
 function roadMask23(k,m,scale,station){
  const x=spine[k]-m[32],y=spine[k+1]-m[33],z=spine[k+2]-m[34],
        u=spine[k+4],v=spine[k+5],w=spine[k+6],
        X=spine[k+12]-m[32],Y=spine[k+13]-m[33],Z=spine[k+14]-m[34],
        U=spine[k+16],V=spine[k+17],W=spine[k+18];
  let left=-6.6,right=6.6;
  for(let i=0;i<20;i+=4){
   const a=planes21[i],b=planes21[i+1],c=planes21[i+2],e=planes21[i+3];
   const p=a*x+b*y+c*z+e,r=a*u+b*v+c*w,P=a*X+b*Y+c*Z+e,R=a*U+b*V+c*W;
   if(p+left*r<0&&P+left*R<0){
    const L=Math.min(r>0?-p/r:Infinity,R>0?-P/R:Infinity);
    if(L>right)return 0;
    left=L
   }
   if(p+right*r<0&&P+right*R<0){
    const H=Math.max(r<0?-p/r:-Infinity,R<0?-P/R:-Infinity);
    if(H<left)return 0;
    right=H
   }
  }
  // Cuts are at multiples of 48 regular columns (1.2 m), with both
  // nonuniform shoulders included in the outside bands. Round outwards.
  const lo=Math.max(0,Math.min(7,Math.floor((left-.001)/1.2)+4)),
        hi=Math.max(1,Math.min(8,Math.ceil((right+.001)/1.2)+4));
  let detail=0;
  if(Math.abs(station+.5-m[108])>34.51){
   // A 25 mm span at the nearest possible depth. A long lens, a drone
   // looking at a distant station from up close, and a high resolution
   // target all retain more samples. Never decimate the relief fade.
   const a=m[3],b=m[7],c=m[11];
   const depth=Math.min(a*x+b*y+c*z-6.6*Math.abs(a*u+b*v+c*w),
                       a*X+b*Y+c*Z-6.6*Math.abs(a*U+b*V+c*W))-planes21[19];
   if(depth>scale)detail=depth>2*scale?2:1
  }
  return detail*256+lo*16+hi
 }
