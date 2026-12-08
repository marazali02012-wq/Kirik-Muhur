"""Avoid accepting a zero-length hunt approach on the wrong bank."""
import hashlib, sys
from pathlib import Path
a,b=map(Path,sys.argv[1:]);s=a.read_bytes()
assert hashlib.sha256(s).hexdigest() in {
 '5c3e74f83f4eb9a062254fc4c30bd6399d2790b2bc09fb24972d3d9b018f2c80',
 'cf1d61cef21770a8ab49f8763b03edc9594156b60ac0055e0b89404835341198',
}, 'Unexpected input candidate'
old=b'   if(!goTo(aim))state.navDelay=.4;else state.navDelay=.75;'
new=b'''   // A blocked stand-off point can snap back to this bank and goTo calls that "arrived".
   // Only in that no-progress case, route to the live enemy through the ordinary nav grid.
   const snapped=blocked(state.zone,aim.x,aim.y)?km325Walkable(aim):aim;
   const chase=snapped!==aim&&dist(p,snapped)<=27&&dist(p,target)>p.attackRange?target:aim;
   if(!goTo(chase))state.navDelay=.4;else state.navDelay=.75;'''
assert s.count(old)==1
out=s.replace(old,new,1);assert out.replace(new,old,1)==s
b.write_bytes(out);print(hashlib.sha256(out).hexdigest())
