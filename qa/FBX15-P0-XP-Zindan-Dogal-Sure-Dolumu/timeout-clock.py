from pathlib import Path
from hashlib import sha256
import sys
src,dst=map(Path,sys.argv[1:]); raw=src.read_bytes(); s=raw.decode();pairs=[]
assert sha256(raw).hexdigest()=='832dbde5e0239f4e05908f70fc23b15678111d2c5c1d92bdbbfc4c6e696ef223'
def edit(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1);pairs.append((a,b))
edit("const KM_QA_SLOT=SAVE_V32+", """const KM_XPD_CLOCK_TIMEOUT=KM_QA_BRIDGE&&new URL(location.href).searchParams.get('clock')==='natural'&&
 new URL(location.href).searchParams.get('outcome')==='timeout'&&new URL(location.href).searchParams.get('negative')!=='1';
const KM_XPD_TIME_LIMIT=3750,KM_XPD_TIME_COOLDOWN=1e6;
const KM_QA_SLOT=SAVE_V32+""")
edit("KM_XPD_CLOCK_LOSS?'.clock.loss':'.clock'","KM_XPD_CLOCK_LOSS?'.clock.loss':KM_XPD_CLOCK_TIMEOUT?'.clock.timeout':'.clock'")
edit("(r.fixture!==undefined||p.hp!==p.maxHp))||","""KM_XPD_CLOCK_TIMEOUT?(r.fixture!=='natural-timeout'||p.hp!==p.maxHp||p.cd!==KM_XPD_TIME_COOLDOWN||
      p.healCd!==KM_XPD_TIME_COOLDOWN||r.scene.manual156!==true||w.level!==4||w.xp!==17||
      w.classId!=='guardian'||w.gender!=='m'||r.used!==1):
      (r.fixture!==undefined||p.hp!==p.maxHp))||""")
edit("""e.hp!==e.maxHp||e.dead||blocked(r.scene.zone,e.x,e.y))||""","""e.hp!==e.maxHp||e.dead||(KM_XPD_CLOCK_TIMEOUT&&e.cd!==KM_XPD_TIME_COOLDOWN)||blocked(r.scene.zone,e.x,e.y))||""")
edit("""  }else if(!KM_QA_NEG||KM_XPD_CLOCK_LOSS||x?.route!==undefined)return false;""","""  }else if(x?.route==='natural-timeout-clock'){
   if(!KM_XPD_CLOCK_TIMEOUT||x.status!=='timeout'||x.fromFrame!==KM_XPD_TIME_LIMIT-1||
      x.observed?.frame!==KM_XPD_TIME_LIMIT)return false;
  }else if(!KM_QA_NEG||KM_XPD_CLOCK_LOSS||KM_XPD_CLOCK_TIMEOUT||x?.route!==undefined)return false;""")
edit("x.frame>=1&&x.frame<=880&&[1,2,3].includes(x.wave)","x.frame>=1&&x.frame<=(KM_XPD_CLOCK_TIMEOUT?KM_XPD_TIME_LIMIT-1:880)&&[1,2,3].includes(x.wave)")
edit("""   (!KM_XPD_CLOCK_LOSS||(x.wave===1&&x.stamp.player?.hp>0&&x.stamp.player.hp<=KM_XPD_LOSS_HP))&&""","""   (!KM_XPD_CLOCK_LOSS||(x.wave===1&&x.stamp.player?.hp>0&&x.stamp.player.hp<=KM_XPD_LOSS_HP))&&
   (!KM_XPD_CLOCK_TIMEOUT||(x.wave===1&&x.stamp.player?.hp===x.start.scene.player.maxHp&&
     x.stamp.foes?.length===2&&x.stamp.foes.every(e=>!e.dead&&e.hp===e.maxHp)))&&""")
edit("(r.qaFrame||0)>=880||state.player.hp<=", "(r.qaFrame||0)>=(KM_XPD_CLOCK_TIMEOUT?KM_XPD_TIME_LIMIT:880)||state.player.hp<=")
a=s[s.index("function kmXpdClockStep("):s.index("  Math.random=",s.index("function kmXpdClockStep("))]
edit(a,a.replace("state.autoBattle=true;","state.autoBattle=!KM_XPD_CLOCK_TIMEOUT;"))
edit("  if(allowWin&&KM_XPD_CLOCK_LOSS&&r.qaFinishObserved==='lost'", """  if(allowWin&&KM_XPD_CLOCK_TIMEOUT&&r.qaFinishObserved==='timeout'&&r.wave===1&&r.qaFrame===KM_XPD_TIME_LIMIT&&
     r.left===0&&state.mode==='game'&&state.player.hp===state.player.maxHp&&state.enemies.length===2&&
     state.enemies.every(e=>!e.dead&&e.hp===e.maxHp))return 'timeout';
  if(allowWin&&KM_XPD_CLOCK_LOSS&&r.qaFinishObserved==='lost'""")
edit("allowWin&&!KM_XPD_CLOCK_LOSS&&r.wave===3","allowWin&&!KM_XPD_CLOCK_LOSS&&!KM_XPD_CLOCK_TIMEOUT&&r.wave===3")
edit("r.wave>(KM_XPD_CLOCK_LOSS?1:3)","r.wave>((KM_XPD_CLOCK_LOSS||KM_XPD_CLOCK_TIMEOUT)?1:3)")
edit("async function kmXpdClockSave(epoch){","""function kmXpdClockTimeoutReceipt(x,r){
 if(!KM_XPD_CLOCK_TIMEOUT||x.phase!=='clock-active'||x.start?.fixture!=='natural-timeout'||x.wave!==1||r.wave!==1||
    x.frame!==KM_XPD_TIME_LIMIT-1||r.qaFrame!==KM_XPD_TIME_LIMIT||r.qaFinishObserved!=='timeout'||r.left!==0||
    state.mode!=='game'||state.player.hp!==x.start.scene.player.maxHp||
    state.enemies.length!==2||state.enemies.some(e=>e.dead||e.hp!==e.maxHp)||
    r.snapshot.xp!==17||!km3159Qualified(KM3132_XPD,r.snapshot))throw Error('unconfirmed native timeout');
 const at=Math.max(Date.now(),JSON.parse(x.world).savedAt+1),world=kmXpdNegWorld(x.world,at);
 const record={schema:1,phase:'terminal-negative',kind:'xpdungeon',id:x.id,status:'timeout',route:'natural-timeout-clock',world,
   priorWorld:x.world,oldLocal:x.start.oldLocal,used:x.used,reservedAt:x.reservedAt,at,fromFrame:x.frame,reward:{xp:0,levels:0},
   observed:{status:'timeout',wave:r.wave,frame:r.qaFrame,left:r.left,seed:r.qaSeed,hp:state.player.hp,alive:2}};
 if(!kmXpdNegValid(record,world))throw Error('invalid native timeout receipt');
 return record;
}
async function kmXpdClockSave(epoch){""")
edit("lost=outcome==='lost',terminal=won||lost;", "lost=outcome==='lost',timed=outcome==='timeout',terminal=won||lost||timed;")
edit("lost?kmXpdClockLossReceipt(x,r):{","lost?kmXpdClockLossReceipt(x,r):timed?kmXpdClockTimeoutReceipt(x,r):{")
edit("lost?'clock-loss-queued':'clock-queued'","lost?'clock-loss-queued':timed?'clock-timeout-queued':'clock-queued'")
edit("won?'clock-win-committed':'clock-loss-committed'","won?'clock-win-committed':lost?'clock-loss-committed':'clock-timeout-committed'")
edit("won?'QA: Zafer kaydedildi · +304 XP':'QA: Yenilgi kaydedildi · +0 XP'","won?'QA: Zafer kaydedildi · +304 XP':lost?'QA: Yenilgi kaydedildi · +0 XP':'QA: Süre doldu · +0 XP'")
edit("   const seed=crypto.getRandomValues", """   if(KM_XPD_CLOCK_TIMEOUT){
    state.manual156=true;state.player.cd=state.player.healCd=KM_XPD_TIME_COOLDOWN;
    for(const e of state.enemies)e.cd=KM_XPD_TIME_COOLDOWN;
   }
   const seed=crypto.getRandomValues""")
edit("...(KM_XPD_CLOCK_LOSS?{fixture:'natural-defeat'}:{}),","...(KM_XPD_CLOCK_LOSS?{fixture:'natural-defeat'}:KM_XPD_CLOCK_TIMEOUT?{fixture:'natural-timeout'}:{}),")
z=s
for a,b in reversed(pairs):
 assert z.count(b)==1,(b,z.count(b));z=z.replace(b,a,1)
assert z.encode()==raw
dst.write_bytes(s.encode());print(sha256(dst.read_bytes()).hexdigest())
