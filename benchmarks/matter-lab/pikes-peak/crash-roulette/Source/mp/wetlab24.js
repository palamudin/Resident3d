 const wetPanel=$('wetLab');
 let meterTime=-1,waterSlow=false,waterView=0,previousLitres=0,previousAir=0;
 function labEnabled(){
  return wetTest&&ready&&!home&&!race.active&&!examining&&!selecting&&!rigLab.active&&!pace.running&&freeDrive
 }
 if(wetTest){
  function profile(i){
   for(let n=0;n<3;n++)$('wet'+n).setAttribute('aria-pressed',i===n)
  }
  profile(roadWater.profile);
  for(let n=0;n<3;n++)$('wet'+n).onclick=()=>{
   if(!labEnabled())return;
   if(coating.mode!==1)changeLayer(1,gravel);
   roadWater.setProfile(n);coating.clear(false);coating.clear(true);
   renderer.dust.clear();meterTime=-1;profile(n)
  };
  $('waterReset').onclick=()=>{
   if(!labEnabled())return;
   if(cam.drone)flight(false);
   if(coating.mode!==1)changeLayer(1,gravel);
   coating.clear(gravel);
   meterTime=-1;carry=0;
   const restoreView=waterView;
   reset(lim(+params.get('s')||0,0,END),false,params.has('downhill')||params.get('dir')==='down'?-1:1);
   waterView=restoreView;demo(true,true)
  };
  $('waterSpeed').onclick=()=>{
   waterSlow=!waterSlow;$('waterSpeed').setAttribute('aria-pressed',waterSlow)
  };
  $('waterCam').onclick=()=>{
   const next=(waterView+1)%3;lensMode(0,true);waterView=next
  };
  $('waterFold').onclick=()=>{
   const state=$('waterBody').hidden=!$('waterBody').hidden;
   wetPanel.classList.toggle('compact',state);$('waterFold').setAttribute('aria-expanded',!state);
   label('waterFold',state?'+':'−')
  };
 }
 function waterLens(lens,c){
  if(!waterView||!hasGPU||cam.drone||lookingBack()||!labEnabled()||c.off)return lens;
  const high=waterView===2;
  const side=Math.cos(c.yaw),fwd=Math.sin(c.yaw);
  const pos=(z,x,h)=>at(road(lim(c.s+side*z-fwd*x,0,END)),c.x+side*x+fwd*z,h);
  const eye=high?pos(-4.25,-1.06,4.1):pos(-3.02,-3.36,.56);
  eye[1]=Math.max(eye[1],ground(eye[0],eye[2])+.21);
  const aim=Vnorm(Vsub(high?pos(-1.41,0,.0):pos(-1.16,-.91,.25),eye));
  return {...lens,mode:0,drone:{eye,aim,fov:high?47:39}}
 }
 function showWater(){
  const visible=labEnabled()&&!paused&&!cam.drone&&hud;
  wetPanel.hidden=!visible;
  if(!visible||$('waterBody').hidden)return;
  if(elapsed>=meterTime&&elapsed-meterTime<.085)return;
  const a=roadWater.account,t=elapsed-meterTime;
  const rate=(v,prev)=>meterTime<0||t<=0||v<prev?'0.00':((v-prev)/t).toFixed(2);
  label('waterMoved',rate(a.moved,previousLitres));label('waterAir',rate(a.spray,previousAir));
  meterTime=elapsed;previousLitres=a.moved;previousAir=a.spray;
  const wet=coating.mode===1;
  label('waterDriver',wet?(pilot?'Demo':'Manual'):layers[coating.mode]);
  label('waterCam',waterView?['','Splash','High'][waterView]:cam.mode?'Reset cam':'Chase');
  $('waterCam').disabled=!hasGPU;
  if(!hasGPU)label('waterHint','Lite view · WebGPU adds sheets and droplets');
  for(let i=0;i<4;i++){
   const w=car.wheels[i],open=trailOpen(w,w.contact?.active?w.contact:null);
   const v=wet&&!open&&!car.off?1000*(w.layer||0):0;
   label('level'+i,v.toFixed(2)+' mm')
  }
  // Cross-section just aft of the rear axle. Both traces read road space.
  const ctx=$('wakePlot').getContext('2d'),ss=car.s-2.05*Math.cos(car.yaw),x=car.x-2.05*Math.sin(car.yaw);
  ctx.clearRect(0,0,480,86);ctx.fillStyle='#ffffff1a';
  for(let j=2;j<=82;j+=40)ctx.fillRect(0,j,480,1);
  for(let rest=0;rest<2;rest++){
   ctx.beginPath();
   for(let i=0;i<=120;i++){
    const xx=x+(i-60)*.033;
    const h=wet?roadWater.level(ss,xx,gravel,rest?0:coating.sample(ss,xx,gravel))*(1-smooth(5.45,5.95,Math.abs(xx))):0;
    ctx.lineTo(i*4,82-Math.min(82,10000*h))
   }
   ctx.lineWidth=rest?2:3;ctx.strokeStyle=rest?'#ffe0ba':'#75e6ff';
   ctx.setLineDash(rest?[6,7]:[]);ctx.stroke();
   if(!rest){
    ctx.lineTo(480,84);ctx.lineTo(0,84);ctx.closePath();
    ctx.fillStyle='#58cde24f';ctx.fill()
   }
  }
 }

