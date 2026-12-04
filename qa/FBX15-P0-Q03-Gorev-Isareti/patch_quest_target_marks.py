"""Use legitimate current quest targets for the two map displays, without changing navigation."""
import hashlib,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:3]);base=src.read_bytes()
assert hashlib.sha256(base).hexdigest()=="aa99807c02dfd72bd02ca246d8d66d9c951f364c51b458c637e330e66cfdc0e1"
a=""" const sp=(KM326_SPAWNS[m.zone]||[]).find(x=>x.type===m.id);return {zone:m.zone,x:sp?sp.x:820,y:sp?sp.y:525};
}
function stopMissionMovement()"""
b=""" return kmQ03HuntMarker(m.zone,m.id,state.questPhase==='hunt');
}
// Mark the selected matching opponent, otherwise the nearest living target.
// The configured spawn is a region waypoint, not a live mark in an empty hunt.
function kmQ03HuntMarker(zone,type,active){
 if(state.zone===zone){
  const p=state.player;let best=null,d=Infinity;
  for(const e of state.enemies){
   if(e.dead||e.hp<=0||e.type!==type)continue;
   if(e.id===state.targetId)return {zone,x:e.x,y:e.y};
   const k=(e.x-p.x)**2+(e.y-p.y)**2;
   if(k<d){best=e;d=k;}
  }
  if(best)return {zone,x:best.x,y:best.y};
  if(active)return null;
 }
 const point=(KM326_SPAWNS[zone]||[]).find(e=>e.type===type);
 return point?{zone,x:point.x,y:point.y}:null;
}
function stopMissionMovement()"""
c="""const z=km3140SideZone(q),e=state.zone===z?state.enemies.filter(e=>!e.dead&&e.type===q.target).sort((a,b)=>dist(a,state.player)-dist(b,state.player))[0]:null,p=e||(KM326_SPAWNS[z]||[]).find(e=>e.type===q.target);return p?{zone:z,x:p.x,y:p.y}:null;}
 if(!km3140MainAllowed()||(km3139StoryDone()&&state.questPhase==='ready'))return null;"""
d="""return kmQ03HuntMarker(km3140SideZone(q),q.target,true);}
 if(!km3140MainAllowed()||km3130Gate()||(km3139StoryDone()&&state.questPhase==='ready'))return null;"""
result=base
for f,g in ((a,b),(c,d)):
 assert result.count(f.encode())==1;result=result.replace(f.encode(),g.encode())
r=result
for f,g in ((c,d),(a,b)):r=r.replace(g.encode(),f.encode())
assert r==base
dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(result);print(hashlib.sha256(result).hexdigest(),len(result))
