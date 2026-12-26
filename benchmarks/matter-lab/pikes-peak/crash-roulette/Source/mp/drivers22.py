"""Resolve Roulette tactics, the selected driver's HUD and tyre audio locally."""

def apply(s):
    def edit(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    # Each driver still has its own planning clock, skill table and warning
    # forecast. A front crossing reuses the existing planWeather invalidation.
    edit(""" const mode=race.cover??coating.mode,base=!!race.base;
 const kind=mode===0?+base:mode===1?2:mode===4?3:mode===6?5:4;
 const kit=c.kit||Car.fitment(base,mode,c);""",
         """ const contact22=c.localKey22,local22=contact22!=null&&contact22>=0;
 const mode=local22?contact22>>1:race.cover??coating.mode,base=local22?!!(contact22&1):!!race.base;
 const kind=d.surface22??(mode===0?+base:mode===1?2:mode===4?3:mode===6?5:4);
 // A new contact can arrive before this tick's first suspension update.
 const kit=local22?Car.fitment(base,mode,c):c.kit||Car.fitment(base,mode,c);""")
    edit('if(abs(gap)<23&&b.kit===kind)threat++;',
         'if(abs(gap)<23&&b.kit===(b.surface22??kind))threat++;')
    edit('delta+fit(target.kit,kind)-fit(target.kit,d.held)',
         'delta+fit(target.kit,target.surface22??kind)-fit(target.kit,d.held)')

    # The expiry clock belongs to the announced destination. Until the wave
    # reaches this car its current surface must not display that countdown.
    edit("""  label('rrRoad',roads[r.surface]+(r.expiry>t&&t>0?'   '+(r.expiry-t).toFixed(1)+'s':''));
  const fit=fitLevel(Car.affinity(d.kit,r.surface));""",
         """  const here22=d.surface22??r.surface;
  label('rrRoad',roads[here22]+(here22===r.surface&&r.expiry>t&&t>0?'   '+(r.expiry-t).toFixed(1)+'s':''));
  const fit=fitLevel(Car.affinity(d.kit,here22));""")
    edit("$('rrRoad').style.borderColor=colors[r.surface];",
         "$('rrRoad').style.borderColor=colors[here22];")
    edit('Car.affinity(o.value,r.warning>=0?r.warning:r.surface)',
         'Car.affinity(o.value,r.warning>=0?r.warning:here22)')

    # The focused car owns tyre, grit, rain and wheel-arch sound. Rival audio
    # contains engine loops only. Keep the normal mixer path outside Roulette.
    edit('    update(car,gravel,dt,paused,muted,inCar=false) {',
         '    update(car,gravel,dt,paused,muted,inCar=false,contact22=null) {')
    edit("      const cover=typeof coating==='undefined'?0:coating.mode;",
         """      const local22=contact22!=null&&contact22>=0;
      if(local22)gravel=!!(contact22&1);
      const cover=local22?contact22>>1:typeof coating==='undefined'?0:coating.mode;""")
    edit('   motor.update(rr.active?rr.focus:car,gravel,delta,paused||!!cam.drone&&!pilot,muted,!(rr.active&&rr.view)&&!cam.drone&&cam.mode===7&&!lookingBack())',
         """   const listener22=rr.active?rr.focus:car;
   motor.update(listener22,gravel,delta,paused||!!cam.drone&&!pilot,muted,!(rr.active&&rr.view)&&!cam.drone&&cam.mode===7&&!lookingBack(),rr.active?listener22.localKey22:null)""")
    return s
