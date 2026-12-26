// Builds the real race, UI, worker and draw calls with a virtual frame clock.
// GPU timestamps are synthetic and only test pairing/accounting. No speed claims.
const FS=require('node:fs'),Path=require('node:path');
process.argv[2]??=Path.resolve(__dirname,'../Pikes-Peak-Residen3d.html');
// Usage: node Tests/bench28.cjs <build.html> [probe|noquery] [0..4 or 5 for all] [varied]
const varied=process.argv[5]==='varied';
const probe=process.argv[3]!=='noquery';process.argv[3]='?roulette=bench&test=wake28';
const shared=FS.readFileSync(Path.join(__dirname,'Renderer/draw.cjs'),'utf8').split('(async()=>{\n await (0,eval)(js);')[0];
async function test(){
 if(probe){
  device.features.add('timestamp-query');
  gpu.requestAdapter=async()=>({features:device.features,requestDevice:async()=>device});
  const buf=device.createBuffer;
  device.createBuffer=o=>{const b=buf(o);if(o.size===192*8)b.getMappedRange=(_,n)=>BigUint64Array.from({length:n/8},(_,i)=>BigInt(i+1)*100000n).buffer;return b}
 }
 const app=js.replace(' const assets={};','globalThis.inspectRig={rr,rigLab,cam,restoreGraphics}; const assets={};');
 await (0,eval)(app);await clean();if(failures.length)throw failures[0];
 const {rr,rigLab:b,cam,restoreGraphics}=inspectRig;
 assert.equal(cam.graphics.wake,2);

 assert([0,1].includes(globalThis.wakeMode28));
 const initial=globalThis.wakeMode28;
 assert(!nodes.rpPanel.hidden&&!rr.active);
 const wait=ms=>new Promise(ok=>setTimeout(ok,ms));
 const pick=(id,k)=>{nodes['rp'+id].selectedIndex=k;nodes['rp'+id].onchange?.()};

 assert.equal(nodes.rpPlan.selectedIndex,27);assert.equal(b.plan().length,4);
 pick('Medium28',5);pick('Duration28',1);
 assert.equal(b.plan().length,20);assert(b.plan().every(j=>j.seconds===10));
 pick('Medium28',Number(process.argv[4])||0);pick('Duration28',0);
 assert.deepEqual(b.plan().slice(0,4).map(j=>j.settings.mode28),[0,1,1,0]);
 nodes.rpStart.click();assert(rr.active&&b.active);
 async function run(max){
  for(let i=0;i<max;i++){
   if(!b.active){for(let j=0;j<75&&!b.active&&nodes.rpPanel.hidden;j++)await wait(40);if(!b.active)return}
   const ticks=varied?[12,15,20,30][(b.active.id-1)%4]:15;
   await step(1,ticks*1000/120);
  }
  throw Error('runs did not finish '+JSON.stringify([b.active?.job,rr.time,b.active?.rows.length]))
 }

 await run(2100);
 const runs=b.report.runs;assert.equal(runs.length,+process.argv[4]===5?20:4);assert(!rr.active);
 assert.equal(globalThis.wakeMode28,initial)
 for(const r of runs){
  console.log(r.id,r.value,r.settings.surface,r.frames,r.metrics.wakeInputs28.mean,r.wake28,r.metrics.air.mean);
  assert.equal(r.status,'Complete');assert.equal(r.start,3);assert.equal(r.endTime,8);
  assert.equal(r.settings.mode28,r.metrics.grouped28.mean);
  assert(r.metrics.wakeInputs28.max>0);
 }
 nodes.rpStats.click();const summary=(await csv.text()).trim().split('\n');
 assert.equal(summary.length,1+runs.length);assert(summary.every(l=>l.split(',').length===summary[0].split(',').length));
 assert(summary[0].includes('wake28_shared'));
 nodes.rpCSV.click();const lines=(await csv.text()).trim().split('\n');
 assert(lines.every(l=>l.split(',').length===lines[0].split(',').length));
 assert.equal(lines.length,1+runs.reduce((a,r)=>a+r.frames,0));
 const [header,...frames]=lines.map(l=>l.split(','));
 const col=k=>header.indexOf(k);
 assert(['wakeInputHash28','wakeInputs28','pose28','grouped28','tick28'].every(k=>col(k)>=0));
 for(const f of frames){
  const r=runs[+f[col('run')]-1];
  assert.equal(+f[col('grouped28')],r.settings.mode28);
  assert.equal(f[col('gpu_wake_total_ms')]!=='',probe)
 }
 assert(['Chase','Side','In wake'].every(k=>frames.some(f=>f[col('camera')]===k)));
 assert(runs.every(r=>r.wake28.matched===(varied?10:r.frames)));
 assert(runs.every(r=>r.wake28.timed===(probe?(varied?10:r.frames):0)));
 for(let i=0;i<6;i++)nodes['rpT'+i].click();
 console.log('pass',probe);
}
eval(shared+'\n('+test.toString()+')().then(()=>process.exit(0),e=>{console.error(e.stack||e);process.exit(1)})')
