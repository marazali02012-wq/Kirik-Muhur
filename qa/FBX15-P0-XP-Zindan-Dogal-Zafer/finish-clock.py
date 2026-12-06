from pathlib import Path
from hashlib import sha256
import sys
src,out=map(Path,sys.argv[1:]);raw=src.read_bytes();s=raw.decode();pairs=[]
assert sha256(raw).hexdigest()=='889119c8b86ee18445567fd5aef3ba8f8cb3afe92e31094d42db8ed85c36cfc3'
def edit(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1);pairs.append((a,b))
edit('first scene through native wave 2→3','first scene through native final reward')
edit('function kmXpdClockStep(){','function kmXpdClockStep(allowWin=false){')
edit('r.def!==KM3132_XPD||![1,2].includes(r.wave)','r.def!==KM3132_XPD||![1,2,3].includes(r.wave)')
edit("  if(r.status!=='active'||r.qaFinishObserved||state.player.hp<=20||r.wave>3||",
"""  if(r.qaFinishObserved==='won'&&allowWin&&r.wave===3&&state.player.hp>0&&
     state.enemies.length===4&&state.enemies.every(e=>e.dead&&e.hp===0))return 'won';
  if(r.status!=='active'||r.qaFinishObserved||state.player.hp<=20||r.wave>3||""")
edit('async function kmXpdClockSave(epoch){',"""function kmXpdClockTerminal(x,r){
 if(!KM_XPD_CLOCK||x.phase!=='clock-active'||x.wave!==3||r.wave!==3||r.qaFrame!==x.frame+1||
    r.qaFinishObserved!=='won'||state.player.hp<=0||state.enemies.length!==4||
    state.enemies.some(e=>!e.dead||e.hp!==0)||r.snapshot.xp!==17||
    !km3159Qualified(KM3132_XPD,r.snapshot))throw Error('unconfirmed native win');
 const at=Math.max(Date.now(),JSON.parse(x.world).savedAt+1);
 const {world,reward}=kmXpdTerminalWorld(x.world,at);
 const record={schema:1,phase:'terminal',kind:'xpdungeon',id:x.id,status:'won',route:'natural-clock',world,
    priorWorld:x.world,oldLocal:x.start.oldLocal,used:x.used,reservedAt:x.reservedAt,at,fromFrame:x.frame,reward,
    observed:{wave:r.wave,step:r.qaFrame,clock:r.left,seed:r.qaSeed,foes:state.enemies.length,alive:0}};
 if(!kmXpdValidTerminal(record,world))throw Error('invalid win receipt');
 return record;
}
async function kmXpdClockSave(epoch){""")
edit("""  kmXpdClockStep();
  const next={phase:'clock-active',id:x.id,world:x.world,used:x.used,reservedAt:x.reservedAt,
   frame:r.qaFrame,wave:r.wave,start:initial,stamp:kmXpdClockStamp()};
  if(!kmXpdClockValid(next,x.world))throw Error('invalid frame');""",
"""  if(x.phase==='clock-active'&&JSON.stringify(kmXpdClockStamp())!==JSON.stringify(x.stamp))throw Error('runtime differs from durable frame');
  const won=kmXpdClockStep(true)==='won';
  const next=won?kmXpdClockTerminal(x,r):{phase:'clock-active',id:x.id,world:x.world,used:x.used,reservedAt:x.reservedAt,
   frame:r.qaFrame,wave:r.wave,start:initial,stamp:kmXpdClockStamp()};
  if(!won&&!kmXpdClockValid(next,x.world))throw Error('invalid frame');""")
edit("    kmQaStatus={phase:'clock-queued',frame:next.frame};","    kmQaStatus={phase:won?'clock-win-queued':'clock-queued',frame:r.qaFrame};")
edit("      s.put(next,KM_QA_SLOT);","      if(won)s.put(next.world,SAVE_V32);\n      s.put(next,KM_QA_SLOT);")
edit("    tx.oncomplete=()=>{kmQaBootRow=next;kmQaStatus={phase:'clock-committed',frame:next.frame,wave:next.wave};resolve(true);};",
"""    tx.oncomplete=()=>{kmQaBootRow=next;kmQaStatus=won?{phase:'clock-win-committed',frame:r.qaFrame,award:next.reward.xp}:
      {phase:'clock-committed',frame:next.frame,wave:next.wave};resolve(true);};""")
edit("  if(globalThis.__kmXpdClockAfter)await globalThis.__kmXpdClockAfter;\n  km388Hud();syncUI();return 'ok';",
"""  if(globalThis.__kmXpdClockAfter)await globalThis.__kmXpdClockAfter;
  if(won){
   kmXpdClockStop('QA: Zafer kaydedildi · +304 XP');
   if(!kmXpdClockVisible())return 'stopped';
   const world=JSON.parse(next.world);
   Object.assign(r.snapshot,{level:world.level,xp:world.xp,bossLife:world.bossLife});
   r.reward=next.reward;r.status='won';r.combat.cast=null;r.combat.impact=0;
   state.autoBattle=false;state.paused=true;km388Panel();km398SyncGuard();return 'stopped';
  }
  km388Hud();syncUI();return 'ok';""")
edit("  if(km388Run?.wave===3){kmXpdClockStop('QA: Dalga 3 kaydedildi');return;}\n","")
edit("km388Run.qaTainted||![1,2].includes(km388Run.wave)","km388Run.qaTainted||![1,2,3].includes(km388Run.wave)")
edit("document.body.append(el);kmXpdClockPaint(km388Run.wave===3?'QA: Dalga 3 kaydedildi':'');","document.body.append(el);kmXpdClockPaint();")
# Keep the exact source reproducible and ensure all edits are reversible.
z=s
for a,b in reversed(pairs):
 if b:
  assert z.count(b)==1,(b,z.count(b));z=z.replace(b,a,1)
 else:
  anchor='  kmXpdClockSchedule(epoch,Math.max(start+40,performance.now()));'
  assert z.count(anchor)==1;z=z.replace(anchor,a+anchor,1)
assert z.encode()==raw
out.write_text(s);print(sha256(out.read_bytes()).hexdigest())
