from pathlib import Path
from hashlib import sha256
import sys
src,out=map(Path,sys.argv[1:]);raw=src.read_bytes();s=raw.decode();pairs=[]
assert sha256(raw).hexdigest()=='55f8a580db062188d944c282cb6773bb2af1f680678a9828c4ce89e970598b1c'
def edit(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1);pairs.append((a,b))
edit("""const KM_QA_BRIDGE=new URL(location.href).searchParams.get('qa')==='xp-dungeon-wave-fixture',KM_QA_SLOT=SAVE_V32+'.xpDungeonSyntheticWaveFixture.v1'+(new URL(location.href).searchParams.get('clock')==='natural'?'.clock':'');""",
"""const KM_QA_BRIDGE=new URL(location.href).searchParams.get('qa')==='xp-dungeon-wave-fixture';
const KM_XPD_CLOCK_LOSS=KM_QA_BRIDGE&&new URL(location.href).searchParams.get('clock')==='natural'&&
 new URL(location.href).searchParams.get('outcome')==='defeat'&&new URL(location.href).searchParams.get('negative')!=='1';
const KM_QA_SLOT=SAVE_V32+'.xpDungeonSyntheticWaveFixture.v1'+(new URL(location.href).searchParams.get('clock')==='natural'?(KM_XPD_CLOCK_LOSS?'.clock.loss':'.clock'):'');
const KM_XPD_LOSS_HP=13,KM_XPD_LOSS_HEAL_CD=1e6;""")
edit("""  if(!p||!Number.isFinite(p.hp)||p.hp===0||p.hp!==p.maxHp||p.mp!==p.maxMp||""",
"""  if(!p||!Number.isFinite(p.hp)||p.hp===0||p.mp!==p.maxMp||
    (KM_XPD_CLOCK_LOSS?(r.fixture!=='natural-defeat'||p.hp!==KM_XPD_LOSS_HP||p.healCd!==KM_XPD_LOSS_HEAL_CD||
      p.maxHp<=20||w.level!==4||w.xp!==17||w.classId!=='guardian'||w.gender!=='m'||r.used!==1):
      (r.fixture!==undefined||p.hp!==p.maxHp))||""")
edit("x.stamp?.wave===x.wave&&x.stamp.frame===x.frame&&","x.stamp?.wave===x.wave&&x.stamp.frame===x.frame&&\n   (!KM_XPD_CLOCK_LOSS||(x.wave===1&&x.stamp.player?.hp>0&&x.stamp.player.hp<=KM_XPD_LOSS_HP))&&")
edit("(r.qaFrame||0)>=880||state.player.hp<=20||km395Suspended()", "(r.qaFrame||0)>=880||state.player.hp<=(KM_XPD_CLOCK_LOSS?0:20)||km395Suspended()")
edit("""  if(r.qaFinishObserved==='won'&&allowWin&&r.wave===3&&state.player.hp>0&&""",
"""  if(allowWin&&KM_XPD_CLOCK_LOSS&&r.qaFinishObserved==='lost'&&r.wave===1&&state.player.hp===0&&
     state.mode==='dead'&&state.enemies.length===2&&state.enemies.every(e=>!e.dead&&e.hp>0))return 'lost';
  if(r.qaFinishObserved==='won'&&allowWin&&!KM_XPD_CLOCK_LOSS&&r.wave===3&&state.player.hp>0&&""")
edit("""  if(r.status!=='active'||r.qaFinishObserved||state.player.hp<=20||r.wave>3||""",
"""  if(r.status!=='active'||r.qaFinishObserved||state.player.hp<=(KM_XPD_CLOCK_LOSS?0:20)||r.wave>(KM_XPD_CLOCK_LOSS?1:3)||""")
edit("""  if(!KM_QA_NEG||x?.schema!==1||x.kind!=='xpdungeon'||x.phase!=='terminal-negative'||x.world!==world||""",
"""  if(x?.route==='natural-defeat-clock'){
   if(!KM_XPD_CLOCK_LOSS||x.status!=='lost'||!Number.isSafeInteger(x.fromFrame)||x.fromFrame<1||
      x.observed?.frame!==x.fromFrame+1||x.observed.frame>880)return false;
  }else if(!KM_QA_NEG||KM_XPD_CLOCK_LOSS||x?.route!==undefined)return false;
  if(x?.schema!==1||x.kind!=='xpdungeon'||x.phase!=='terminal-negative'||x.world!==world||""")
edit("async function kmXpdClockSave(epoch){","""function kmXpdClockLossReceipt(x,r){
 if(!KM_XPD_CLOCK_LOSS||x.phase!=='clock-active'||x.start?.fixture!=='natural-defeat'||x.wave!==1||r.wave!==1||
    x.stamp.player.hp<=0||r.qaFrame!==x.frame+1||r.qaFinishObserved!=='lost'||state.player.hp!==0||
    state.mode!=='dead'||state.enemies.length!==2||state.enemies.some(e=>e.dead||e.hp<=0)||
    r.snapshot.xp!==17||!km3159Qualified(KM3132_XPD,r.snapshot))throw Error('unconfirmed native defeat');
 const at=Math.max(Date.now(),JSON.parse(x.world).savedAt+1),world=kmXpdNegWorld(x.world,at);
 const record={schema:1,phase:'terminal-negative',kind:'xpdungeon',id:x.id,status:'lost',route:'natural-defeat-clock',world,
   priorWorld:x.world,oldLocal:x.start.oldLocal,used:x.used,reservedAt:x.reservedAt,at,fromFrame:x.frame,reward:{xp:0,levels:0},
   observed:{status:'lost',wave:r.wave,frame:r.qaFrame,left:r.left,seed:r.qaSeed,hp:state.player.hp,alive:2}};
 if(!kmXpdNegValid(record,world))throw Error('invalid native defeat receipt');
 return record;
}
async function kmXpdClockSave(epoch){""")
edit("""  const won=kmXpdClockStep(true)==='won';
  const next=won?kmXpdClockTerminal(x,r):{""","""  const outcome=kmXpdClockStep(true),won=outcome==='won',lost=outcome==='lost',terminal=won||lost;
  const next=won?kmXpdClockTerminal(x,r):lost?kmXpdClockLossReceipt(x,r):{""")
edit("  if(!won&&!kmXpdClockValid(next,x.world))","  if(!terminal&&!kmXpdClockValid(next,x.world))")
edit("phase:won?'clock-win-queued':'clock-queued'","phase:won?'clock-win-queued':lost?'clock-loss-queued':'clock-queued'")
edit("      if(won)s.put(next.world,SAVE_V32);","      if(terminal)s.put(next.world,SAVE_V32);")
edit("kmQaStatus=won?{phase:'clock-win-committed',frame:r.qaFrame,award:next.reward.xp}:",
"""kmQaStatus=terminal?{phase:won?'clock-win-committed':'clock-loss-committed',frame:r.qaFrame,award:next.reward.xp}:""")
edit("""  if(won){
   kmXpdClockStop('QA: Zafer kaydedildi · +304 XP');""","""  if(terminal){
   kmXpdClockStop(won?'QA: Zafer kaydedildi · +304 XP':'QA: Yenilgi kaydedildi · +0 XP');""")
edit("r.reward=next.reward;r.status='won';","r.reward=next.reward;r.status=outcome;")
edit(""" if(qa){
   state.autoBattle=false;state.paused=true;
   const seed=""",""" if(qa){
   state.autoBattle=false;state.paused=true;
   if(KM_XPD_CLOCK_LOSS){state.player.hp=KM_XPD_LOSS_HP;state.player.healCd=KM_XPD_LOSS_HEAL_CD;}
   const seed=""")
edit("""const x={schema:1,phase:'initial',kind:'xpdungeon',id:crypto.randomUUID(),scene:kmQaCopy(state),""","""const x={schema:1,phase:'initial',kind:'xpdungeon',id:crypto.randomUUID(),scene:kmQaCopy(state),
     ...(KM_XPD_CLOCK_LOSS?{fixture:'natural-defeat'}:{}),""")
z=s
for a,b in reversed(pairs):
 assert z.count(b)==1,(b,z.count(b));z=z.replace(b,a,1)
assert z.encode()==raw
out.write_bytes(s.encode());print(sha256(out.read_bytes()).hexdigest())
