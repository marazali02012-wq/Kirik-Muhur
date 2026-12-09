import hashlib, sys
from pathlib import Path
src=Path(sys.argv[1]); dst=Path(sys.argv[2]); data=src.read_bytes()
assert hashlib.sha256(data).hexdigest()=='3e0854fe16908c663e4e10085d5647def5463df92e20b7847f69597027e4a4d4'
def replace(a,b):
 global data
 a,b=a.encode(),b.encode(); assert data.count(a)==1,a; data=data.replace(a,b,1)
replace('function deal(e,mult=1){','function kmFieldHostile(e){return !!(km388Run||e.boss||e.kmPlayerHit===true)}\nfunction deal(e,mult=1){')
replace('const {damage,crit}=hit;e.hp=Math.max(0,e.hp-damage);','const {damage,crit}=hit;if(damage>0)e.kmPlayerHit=true;e.hp=Math.max(0,e.hp-damage);')
replace('if(!e.dead&&e.pack&&(e.hurtAnim>0||dist(e,p)<e.range+10))for(const o of state.enemies)if(o!==e&&!o.dead&&o.pack===e.pack)o.alert=2.5;', 'if(km388Run&&!e.dead&&e.pack&&(e.hurtAnim>0||dist(e,p)<e.range+10))for(const o of state.enemies)if(o!==e&&!o.dead&&o.pack===e.pack)o.alert=2.5;')
replace('e.cd=Math.max(0,e.cd-dt);e.moving=false;let r=dist(e,p);','e.cd=Math.max(0,e.cd-dt);e.moving=false;if(!kmFieldHostile(e))continue;let r=dist(e,p);')
replace('state.enemies.filter(e=>!e.dead&&dist(e,p)<185)','state.enemies.filter(e=>!e.dead&&kmFieldHostile(e)&&dist(e,p)<185)')
replace('state.enemies.filter(e=>!e.dead&&e!==t&&dist(e,t)<90)','state.enemies.filter(e=>!e.dead&&e!==t&&kmFieldHostile(e)&&dist(e,t)<90)')
dst.write_bytes(data);print(hashlib.sha256(data).hexdigest())
