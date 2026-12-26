 // Counts accumulate across all physics substeps, including ticks without
 // a displayed frame. A split front retains the original ownership checks.
 const stats25={pages:0,cells:0,fused:0};
 function resetStats25(){stats25.pages=stats25.cells=stats25.fused=0}
 function advance25(p,active,split){
  if(!split&&globalThis.residentWater25!==false)return solve25(p,active);
  if(!update(p,active,split))return false;
  finish(p,split?active:null);
  const f=p.flow;
  let cells=0;
  for(let r=0;r<32;r++)if(f.hi[r]>=f.lo[r])cells+=f.hi[r]+1-f.lo[r];
  stats25.cells+=cells;stats25.pages++;
  return true
 }
 function carry25(a,k,b,h,sent,left,right){
  const forward=sent>0,donor=forward?a:b,taker=forward?b:a;
  const src=forward?k:h,dest=forward?h:k;
  const n=Math.round(donor[src]*Math.min(.4,Math.abs(sent)/Math.max(.1,forward?left:right)));
  donor[src]-=n;taker[dest]=Math.min(255,taker[dest]+n)
 }
 function solve25(p,active){
  const f=p.flow;
  f.age+=1/hz;f.turn++;
  if(f.age>.94){free(p);return false}
  const {bed:base,d,u,v,foam,lo,hi}=f,bytes=p.bytes;
  const loss=f.g?.026:.014,decay=f.g?.856:.919,sx=20/hz,sy=12/hz;
  const first=p.key*32,grow=(f.turn&7)===0;
  let delta=0,cells=0;
  for(let r=0;r<32;r++){
   if(hi[r]<lo[r])continue;
   if(grow){
    if(lo[r]>10)lo[r]--;
    if(hi[r]<246)hi[r]++
   }
   const j=first+r,last=hi[r],row=(r+1)&31;
   const below=row?p:p.bank.get(p.key+1),other=below?.flow;
   const y0=other?other.lo[row]:256,y1=other?other.hi[row]:0;
   const otherBase=other?.bed,otherD=other?.d,otherFoam=other?.foam;
   const cross=active&&!row;
   cells+=last-lo[r]+1;
   for(let i=lo[r],k=(r<<8)+i;i<=last;i++,k++){
    // bed() returns the unrounded value on the first touch. Loading it
    // speculatively or before the previous face would change the result.
    const b1=base[k]||bed(p,f,i,j,k);
    if(i<last){// FACE_X
    }
    if(i>=y0&&i<=y1&&(!cross||active((j+1)/12,(i-128)*.05,f.g))){// FACE_Y
    }
    // All outgoing and incoming faces touching k have now been visited.
    delta-=d[k]*loss;d[k]*=1-loss;
    if(foam[k])foam[k]=Math.floor(foam[k]*decay);
    const z=d[k];
    bytes[k]=128+Math.round(lim(z<0?-127*z/(base[k]-.054):-10*z,-127,127))
   }
  }
  stats25.pages++;stats25.cells+=cells;stats25.fused+=cells;
  account.exchange+=delta*cell;
  return true
 }
