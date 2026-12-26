"""Pair the original and cached road paths in the scripted Director race."""
def apply(s):
    def edit(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    # Index 7 is a separate pair. Keep the sweep and all existing URL plans intact.
    edit('<option>Dust · R17 vs R18.1</option>', '<option>Dust · R17 vs R18.1</option><option>Road cache · R19 vs R20</option>')
    edit("if(params.get('test')==='dust')$('rpPlan').selectedIndex=6;",
         """if(params.get('test')==='dust')$('rpPlan').selectedIndex=6;
 if(params.get('test')==='roadcache')$('rpPlan').selectedIndex=7;""")
    edit('  if(plan===5){', """  if(plan===7){
   if(hasGPU)for(const roadCache of [0,1]){
    push('Road cache','roadCache',roadCache?'R20 · Cached':'R19 · Direct',{...c,shot:1,roadCache,timing:0},30,'six')
   }
  }else if(plan===5){""")
    edit("$('rpCameraBox').hidden=auto;", "$('rpCameraBox').hidden=auto||p===7;")
    edit("$('rpDetail').disabled=!supports()||p===5;", """$('rpDetail').disabled=!supports()||p===5||p===7;
  $('rpDetail').parentElement.hidden=p===7;""")
    edit("  label('rpAbout',jobs[0]", """  label('rpAbout',p===7?'Two 30-second Director runs on six surfaces. Both start with the same seven cars and a three-second warm-up. The first uses direct road shading and the second uses the road cache.':jobs[0]""")
    edit("  label('rpMethod',p===5?", """  label('rpMethod',p===7?(supports()?'Detailed GPU timing. ':'CPU and frame pacing only. ')+'Choose Apex to match the 1440p test. The report isolates car 2 in the Impact shot from 14.750 to 17.375 seconds, including the rain to mud transition.':p===5?""")
    edit("!live&&idx('Plan')===5?'Overhead':", "!live&&idx('Plan')===5?'Overhead':!live&&idx('Plan')===7?'Detailed':")
    # graphics() rebuilds detail from the persistent settings whitelist. Add
    # this temporary selector afterwards and leave that whitelist untouched.
    edit('graphics(c,false);cam.light=c.sun;', """graphics(c,false);
   if(job.key==='roadCache')cam.graphics.roadCache=c.roadCache;
   cam.light=c.sun;""")
    edit('graphics(saved,false);cam.light=saved.sun;', '''graphics(saved,false);
   if(saved.roadCache!=null)cam.graphics.roadCache=saved.roadCache;
   cam.light=saved.sun;''')
    # In the A/B only, advance the same Director on the scripted clock.
    # The presentation clock can skip a callback or cross the age threshold
    # with slightly different floating-point rounding between two runs.
    # Sample the previous pose just as a 120 Hz draw does after its tick.
    edit('  a.script=script;rr.probe=a;', '''  if(job.key==='roadCache'){
   a.stepShot=()=>{
    a.tickingCamera=true;
    rr.sectors.show(rr.time);rr.director.update(1/120);
    a.tickingCamera=false;
    a.mark('camera')
   }
  }
  a.script=script;rr.probe=a;''')
    edit("cam.graphics.wake);rr.probe?.mark('dust');", "cam.graphics.wake);rr.probe?.mark('dust');rr.probe?.stepShot?.();")
    edit('  r.sectors.show(r.time);', '  if(!r.probe?.stepShot)r.sectors.show(r.time);')
    edit('if(r.view&&!paused)director.update(dt);', 'if(r.view&&!paused&&!r.probe?.stepShot)director.update(dt);')
    edit('?.view(carry*120)??c', '?.view(r.probe?.tickingCamera?0:carry*120)??c')
    edit('  age+=dt;direct(now);last=now;', '''  age+=dt;
  if(race.probe?.tickingCamera)age=Math.round(age*120)/120;
  direct(now);last=now;''')
    # Use the scheduled origin, independent of the first submitted frame.
    # The time window, camera and focus must all match. Expose missing samples
    # instead of substituting zeroes on systems without timestamp queries.
    edit(' function statsFor(list){', """ function impactStats(rows){
  const from=1770,to=2085,tick=r=>Math.round(r.time*120)-180;
  const window=rows.filter(r=>tick(r)>=from&&tick(r)<to);
  const hits=window.filter(r=>r.camera==='Impact'&&r.driver===2);
  const gpu=summary(hits.map(r=>r.gpu?.span)),fine=summary(hits.map(r=>r.gpu?.fine));
  return {from:from/120,to:to/120,camera:'Impact',focus:2,
   windowFrames:window.length,frames:hits.length,ticks:new Set(hits.map(tick)).size,windowTicks:to-from,
   cpu:summary(hits.map(r=>r.cpu)),gpu,fine,
   skipped:sum(hits.map(r=>r.queued)),gpuMissed:gpu.n?hits.filter(r=>r.gpu?.span>budget).length:null}
 }
 function statsFor(list){""")
    edit('    const data=statsFor(a.rows);', """    const data=statsFor(a.rows);
    if(a.job.key==='roadCache')data.impact=impactStats(a.rows);""")
    edit("  }else if(tab===1){", """   if(a.impact){
    s+='<h3>Impact · car 2 &nbsp; / &nbsp; 14.750–17.375 s</h3>'+
     table(['Road path','Frames','Ticks','Skips','CPU mean','CPU P95','GPU mean','GPU P95','Over budget','Near road','GPU / road N'],rows.map(v=>{
      const q=v.impact;
      return [v.value,q.frames+' / '+q.windowFrames,q.ticks+' / '+q.windowTicks,q.skipped,fmt(q.cpu.mean,3),fmt(q.cpu.p95,3),fmt(q.gpu.mean,3),fmt(q.gpu.p95,3),q.gpuMissed??'—',fmt(q.fine.mean,3),q.gpu.n+' / '+q.fine.n]
     }))+'<p>Times in ms. Frames count the matching view within the scripted window. Ticks count distinct simulation steps seen. Over budget counts timed GPU spans. Near road is the mean of its timed samples. Check sample counts before comparing the two paths.</p>'
   }
  }else if(tab===1){""")
    edit("Camera and surface stay fixed within a graphics feature. AI changes can alter the racing line.", """'+(a.impact?'Both runs follow the same Director sequence.':'Camera and surface stay fixed within a graphics feature. AI changes can alter the racing line.')+'""")
    edit("   for(const k of wakeMetrics){o[k+'_mean']", """   if(r.impact){
    const q=r.impact;
    Object.assign(o,{setting_roadCache:r.settings.roadCache,impact_frames:q.frames,impact_window_frames:q.windowFrames,
     impact_ticks:q.ticks,impact_window_ticks:q.windowTicks,impact_skips:q.skipped,impact_gpu_over_budget:q.gpuMissed,
     impact_cpu_n:q.cpu.n,impact_cpu_mean_ms:q.cpu.mean,impact_cpu_p95_ms:q.cpu.p95,
     impact_gpu_n:q.gpu.n,impact_gpu_mean_ms:q.gpu.mean,impact_gpu_p95_ms:q.gpu.p95,
     impact_fine_n:q.fine.n,impact_fine_mean_ms:q.fine.mean})
   }
   for(const k of wakeMetrics){o[k+'_mean']""")
    return s
