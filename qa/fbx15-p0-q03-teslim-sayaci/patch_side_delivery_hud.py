"""Keep quest arrival feedback separate from manual world-map arrival."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:3])
original=src.read_bytes()
assert hashlib.sha256(original).hexdigest()=="28799f87b2497e2ea4437566c9406d53576d2fc87d744c2f99054ff401c71bbe"
changes=[
("moveTarget=null;path=[];notify('Harita hedefine ulaşıldı');return}", "moveTarget=null;path=[];if(!state.km3125Side||dest.id!=='sq-'+state.km3125Side)notify('Harita hedefine ulaşıldı');return}"),
("st==='turnin'?'Teslim için '+km327NpcName(side)+'’a dönülüyor':side.detail", "st==='turnin'?'Teslim: '+km327NpcName(side)+' · '+km327Need(side)+'/'+km327Need(side):side.detail"),
("else if(side&&['available','turnin'].includes(km327Status(side)))$('questDesc').textContent=km327NpcName(side)+' • görev duraklatıldı';","else if(side&&km327Status(side)==='turnin')$('questDesc').textContent='Teslim: '+km327NpcName(side)+' · '+km327Need(side)+'/'+km327Need(side);else if(side&&km327Status(side)==='available')$('questDesc').textContent=km327NpcName(side)+' • görev duraklatıldı';")
]
r=original
for a,z in changes:
 a,z=a.encode(),z.encode(); assert r.count(a)==1; r=r.replace(a,z,1)
rest=r
for a,z in reversed(changes):
 a,z=a.encode(),z.encode(); assert rest.count(z)==1; rest=rest.replace(z,a,1)
assert rest==original
dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(r)
print(hashlib.sha256(r).hexdigest(),len(r))
