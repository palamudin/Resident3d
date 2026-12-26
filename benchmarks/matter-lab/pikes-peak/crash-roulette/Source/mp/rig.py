"""R16. Selective pass boundaries and a benchmark that spans many race settings."""
from pathlib import Path

def apply(s):
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(a[:98],s.count(a))
        s=s.replace(a,b)
    def src(ext):return Path(__file__).with_suffix(ext).read_text()
    edit('<section id="rrMenu"',src('.html')+'\n<section id="rrMenu"')
    edit('<div class="rrGuide">','<button id="rrProfileOpen">Benchmark &nbsp; / &nbsp; Tune your rig &nbsp; →</button><div class="rrGuide">')
    edit('<div id="benchStart">','<button id="rpFromBench">Crash Roulette &nbsp; / &nbsp; Tune your rig &nbsp; →</button><div id="benchStart">')
    edit('<div id="rrDeck"','<button id="rpF8">Capture next 30 s &nbsp; · &nbsp; F8</button><button id="rpReview" hidden>Run report &nbsp; →</button><div id="rrDeck"')
    edit('</head>','<style>'+src('.css')+'</style></head>')
    edit('<label>Surface detail<select id="mineralDetail">','<label>Contact Bed<select id="bedMode"><option value="1">Driven relief</option><option value="0">Base shading</option></select></label><label>Surface detail<select id="mineralDetail">')
    edit("choices.grade='colourGrade';","choices.bed='bedMode';choices.grade='colourGrade';")
    edit(' allowed.workers=[',' allowed.bed=[0,1];allowed.workers=[')
    edit("key==='workers'?-1:key==='scale'?100:","key==='bed'?1:key==='workers'?-1:key==='scale'?100:")
    edit('scale:cam.scale,resident:cam.graphics.resident','scale:cam.scale,bed:cam.graphics.bed,resident:cam.graphics.resident')
    edit(' const assets={};\n function diagnostic(e){',' '+src('.js')+'\n const assets={};\n function diagnostic(e){')
    edit("   if(rr.key(e))return;","   if(rigLab.key(e)||rr.key(e))return;")
    edit("   readPad();\n   if(!paused){","   if(!rigLab.lock)readPad();\n   if(!paused){")
    edit("   titleScreen();if(rrLaunch.room)$('rrRoom').value=rrLaunch.room.slice(0,36);rr.open()","""   titleScreen();if(rrLaunch.room)$('rrRoom').value=rrLaunch.room.slice(0,36);rr.open();
   if(!rrLaunch.room&&(params.get('roulette')==='bench'||location.hash==='#roulette=bench'))rigLab.open('rr')""")
    # Asynchronous pass timestamps. A crowded frame never writes beyond a query set.
    edit(' const limit=48,size=limit*8',' const limit=192,size=limit*8')
    edit("  const names=[];\n  function stamp(name){","""  const names=[],profile=!!row.probe;
  function stamp(name){
   if(names.length*2>=limit){row.query='overflow';return undefined}""")
    edit('    const count=names.length*2;','    const count=names.length*2;row.passCount=names.length;')
    edit('      const gpu={bounce:0,probe:0,mirror:0,deform:0,road:0,sky:0,shadows:0,scene:0,volume:0,march:0,post:0,meadow:0};',
         """      if(row.query==='overflow')return;
      const gpu=profile?{}:{bounce:0,probe:0,mirror:0,deform:0,road:0,sky:0,shadows:0,scene:0,volume:0,march:0,post:0,meadow:0,bed:0,peer:0};""")
    edit("       if(stage==='vehicleShadow'){","       if(!profile&&stage==='vehicleShadow'){")
    edit("      gpu.span=total;row.gpu=gpu;row.query='ok'","""      if(profile)gpu.gaps=Math.max(0,total-Object.values(gpu).reduce((a,b)=>a+b,0));
      gpu.span=total;row.gpu=gpu;row.query='ok'""")
    edit("   const gather=enc.beginRenderPass({label:'Diffuse first return',timestampWrites:timing?.stamp('bounce'),","   const gather=enc.beginRenderPass({label:'Diffuse first return',timestampWrites:timing?.stamp(timing.profile?'firstBounce':'bounce'),")
    edit('  return {stamp,\n   compute(enc,name)', '  return {stamp,profile,\n   compute(enc,name)')
    edit("   pass=begin(bindings[55],null,'probe');","   pass=begin(bindings[55],null,timing?.profile?'skyProbe':'probe');")
    edit('  const timing=clock?.(record);',"""  const timing=prof?.noQuery?null:clock?.(record);
  prof?.mark('prepare');""")
    edit('  drawCount=0;covered=0;','  const prof=record?.probe;\n  drawCount=0;covered=0;')
    edit('   vehicle.peerShape(enc,a,a.car.structure)','   vehicle.peerShape(timing?.compute(enc,\'peer\')||enc,a,a.car.structure)')
    edit("  const passes=refresh(timing?.compute(enc,'road')","""  prof?.mark('encodeCars');
  const passes=refresh(timing?.compute(enc,'road')""")
    edit('  const skyKey=cam.light+4*frame[163]+16*coating.mode;',"""  prof?.mark('encodeBed');
  const skyKey=cam.light+4*frame[163]+16*coating.mode;""")
    # Split the four existing relief dispatches without inserting extra compute passes.
    edit("enc.beginComputePass({label:pipelines[i].label})", "enc.beginComputePass({label:'Road / '+['formation','compaction','mineral','horizon'][i]})")
    edit("timestampWrites:stamp(name)","timestampWrites:stamp(profile&&name==='road'&&opts.label?.startsWith('Road / ')?opts.label.slice(7):name)")
    edit('  const bedTiles=underWheel.encode(',"""  prof?.mark('encodeRelief');
  const bedTiles=underWheel.encode(""")
    edit("   const cp=enc.beginComputePass({timestampWrites:timing?.stamp('volume')});",
        """   const traceDust=timing?.profile&&split;
   let cp=enc.beginComputePass({timestampWrites:timing?.stamp(traceDust?'airClear':'volume')});""")
    edit("clearWake(cp,16,12,64);seedWake(cp,count,2);lightWake(cp,16,12,64);cp.end();","""clearWake(cp,16,12,64);
   if(traceDust){cp.end();cp=enc.beginComputePass({timestampWrites:timing.stamp('airSeed')})}
   seedWake(cp,count,2);
   if(traceDust){cp.end();cp=enc.beginComputePass({timestampWrites:timing.stamp('airLight')})}
   lightWake(cp,16,12,64);cp.end();""")
    # Load the same color and depth attachments when isolating independent batches.
    edit('  function drawSet(pass){',"""  const split=!!(prof?.split&&timing);
  function resumeScene(pass,stage){
   pass.end();
   return enc.beginRenderPass({label:'Roulette · '+stage,timestampWrites:timing.stamp(stage),
    colorAttachments:[{view:color.createView(),loadOp:'load',storeOp:'store'}],
    depthStencilAttachment:{view:depth.createView(),depthLoadOp:'load',depthStoreOp:'store'}})
  }
  function drawSet(pass){
   const isolate=split&&!rearPass;""")
    car='   if(!rearPass&&!cam.rear&&(cam.drone||cam.inspect||cam.mode!==2)){'
    edit(car,"   if(isolate){pass=resumeScene(pass,'cars');scene.use(pass)}\n"+car)
    edit('   if(cam.roulette){\n    for(let i=0;i<2;i++){',"""   if(cam.roulette&&cam.roulette.skinFX!==false){
    if(isolate&&(liveVinyl||peers.some(a=>a.peel)))pass=resumeScene(pass,'vinyl');
    for(let i=0;i<2;i++){""")
    edit('  if(!c.vinyl||c.rrKit==null)return 0;','  if(!c.vinyl||c.rrKit==null||kitClock===undefined)return 0;')
    edit('  kitClock=cam.roulette?.time;','  kitClock=cam.roulette?.skinFX===false?undefined:cam.roulette?.time;')
    edit('  const pulse=updateFronts(frame,car,cam,gravel,time,dt,p,eye);',"""  const pulse=updateFronts(frame,car,cam,gravel,time,cam.roulette?.frontFX===false?0:dt,p,eye);""")
    for old,stage in [('   (underWheel.live?bedFace:fine).use(pass);','fine'),('   if(!rearPass){chips.use(pass);','chips'),
                      ('   if(!rearPass&&treeDistance)drawCount+=pines.draw','pine'),
                      ('   grove.use(pass);pass.setVertexBuffer(0,forest.buf);','grove'),('    const {blade,botany,args,index}=meadow;','blades')]:
        edit(old,"   if(isolate"+('&&treeDistance' if stage=='pine' else '')+")pass=resumeScene(pass,'"+stage+"');\n"+old)
    edit("if(isolate)pass=resumeScene(pass,'fine');","if(isolate)pass=resumeScene(pass,underWheel.live?'columns':'fine');")
    edit("    fine.use(pass);\n    for(let tile of tiles){","    if(isolate){pass=resumeScene(pass,'fine');pass.setIndexBuffer(fineIndex,'uint32')}\n    fine.use(pass);\n    for(let tile of tiles){")
    edit('    if(!was&&c.crashing||c.chassisJ-before', "    meter?.mark('vehicles');\n    if(!was&&c.crashing||c.chassisJ-before")
    edit('    const c=d.c,elapsed=t-d.result,was=c.crashing', "    meter?.mark('rules');\n    const c=d.c,elapsed=t-d.result,was=c.crashing")
    edit("  if(net&&!net.tick(cmd)){remember();return}", """  if(net){
   r.probe?.mark('rules');
   const host=net.tick(cmd);r.probe?.mark('network');
   if(!host){remember();return}
  }""")
    edit('   collect(d,d.before);',"   meter?.mark('tracks');collect(d,d.before);meter?.mark('pickups');")
    edit("  if(r.again&&t>=r.again)", "  if(r.again&&meter?.job.mode==='heat')return;\n  if(r.again&&t>=r.again)")
    edit("   race.show(now,delta);\n   memory.tick(now);","""   race.show(now,delta);
   rr.probe?.mark('camera');memory.tick(now);rr.probe?.mark('memory');""")
    edit("     if(!linked){rainPass.use(pass);linked=true}","     if(!linked){if(isolate)pass=resumeScene(pass,'rain');rainPass.use(pass);linked=true}")
    edit('   }\n  }\n  if(plan.mode){\n   const partial=plan.mode===2;',"""   }
   return pass
  }
  if(plan.mode){
   const partial=plan.mode===2;""")
    edit("  pass=begin(color.createView(),depth,'scene');\n  drawSet(pass);skyg.use(pass);pass.draw(3);","""  prof?.mark('encodeShadow');
  pass=begin(color.createView(),depth,split?'terrain':'scene');
  pass=drawSet(pass);
  if(split)pass=resumeScene(pass,'dome');
  skyg.use(pass);pass.draw(3);
  if(split)pass=resumeScene(pass,'props');""")
    edit("  if(airRect){\n   const traceDust", """  prof?.mark('encodeScene');
  if(prof){prof.count('rivals',peers.filter(a=>a.main).length);prof.count('airPixels',airRect?airRect[2]*airRect[3]:0)}
  if(airRect){
   const traceDust""")
    edit('  timing?.resolve(enc);',"""  prof?.mark('encodeFX');
  timing?.resolve(enc);""")
    edit('  timing?.read();',"""  timing?.read();
  prof?.mark('submitCPU');""")
    edit("scene:'Scene',probe:'Canopy probe'","scene:'Scene',bed:'Contact Bed',peer:'Rivals',probe:'Canopy probe'")
    edit("const stages=['span','road','shadows','mirror','scene','volume','march','post','sky','deform','probe','bounce'];","const stages=['span','road','shadows','mirror','scene','volume','march','post','sky','deform','probe','bounce','bed','peer'];")
    # Keep the original decision cadence outside timed AI comparisons.
    edit('   a.warning=warning;\n   // Lift on an announced change.',"""   if(race.probe){
    race.probe.mark('bots');race.probe.count('plans');
    race.probe.count(a.kind==null?'planNew':a.kind!==kind?'planWeather':a.kit!==d.kit?'planKit':warning!==a.warning?'planWarning':'planPeriodic')
   }
   a.warning=warning;
   // Lift on an announced change.""")
    edit('a.kit=d.kit;a.plan=t+.082;', 'a.kit=d.kit;a.plan=t+(race.probe?.aiInterval??.082);')
    edit("   a.pace=pace;\n }\n // Slew", """   a.pace=pace;race.probe?.mark('planning');
 }
 // Slew""")
    edit('  if(v<.62)return;\n  for(const [c,o]',"""  if(v<.62)return;
  r.probe?.count('contacts');
  for(const [c,o]""")
    edit(';if(!animate)c.vinyl=null;',";if(animate&&c.rrKit!==k)r.probe?.count('kitSwaps');if(!animate)c.vinyl=null;")
    edit('  const driver=r.drivers.find(d=>d.id===r.author)?.c;',"""  r.probe?.count('waves');
  const driver=r.drivers.find(d=>d.id===r.author)?.c;""")
    edit('  const t=r.time=++r.tick/120;','  const t=r.time=++r.tick/120;const meter=r.probe;')
    edit('  if(r.warning>=0&&t>=r.pendingAt){','  if(meter?.planned)meter.script(r);\n  else if(r.warning>=0&&t>=r.pendingAt){')
    edit('   if(d.use&&d.held>=0&&r.warning<0', '   if(!meter?.planned&&d.use&&d.held>=0&&r.warning<0')
    edit('   const input=d.bot>=0?rrBot(d,r,h):d===r.local?cmd:d.remote||{brake:1,auto:true};',"""   meter?.mark('rules');
   const input=d.bot>=0?rrBot(d,r,h):d===r.local?cmd:d.remote||{brake:1,auto:true};
   if(meter&&d.bot>=0){meter.count('botCalls');meter.mark('bots')}""")
    edit('   if(t>=d.until)c.step(h,input,listen,r.base);',"""   if(t>=d.until)c.step(h,input,listen,r.base);
   meter?.mark('vehicles');""")
    edit('  Car.pair(moving,r.tick,hit);',"""  meter?.mark('rules');
  Car.pair(moving,r.tick,hit);
  meter?.mark('pair');meter?.count('pairs',moving.length*(moving.length-1)/2);""")
    edit('  road.stepObstacles(h);coating.tick(h);',"  road.stepObstacles(h);coating.tick(h);meter?.mark('rules');")
    edit('  for(const d of finishers){\n   d.done=true;',"""  meter?.mark('tracks');
  for(const d of finishers){
   d.done=true;""")
    edit("   const frameBegin=performance.now();let ticks=0;", "   const frameBegin=performance.now();let ticks=0;rigLab.begin(frameBegin);")
    edit('     if(race.active)race.step(input);else car.step(dt,input,road,gravel);',"""     rr.probe?.mark('tick');
     if(race.active)race.step(input);else car.step(dt,input,road,gravel);rr.probe?.mark('rules');""")
    edit('     renderer.dust.tick(rr.active?rr.focus:car,gravel,dt,elapsed);',"     renderer.dust.tick(rr.active?rr.focus:car,gravel,dt,elapsed);rr.probe?.mark('dust');")
    edit('    updateMotor(delta)\n   }\n   race.show(now,delta);',"""    rr.probe?.mark('tick');updateMotor(delta);rr.probe?.mark('audio')
   }
   race.show(now,delta);""")
    edit('   const row=(started||cam.drone)&&!paused?pace.next(', '   const row=(started||cam.drone)&&!paused?rigLab.active?rigLab.next(now,ticks,busy):pace.next(')
    edit('    try{stats=renderer.render(context?.getCurrentTexture()',"""    if(row?.probe)[model,lens]=rigLab.lens(model,lens);
    try{stats=renderer.render(context?.getCurrentTexture()""")
    edit('    drawTime=0;prevDraw=now;redraw=false;',"""    if(row?.probe&&!hasGPU)row.probe.mark('lite');
    drawTime=0;prevDraw=now;redraw=false;""")
    edit('    if(row&&pace.record(row,submitStart,',"""    if(row?.probe)rigLab.record(row,model,lens,hasGPU,w,h,stats,renderer.dust.air.length);
    else if(row&&pace.record(row,submitStart,""")
    edit("  photo?.close();failed=true;reason='WebGPU runtime failure", "  if(rigLab.active)rigLab.stop();photo?.close();failed=true;reason='WebGPU runtime failure")
    return s
