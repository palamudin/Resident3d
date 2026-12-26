 // A tile spans 96 m. patchVertex linearly interpolates the spine at each
 // metre and offsets along its banked axis by at most 6.6 m. The convex hull
 // of two adjacent cross-sections therefore covers every triangle between
 // them. Include both shoulders, profile, rut, relief, wave and snow height
 // in a vertical envelope, plus 6.25 cm on every axis for f32 roundoff.
 // Scratch holds at most 48 runs per tile. The existing station selection
 // admits two tiles (centres 96 m apart, within 87 m of the car).
 const strips21=new Uint32Array(3*48*2),planes21=new Float64Array(5*4);
 function selectStrips21(tiles,m){
  if(!tiles.length)return 0;
  // Use the exact f32 lens and eye sent to the vertex stage. Match the
  // relative projection without subtracting two large world clip values.
  // ±x, ±y and positive w work for driver, mirror, drone and photo lenses.
  // The distance near/far clips may vary, so leave those to the hardware.
  for(let i=0;i<5;i++){
   const k=i>>1,s=i===4?0:1-2*(i&1),u=i*4;
   const x=m[3]+s*m[k],y=m[7]+s*m[4+k],z=m[11]+s*m[8+k];
   planes21[u]=x;planes21[u+1]=y;planes21[u+2]=z;
   planes21[u+3]=1.25*Math.abs(y)+.0625*(Math.abs(x)+Math.abs(y)+Math.abs(z))
  }
  const row=12*(stride-1)*6;
  let length=0;
  for(let t=0;t<tiles.length;t++){
   const tile=tiles[t];
   let last=0,begin=-1;
   for(let j=0;j<=96;j++){
    const k=(tile+j)*12;
    const x=spine[k]-m[32],y=spine[k+1]-m[33],z=spine[k+2]-m[34];
    const u=spine[k+4],v=spine[k+5],w=spine[k+6];
    let mask=0;
    for(let b=0;b<20;b+=4){
     const a=planes21[b],c=planes21[b+1],d=planes21[b+2];
     if(a*x+c*y+d*z+planes21[b+3]+6.6*Math.abs(a*u+c*v+d*w)<0)mask|=1<<(b>>2)
    }
    // Outside only if BOTH ends miss the SAME plane. Never bridge a
    // rejected run with new indices. Adjacent draws share the original row.
    if(j>0){
     const off=mask&last;
     if(!off&&begin<0)begin=(j-1)*row;
     if(begin>=0&&(off||j===96)){
      strips21[length++]=tile;
      strips21[length++]=begin;
      strips21[length++]=(off?j-1:j)*row;
      begin=-1
     }
    }
    last=mask
   }
  }
  return length
 }
