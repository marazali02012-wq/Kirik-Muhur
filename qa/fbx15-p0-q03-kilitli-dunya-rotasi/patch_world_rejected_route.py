"""Do not switch away from a tracked task until a manual world route is valid."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:3]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=="e3f2d4137424221be1f775296cf30519788404b13455eccc05d85f5d6875c7a0"
a="""function startWorldRoute(){state.km3130Train=false;state.km3125Side=null;const z=worldSelectedZone,p=WORLD_GRAPH[z].points.find(x=>x.id===worldSelectedPoint);if(!p)return;if(!km326Unlocked(z)){notify('🔒 '+names[z]+' kilitli: '+KM326_UNLOCK_TEXT[z]);return}
 
 km3156Resume();"""
z="""function startWorldRoute(){const z=worldSelectedZone,p=WORLD_GRAPH[z].points.find(x=>x.id===worldSelectedPoint);if(!p)return;if(!km326Unlocked(z)){notify('🔒 '+names[z]+' kilitli: '+KM326_UNLOCK_TEXT[z]);return}
 // Only a valid manual route supersedes an active quest or training route.
 state.km3130Train=false;state.km3125Side=null;km3156Resume();"""
a,z=a.encode(),z.encode();assert b.count(a)==1
r=b.replace(a,z);assert r.replace(z,a)==b
dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(r);print(hashlib.sha256(r).hexdigest(),len(r))
