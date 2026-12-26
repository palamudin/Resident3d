// A light preset is one solar window. All 14 road rows share six radiometric
// states. Wind, parallax, canopy and the position of the front stay live.
function weatherTable(rows,suns){
 const amounts=Array.from(new Set(rows.map(v=>v[1]))).sort((a,b)=>a-b);
 const slots=rows.map(v=>amounts.indexOf(v[1]));
 const lights=suns.map((sun,k)=>{
  const L=Vnorm(sun),warm=k===1;
  return amounts.map(a=>{
   // Match the original writes to the Float32 frame, including rounding.
   const v=new Float32Array([...L,warm?.734:.759,.295,.395,.545,.11,
     ...(warm?[1.56,.784,.38]:[1.35,1.134,.898]),0,.16,9,k===2?.79:1]);
   v[12]+=.43*a;v[14]+=.91*a;
   for(let j=8;j<=10;j++)v[j]*=1-.52*a;
   v[6]+=.087*a;v[5]+=.067*a;
   return v
  })
 });
 function select(frame,light,id,front){
  const table=lights[light];
  let i=slots[id],t=0;
  if(front?.[3]&&front[19]!==amounts[i]){
   const amount=front[19];
   i=0;
   while(i+1<amounts.length&&amount>=amounts[i+1])i++;
   if(i+1<amounts.length)t=Math.max(0,(amount-amounts[i])/(amounts[i+1]-amounts[i]))
  }
  const a=table[i];
  frame.set(a,48);
  if(t>0){
   const b=table[i+1];
   for(let j=5;j<=14;j++)frame[48+j]=a[j]+t*(b[j]-a[j])
  }
  // detail.zw are the step counts only for the separate bake uniforms.
  frame[146]=i+t;frame[147]=id
 }
 return {amounts,lights,slots,select}
}
