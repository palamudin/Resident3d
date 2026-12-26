"""Keep terrain behind the opaque road during livery changes.

R22 uses the final opaque depth for the paint and its emissive particles.
0 restores R21. 1 changes submission order only. 2 also specializes road
shading. R20 and R21 explicit comparisons keep their old controls.
"""
def apply(s):
    def edit(old,new,n=1):
        nonlocal s
        assert s.count(old)==n,(old,s.count(old))
        s=s.replace(old,new)
    edit("book={build:'R21',","book={build:'R22',")
    edit(" / &nbsp; R21<"," / &nbsp; R22<",2)
    edit('  if(resident21)frame[141]=-1-frame[141];','''  if(resident21)frame[141]=-1-frame[141];
  // The experimental fragment pipeline is opt-in in the three-way test.
  const isolate22=resident21&&g.resident21==null?(g.isolate22??1):0;
  const specialRoad22=isolate22===2;''')
    edit('  const earlyTerrain21=resident21&&!(cam.roulette&&cam.roulette.skinFX!==false&&((liveVinyl&&!rigCam.inCar)||peers.some(a=>a.peel&&a.main)));','''  const hasPeel22=!!(cam.roulette&&cam.roulette.skinFX!==false&&((liveVinyl&&!rigCam.inCar)||peers.some(a=>a.peel&&a.main)));
  const earlyTerrain21=resident21&&(isolate22!==0||!hasPeel22);''')
    start=s.index('   if(cam.roulette&&cam.roulette.skinFX!==false){',s.index('function submitGround21()'))
    end=s.index("   if(isolate)pass=resumeScene(pass,underWheel.live?",start)
    # The mirror keeps its existing order and per-view visibility test.
    # Submit the two effect passes once, in their original relative order.
    old=s[start:end]
    assert old.count('vehicle.peel(')==2
    edit(old,'''   const latePeel22=isolate22!==0&&!rearPass;
   function drawPeel22(){
'''+''.join(' '+line+'\n' for line in old.splitlines())+'''   }
   if(!latePeel22)drawPeel22();
''')
    edit('   if(deferGround&&earlyTerrain21)submitGround21();','''   if(deferGround&&earlyTerrain21)submitGround21();
   // Paint writes depth. Its glow blends over the nearest solid surface,
   // including the road when a particle passes above it.
   if(latePeel22&&hasPeel22)drawPeel22();''')
    edit('   resident21:+resident21,earlyTerrain21:', '   isolate22,resident21:+resident21,earlyTerrain21:')
    return s
