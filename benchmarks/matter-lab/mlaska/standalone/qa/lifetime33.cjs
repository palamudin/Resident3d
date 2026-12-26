'use strict'
const assert=require('node:assert/strict')
const fs=require('node:fs')
const html=fs.readFileSync(process.argv[2]||'Camp-Mlaska-33.html','utf8')
const worker=JSON.parse(html.match(/^const workerJS=(.*);$/m)[1])
const {makeFroth,makeRafts,NX,NZ,DX,DZ,GATE,w,DT}=new Function(
 'self',worker+';return {makeFroth,makeRafts,NX,NZ,DX,DZ,GATE,w,DT}'
)({postMessage(){}})
const stride=NX+2, n=stride*NZ, vec=()=>new Float64Array(n)
const h=vec(),q=vec(),s=vec()
const froth=makeFroth(h,vec(),q,stride,{...w.opt,entrainment:0},vec())
const rafts=makeRafts({h,q,s,foam:froth,stride},false)
const x=0,z=-2
const i=(NZ/2|0)*stride+1+Math.floor((z-GATE)/DX)
const f=froth.drained, packet=new ArrayBuffer(rafts.byteLength)
function raft(density){
 h.fill(.021);q.fill(0);f.fill(density/.021)
 // Separate material frames for each repeat. Do not let replenishment
 // exchange the tested seed for a new one.
 const r=makeRafts({h,q,s,foam:froth,stride},false)
 assert(r.seed(x,z))
 const id=(r.records.findIndex((v,j)=>j%12===3&&v>0)-3)/12
 assert(Number.isInteger(id)&&id>=0)
 const o=id*12, token=r.records[o+8]
 const advance=(seconds)=>{
  for(let k=0;k<Math.round(seconds/DT);k++)r.step()
  r.pack(packet)
  const v=new Float32Array(packet,r.binBytes,r.records.length)
  assert.equal(v[o+8],token,'material ID must survive transport')
  return {age:r.records[o+9],fatigue:v[o+9],support:v[o+3],z:v[o+1]}
 }
 return {advance}
}
const airy=raft(.000075), thin=airy.advance(.31)
h.fill(.0018);f.fill(0)
const firstDry=airy.advance(DT)
assert(firstDry.support>thin.support*.97,'no entire carrier deletion on one centre-dry step')
const dryLater=airy.advance(.22)
assert(dryLater.support<firstDry.support&&dryLater.support>0,'drain shrinks the support continuously')
const unsupported=airy.advance(.30)
assert(unsupported.support<dryLater.support)
const dense=raft(.0021).advance(.31)
assert(dense.fatigue<thin.fatigue*.66)
assert(Math.abs(dense.age-thin.age)<DT)
const moved=raft(.0021);q.fill(.021*.42);froth.surfaceU.fill(.42)
const drift=moved.advance(.31)
assert(drift.z>z+.08&&drift.z<z+.17&&drift.fatigue>0)
function survival(thickness,converge){
 h.fill(.020);q.fill(0);f.fill(0);froth.wet.fill(0)
 f[i]=thickness/h[i]
 if(converge){q[i-1]=.26*h[i-1];q[i+1]=-.26*h[i+1]}
 for(let k=1;k<=60;k++)froth.fields(2*k)
 return f[i]*h[i]/thickness
}
const isolated=survival(.00015,false), pack=survival(.0028,false), gathering=survival(.0028,true)
assert(isolated<pack&&pack<gathering&&gathering<1)
assert.deepEqual(Object.values(froth.births()),[0,0,0,0])
console.log(JSON.stringify({thin,dense,firstDry,dryLater,unsupported,drift,isolated,pack,gathering},null,2))
