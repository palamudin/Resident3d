"""Connect Air Study transport to the WebGPU driver, retaining both reference paths."""
from pathlib import Path

def apply(s):
    def src(file):
        return Path(__file__).with_name(file).read_text()
    def edit(old,new,count=1):
        nonlocal s
        assert s.count(old)==count,(old,s.count(old))
        s=s.replace(old,new)
    # Retain the patch velocity already solved by the tyre force loop.
    edit('w.sideSpeed=side;w.scrub=Math.hypot(skidSpeed,side);',
         'w.airAlong=along;w.airSlip=-skidSpeed;w.sideSpeed=side;w.scrub=Math.hypot(skidSpeed,side);')
    for marker in ['w.load=w.travel=w.grip=w.slip=w.scrub=', 'w.load=w.slip=w.scrub=w.sideSpeed=', 'w.steer=w.set;w.spin=w.slip=', 'w.angle=(w.angle+w.spin*dt)%tau;w.slip=']:
        edit(marker,'w.airAlong=null;'+marker)
    edit('class Spray{',src('aircontacts.js')+'\nclass Spray{')
    marker='// World-space horizon cache. 16 m centres'
    edit(marker,src('airflow.js')+'\n'+marker)
    edit('const dust=new Spray(),particles=create','const dust=new RaceAir(),particles=create')
    for args,n in [('rr.active?rr.focus:car,gravel',1),('car,false',2)]:
        old='renderer.dust.tick('+args+',dt,elapsed'
        edit(old+')',old+',cam.air===0?-1:cam.graphics.wake)',n)
    edit('  const showAir=cam.air!==0&&!cam.inspect;', '''  dust.setMode(cam.air===0?-1:(g.wake??2));
  const wakeGatherMs=dust.gatherMS,wakeFlowMs=dust.flowMS;
  dust.gatherMS=dust.flowMS=0;
  const showAir=cam.air!==0&&!cam.inspect;''')
    edit('wakeMode:+fieldMode,airPixels:', '''wakeMode:g.wake??2,wakeBytes:field?.bytes??(airRect?count*32:0),
   ...(dust.mode===2?{wakeContacts:dust.contacts,wakeDeposits:dust.deposits,wakeMobile:dust.grams,
    wakeGatherMs,wakeFlowMs,wakeDebris:field?.debris??0}:{}),
   airPixels:''')
    edit('wakeNearCount:fieldMode?(field?.close||0)*16:', 'wakeNearCount:fieldMode?(field?.debris??0):')
    # An active wave changes subsequent releases, not airborne mass.
    edit("renderer.dust.clear();coating.set(m);","if(renderer.dust.mode!==2||coating.pulse?.reset)renderer.dust.clear();coating.set(m);")
    edit('renderer?.dust?.clear?.();','if(renderer?.dust?.mode!==2)renderer?.dust?.clear?.();',2)
    return s.replace(' / &nbsp; R17',' / &nbsp; R18.1')
