 // The wake replay changes transport only. Both transports step the same
 // contact intake. Validate the *history* of deposits, not just their total.
 const names28=['Chase','Side','In wake'];
 const fields28=['grouped28','wakeCells28','wakeVisible28','wakeKg28','wakeLost28','wakeInput28','wakeBricks28','wakeSlabs28','wakeAge28','wakeGridBytes28','wakeInputs28','wakeInputHash28','wakeStep28','wakeOverflow28'];
 let restore28=null,maps28=[];
 function plan28(push,jobs,c){
  if(!hasGPU)return;
  const choice=idx('Medium28'),list=[1,2,4,3,0];
  for(const surface of choice===5?list:[list[choice]]){
   for(const [leg,mode28] of [0,1,1,0].entries()){
    push('Wake · '+surfaces[surface],'wake28',mode28?'Grouped':'R27',
     {...c,shot:0,wake:2,air:2,surface,mode28,timing:1},idx('Duration28')?10:5,'sweep');
    Object.assign(jobs.at(-1),{repeat:leg<2?1:2,preRoll:1.5})
   }
  }
 }
 function lens28(a){
  const cars=rr.drivers.map(d=>d.c),m=cars.shift();
  const n=Math.max(0,rr.tick-360);
  const k=a.view28=Math.min(2,Math.floor(n/(a.job.seconds*40)));
  const [lag,offset,h,aim,fov]=[[-9,0,3.3,3,52],[2,5.9,3.35,-2.6,58],[-5.4,.2,.98,-1.3,61]][k];
  const eye=at(road(m.s+lag),m.x+offset,h);
  const target=at(road(m.s+aim),m.x,1);
  const drone={eye,aim:Vnorm(Vsub(target,eye)),fov};
  a.eye28=eye;
  return [m,{...cam,mode:0,orbit:0,raise:0,zoom:1,drone,rear:false,roulette:rr,opponents:cars}]
 }
 function pair28(a,rec){
  const samples=new Map();
  for(const r of a.rows){
   const tick=r.tick28;
   if(tick<=360||tick>360+120*a.job.seconds||samples.has(tick))continue;
   samples.set(tick,[r.pose28,r.wakeInputHash28,r.wakeInputs28,r.wakeInput28,r.grouped28,r.wakeMs,r.gpu?.span,r.camera])
  }
  rec.wake28={shared:0,matched:0,rejected:0,timed:0,mean:null,span:null};
  maps28.push([rec,samples]);
  if(maps28.length<4)return;
  const runs=maps28;maps28=[];
  if(runs.some(([r])=>r.status!=='Complete'||r.resized||r.size.join()!==rec.size.join()))return;
  const valid=[];
  let shared=0,matched=0;
  for(const [tick,f] of runs[0][1]){
   const rows=runs.map(([,m])=>m.get(tick));
   if(!rows.every(Boolean))continue;
   shared++;
   // The same tyre inputs can drift ~1e-11 kg over the full heat.
   // The hash quantizes each event to 1e-8 kg. Bound the running sum too.
   if(!rows.every((r,i)=>r[4]===runs[i][0].settings.mode28&&r[7]===f[7]&&
    Math.abs(r[3]-f[3])<=1e-8&&[0,1,2].every(j=>Number.isFinite(r[j])&&r[j]===f[j])))continue;
   matched++;
   if(rows.every(r=>Number.isFinite(r[5])&&Number.isFinite(r[6])))valid.push(rows)
  }
  runs.forEach(([r],i)=>{
   const stats=rows=>summary(rows.map(t=>t[i][5]));
   const spans=summary(valid.map(t=>t[i][6]));
   const q=stats(valid);
   r.wake28={shared,matched,rejected:shared-matched,timed:q.n,mean:q.mean,p95:q.p95,span:spans.mean};
   names28.forEach((label,j)=>{
    const v=stats(valid.filter(t=>t[i][7]===label));
    r.wake28['shot'+j+'N']=v.n;r.wake28['shot'+j+'Ms']=v.mean
   })
  })
 }
 function report28(rows){
  const out=[];
  for(let i=0;i+3<rows.length;i+=4){
   const g=rows.slice(i,i+4),m=g[0].wake28;
   const mean=(k,a,b)=>m.timed?(g[a].wake28[k]+g[b].wake28[k])*.5:null;
   const delta=k=>m.timed?signed(mean(k,1,2)-mean(k,0,3)):'—';
   out.push([surfaces[g[0].settings.surface],m.shared,m.rejected,m.timed,fmt(mean('mean',0,3),3),fmt(mean('mean',1,2),3),delta('mean'),delta('span')])
  }
  return '<h3>Wake A/B · matched views</h3>'+
   (out.length?table(['Surface','Shared ticks','Rejected','Timed','R27 GPU','Grouped GPU','Δ wake','Δ frame GPU'],out):'')+
   '<p>Four complete runs at one resolution are required. Comparisons use the first draw at each shared tick with identical camera, car positions and tyre input history. GPU means in ms include only ticks timed in all four runs. Negative deltas favour Grouped. Blank readings indicate missing samples.</p>'+
   table(['Run','Air CPU / frame','Air CPU P95','Air GPU / frame','Chase GPU','Side GPU','In wake GPU','Upload KiB','Active cells'],rows.map(r=>{
    const m=r.wake28;
    return [r.id+' · '+r.value,fmt(r.wakeCpu.mean,3),fmt(r.wakeCpu.p95,3),fmt(r.wake.mean,3),...[0,1,2].map(j=>fmt(m['shot'+j+'Ms'],3)),fmt((r.metrics.wakeBytes.mean??NaN)/1024,1),fmt(r.metrics.wakeCells28.mean,0)]
   }))+'<p>Per-frame values use entire runs. Camera columns use matched GPU samples. CPU includes simulation, preparation and encoding. CPU and GPU overlap.</p>'
 }
