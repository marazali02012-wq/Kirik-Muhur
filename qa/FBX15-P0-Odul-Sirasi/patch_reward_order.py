"""Defer companion-only presentation until the committed main reward panel has closed."""
from pathlib import Path
import hashlib,sys
parent="748a03696359ecf985c4d2b018a3f4ad091783ee29bd6c1b10a3794416fce443"
src,dst=map(Path,sys.argv[1:]);base=src.read_bytes()
assert hashlib.sha256(base).hexdigest()==parent,"wrong release base"
s=base.decode()
a="""let km325RewardQueue=[],km325RewardShown=[],km325RewardTimer=null,km325RewardOpen=false;"""
b=a+"""
// Companion unlocks are already committed. Only the fox's informational reveal waits for the main reward.
const km325CompanionAfterMission=[];
"""
c="""function km325RewardTick(){if(km388Run||$('km335Reveal'))return;if(km325RewardOpen||!km325RewardQueue.length||state.mode!=='game'||state.paused||!$('modal').classList.contains('hidden'))return;let i=km325RewardQueue.findIndex"""
d="""function km325RewardTick(){if(km388Run||$('km335Reveal'))return;if(km325RewardOpen||state.mode!=='game'||state.paused||!$('modal').classList.contains('hidden'))return;
 const later=km325CompanionAfterMission[0];if(later&&km325RewardShown.includes(later.after)){km325CompanionAfterMission.shift();clearTimeout(km334LvTimer);$('km334Lv')?.classList.remove('on');later.show(...later.args);return}
 if(!km325RewardQueue.length)return;let i=km325RewardQueue.findIndex"""
e=""" for(const [f,args] of tx.effects){try{if(f===km202Effects.km335Reveal){clearTimeout(km334LvTimer);$('km334Lv')?.classList.remove('on');}f(...args)}catch(e){console.warn('Görev arayüzü:',e)}}"""
f=""" const rewardId=main?'mission-'+(state.missionIndex-1):null;
 const waitsForMain=rewardId&&km325RewardQueue.some(r=>r.kind==='mission'&&r.id===rewardId);
 for(const [f,args] of tx.effects){try{if(f===km202Effects.km335Reveal){
  if(waitsForMain&&args[1]===KM337.pet.name){km325CompanionAfterMission.push({after:rewardId,show:f,args});continue;}
  clearTimeout(km334LvTimer);$('km334Lv')?.classList.remove('on');
 }f(...args)}catch(e){console.warn('Görev arayüzü:',e)}}"""
for old,new in ((a,b),(c,d),(e,f)):
 assert s.count(old)==1
 s=s.replace(old,new)
proof=s
for old,new in reversed(((a,b),(c,d),(e,f))):
 assert proof.count(new)==1
 proof=proof.replace(new,old)
assert proof.encode()==base
dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(s.encode())
print(hashlib.sha256(dst.read_bytes()).hexdigest(),dst.stat().st_size)
