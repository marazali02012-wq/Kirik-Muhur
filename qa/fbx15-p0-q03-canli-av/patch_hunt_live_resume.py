"""In a hunt region, release the portal route to live-target pursuit."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:3]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=="a9613c57a06c85c624c926097a3d291ebd504e808ff280f6a05f2854b90abfe2"
a=""" const here=state.zone===dest.zone,waypoint=here?dest:mapRoutePortal(state.zone,dest.zone);
 if(here&&dist(state.player,dest)<"""
z=""" const here=state.zone===dest.zone,waypoint=here?dest:mapRoutePortal(state.zone,dest.zone);
 // A spawn is a cross-zone hint, not a same-zone combat target.
 if(here&&state.km3125Side&&dest.id==='sq-'+state.km3125Side){
  const q=KM327_SIDE.find(q=>q.id===state.km3125Side);
  if(q?.kind==='hunt'&&km327Status(q)==='active'&&km3140SideZone(q)===dest.zone){
   state.mapRoute=null;moveTarget=null;path=[];state.navDelay=0;return;
  }
 }
 if(here&&dist(state.player,dest)<"""
a,z=a.encode(),z.encode();assert b.count(a)==1
r=b.replace(a,z);assert r.replace(z,a)==b
dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(r);print(hashlib.sha256(r).hexdigest(),len(r))
