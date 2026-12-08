"""Hold only the automatic story transition while a tracked side reward is confirming."""
import hashlib,sys
from pathlib import Path
src,out=map(Path,sys.argv[1:3]); assert src.resolve()!=out.resolve()
doc=src.read_bytes()
assert hashlib.sha256(doc).hexdigest()=='b1235418ac5e30f4c4d3f908aead05298e3685c5ae1b503f848c4b99974f3b47'
pairs=[
 ("kind:'sidequest',title:q.title,npc:km327NpcName(q)", "kind:'sidequest',trackAckUntil:state.km3125Side===q.id?performance.now()+4500:0,title:q.title,npc:km327NpcName(q)"),
 ("function km325RewardTick(){", """// Let the tracked NPC reward show at the natural transition before restarting the story.
function kmP0HoldStoryForTrackedReward(now=performance.now()){
 return km325RewardQueue.some(r=>r.kind==='sidequest'&&r.trackAckUntil>now&&state.questRewards.includes(r.id));
}
function km325RewardTick(){"""),
 ("if(!km3136Held()&&!km3156Manual()){km3125Auto();autoMissionTick();}km325AutoSave(dt);",
  "if(!km3136Held()&&!km3156Manual()&&!kmP0HoldStoryForTrackedReward()){km3125Auto();autoMissionTick();}km325AutoSave(dt);"),
]
for before,after in pairs:
 b=before.encode();assert doc.count(b)==1,b
 doc=doc.replace(b,after.encode(),1)
out.write_bytes(doc)
print(hashlib.sha256(doc).hexdigest(),len(doc))
