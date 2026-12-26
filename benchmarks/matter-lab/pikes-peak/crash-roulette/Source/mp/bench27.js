// Main driving, home benchmark and ordinary races use this profile.
// Historical tests pin their own flags. No profile changes simulation.
const profile27=new URLSearchParams(globalThis.location?.search||'').get('render27');
const default27=(()=>{
 const base=profile27==='r25',old=profile27==='r26',legacy=base||old;
 const only=['space','grass','shade'].includes(profile27);
 const on=k=>+(!legacy&&(!only||k===profile27));
 return {space27:on('space'),grass27:on('grass'),shade27:on('shade'),
  grass26:+(old||on('grass')),road26:+old,
  label:legacy?profile27.toUpperCase():only?'R25 + '+profile27:'R27'}
})();
const counters27=['space27','shade27','grass27','spaceNodes27','spaceLeaves27','spaceExact27','spaceInside27','spaceRefresh27','spaceFront27','spaceGroups27','spaceSelectMs27','grassCandidates27','grassGroups27','grassSkipped27','grassShortlist27'];
function countGrass27(row,s,unique){
 if(unique&&s.grassCandidates27!=null){
  row.grassShortlist27=s.grass27?s.grassCandidates27/64:0;
 }else row.grassShortlist27=row.grassCandidates27=row.grassSkipped27=row.grassGroups27=undefined
}
