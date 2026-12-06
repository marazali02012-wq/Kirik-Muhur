"""P0 safe-wait candidate; guarded source changes. Never modifies input."""
import hashlib,sys
from pathlib import Path
BASE='9625eaefbc98244b3012359615c233f3f130f2f38299dd142d54422f2d4add32'
CHANGES=(
(" if(state.mapRoute){state.autoPath=false;state.autoBattle=false;return;}\n if(state.km3125Side)",
 " if(state.mapRoute?.id==='kmP0SafeWait'&&!km3130Gate())stopMissionMovement();\n if(state.mapRoute){state.autoPath=false;state.autoBattle=false;return;}\n if(state.km3125Side)"),
(" if(!state.km3130Train||g.kind!=='growth'){\n  if(state.km3130Train)km3130Stop();\n  if(state.autoPath||state.autoBattle||moveTarget)stopMissionMovement();\n  return true;\n }",
 " if(!state.km3130Train||g.kind!=='growth'||state.level>=g.lv){\n  if(state.km3130Train)km3130Stop();\n  if(state.autoPath||state.autoBattle||moveTarget)stopMissionMovement();\n  // A blocked main quest is not an instruction to idle among enemies.\n  // Use the ordinary map route; never teleport or alter rewards/health.\n  if(g.kind==='growth'&&state.zone!=='village'&&km326NextGate(state.zone,'village')){\n   const n=KM326_NPCS.village.find(n=>n.id==='elder');\n   if(n){state.mapRoute={zone:'village',x:n.x,y:n.y,id:'kmP0SafeWait'};notify('Gelişim şartı bekleniyor • güvenli köye dönüş');}\n  }\n  return true;\n }")
)
def apply(src):
 if hashlib.sha256(src).hexdigest()!=BASE:raise ValueError('Only verified V25 baseline accepted; rebase and retest V30a separately')
 result=src
 for a,b in CHANGES:
  a,b=a.encode(),b.encode()
  if result.count(a)!=1:raise ValueError('Source anchor not unique')
  result=result.replace(a,b)
 proof=result
 for a,b in reversed(CHANGES):
  a,b=a.encode(),b.encode()
  assert proof.count(b)==1
  proof=proof.replace(b,a)
 assert proof==src
 return result
if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:3]); assert src.resolve()!=dst.resolve();dst.write_bytes(apply(src.read_bytes())); print(hashlib.sha256(dst.read_bytes()).hexdigest())
