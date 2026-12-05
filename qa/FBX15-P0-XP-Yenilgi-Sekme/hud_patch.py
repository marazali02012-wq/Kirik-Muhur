"""Only sync the already-defeated HP display before opening the XP loss panel."""
from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);src=a.read_bytes()
assert hashlib.sha256(src).hexdigest()=='5b9a082d5301a0b206eda699083cf71bf50be61145c9fc79dcf6bcd2cea7728b'
before=b"const key=d.kind==='xpdungeon'?'dungeon':'arena',idx=key==='dungeon'?0:1;\n body.innerHTML="
after=b"""if(a==='lost'&&state.player.hp===0){
  $('hpFill').style.width='0%';
  $('hpText').textContent='0/'+state.player.maxHp;
 }
 """+before
assert src.count(before)==1
r=src.replace(before,after,1)
assert r.replace(after,before,1)==src
with b.open('xb') as f:f.write(r)
print(hashlib.sha256(r).hexdigest())
