// Split DEM packets once at upload. No changes to terrain vertices, collision
// heights, grass roots or the complete set of triangles used by the sun pass.
function packUnderlay23(list,spine){
 // A triangle belongs to a road tile only inside a continuous, inset band
 // of that tile. Use a frame tangent to the bend near the triangle centre.
 // Test the hull of the actual ribbon at each metre, including its bank.
 function owner(v,i,j,l){
  const hit=nearest((v[i]+v[j]+v[l])/3,(v[i+2]+v[j+2]+v[l+2])/3,true);
  const k=Math.round(hit[2])+24,key=Math.floor(k/96);
  if(k<29||k>20006||k%96<4||k%96>92)return -1;
  const p=k*12,x=spine[p],y=spine[p+1],z=spine[p+2];
  const u=spine[p+4],b=spine[p+5],w=spine[p+6],grade=(spine[p+13]-spine[p-11])*.5;
  // X and F are the lateral and longitudinal coordinates in the local
  // plane. Bound the DEM's departure from that plane with crown included.
  let ceiling=-1e9;
  for(let n=0;n<3;n++){
   const h=n===0?i:n===1?j:l;
   const dx=v[h]-x,dz=v[h+2]-z,X=dx*u+dz*w,F=dx*w-dz*u;
   if(Math.abs(X)>4.75||Math.abs(F)>2.3)return -1;
   ceiling=Math.max(ceiling,v[h+1]-y-X*b-F*grade+.012*Math.abs(X))
  }
  let floor=1e9,prev=-1e9,low=0,high=0;
  for(let h=p-60;h<=p+60;h+=12){
   const across=5.1*Math.abs(spine[h+11]);
   low=Math.min(low,spine[h+3]-across,spine[h+7]-across);
   high=Math.max(high,spine[h+3]+across,spine[h+7]+across);
   if(h===p-60||h===p+60)continue;
   let far=-1e9;
   for(let edge=-5.95;edge<6;edge+=11.9){
    const dx=spine[h]-x+edge*spine[h+4],dz=spine[h+2]-z+edge*spine[h+6];
    const X=dx*u+dz*w,F=dx*w-dz*u;
    // Keep a complete metre beyond the DEM core on each side. Reject
    // folded or rapidly turning bands, including hairpins and tile ends.
    if(Math.abs(X-edge)>.20||F<=prev+.02||(h===p-48&&F>=-2.6)||(h===p+48&&F<=2.6))return -1;
    far=Math.max(far,F);
    floor=Math.min(floor,spine[h+1]-y+edge*spine[h+5]-X*b-F*grade-.012*Math.abs(X-edge))
   }
   prev=far
  }
  // The two negative cubic profile weights sum to at most 1/8 in
  // magnitude. Reserve 70 mm more for pressure, grain, weather and f32.
  return floor+1.125*low-.125*high>ceiling+.070?key:-1
 }
 for(const a of list){
  if(a.cat!==0)continue;
  const v=a.buf,id=a.ind,bins=new Map();
  let n=0;
  for(let m=0;m<id.length;m+=3){
   const i=id[m]*10,j=id[m+1]*10,l=id[m+2]*10;
   if(v[i+6]<=4.8&&v[i+9]===0&&v[j+6]<=4.8&&v[l+6]<=4.8&&v[j+9]===0&&v[l+9]===0){
    const tile=owner(v,i,j,l);
    if(tile>=0){
     let bin=bins.get(tile);
     if(!bin)bins.set(tile,bin=[]);
     bin.push(id[m],id[m+1],id[m+2]);continue
    }
   }
   if(n!==m){id[n]=id[m];id[n+1]=id[m+1];id[n+2]=id[m+2]}
   n+=3
  }
  if(n===id.length)continue;
  const spans=a.buried23=[];
  for(const tile of Array.from(bins.keys()).sort((a,b)=>a-b)){
   const bin=bins.get(tile);
   spans.push(tile,n,n+bin.length);id.set(bin,n);n+=bin.length
  }
 }
}
