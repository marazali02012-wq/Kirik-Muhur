from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:]);raw=src.read_bytes();s=raw.decode();ed=[]
assert hashlib.sha256(raw).hexdigest()=='32ecab9e1a6bb223db5db7b6f3c4f3b15df821fa12bae0de9e1b6bc7739fb638'
def e(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:140])
 s=s.replace(a,b,1);ed.append((a,b))
e("function kmQaValidTerminal(r,world){", """function kmQaReceiptMax(w,level){
 // Recompute from the prior durable world and the same game stats engine.
 // Do not trust values in the new receipt as their own validation.
 if(!KM_QA_BRIDGE||w.classId!=='guardian'||w.gender!=='m'||level!==5)return null;
 const active=state;
 try{
  const probe={...kmQaCopy(w),mode:'game',level,player:{hp:w.hp,mp:w.mp}};
  state=probe;baseStats();
  const v=[Math.round(probe.player.maxHp),Math.round(probe.player.maxMp)];
  return v.every(x=>Number.isSafeInteger(x)&&x>0)?v:null;
 }finally{state=active;}
}
function kmQaValidTerminal(r,world){""")
e("   (r.status==='lost'&&r.observed.pHp!==0)||(r.status==='timeout'&&r.observed.clock!==0))return false;",
"""   Math.abs(r.observed.clock-Math.max(0,KM3132_XPA.time-r.observed.frame*KM_QA_STEP))>1e-7||
   (r.status==='lost'&&!(r.observed.pHp===0&&r.observed.eHp>0))||
   (r.status==='timeout'&&!(r.observed.clock===0&&r.observed.pHp>0&&r.observed.eHp>0&&
       r.observed.frame>=Math.ceil(KM3132_XPA.time/KM_QA_STEP)&&r.observed.frame<=2252)))return false;""")
e("  if(reward.levels){pre.hp=out.hp;pre.mp=out.mp;}","""  if(reward.levels){
   const v=kmQaReceiptMax(pre,out.level);
   if(!v||reward.levels!==1||v[0]!==out.hp||v[1]!==out.mp)return false;
   [pre.hp,pre.mp]=v;
  }""")
z=s
for a,b in reversed(ed):z=z.replace(b,a,1)
assert z.encode()==raw
out.write_text(s)
print(hashlib.sha256(out.read_bytes()).hexdigest())
