"""Hash-gated FBX15 P0 patch: draw the final HP/MP/XP once when an instance ends.

Root cause: km388Finish pauses the game in the same tick as the killing blow. The HUD
meters are written only by syncUI(), so the result modal opened above the last
pre-hit HP (e.g. 237/237 while state.player.hp was 0). One syncUI() call at the end
state fixes loss, timeout and victory for XP and boss/tower/world instances.
usage: python3 patch_pve_hud.py <base c22315f4… index.html> <out index.html>"""
import hashlib, sys
from pathlib import Path
BASE = 'c22315f49290b4cc4a61b90e4e4118f9fbbfe7c91689b1b98e4abbcc0bef1cef'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
pairs = [("""attackHeld=false;moveTarget=null;path=[];notify(km3132IsXP(km388Run.def)?""",
          """attackHeld=false;moveTarget=null;path=[];try{syncUI()}catch(e){}notify(km3132IsXP(km388Run.def)?""")]
for old, new in pairs:
    assert b.count(old.encode()) == 1, old; b = b.replace(old.encode(), new.encode(), 1)
back = b
for old, new in reversed(pairs): back = back.replace(new.encode(), old.encode(), 1)
assert back == src.read_bytes()
out.write_bytes(b); print(hashlib.sha256(b).hexdigest(), len(b))
