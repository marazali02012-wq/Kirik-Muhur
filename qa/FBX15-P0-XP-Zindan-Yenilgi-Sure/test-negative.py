"""Real native tab closure after strict commit, before the lab displays the first arena scene."""
from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
import sys
sys.path.insert(0,str(Path(os.environ['KM_SEED_DIR'])))
from seed_init import init
root=Path('.').resolve()
w=int(sys.argv[1]);mode=sys.argv[2] if len(sys.argv)>2 else 'done'
seed=json.loads((Path(os.environ['KM_SEED_DIR'])/'seed.json').read_text())['save']
seed=json.loads(seed) if isinstance(seed,str) else seed
seed.update(level=4,xp=17,classId='guardian',gender='m')
errors=[];action=sys.argv[3];proposal=mode
switch="""() => {
 const a=km388Run,p=state.player;
 return {id:a.qaInitial,seed:a.qaSeed,zone:state.zone,clock:a.left,wave:a.wave,
 actor:[p.x,p.y,p.hp,p.mp,p.cd,p.skillCd,p.skill2Cd,p.skill3Cd,p.healCd],
 foe:state.enemies.map(e=>[e.id,e.x,e.y,e.hp,e.cd]),xp:a.snapshot.xp,used:a.snapshot.bossLife.xp_dungeon.used,paused:state.paused,auto:state.autoBattle};
}"""
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 cx=br.new_context(offline=True,viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True)
 cx.add_init_script(init)
 def page(suffix='',qa=True):
  t=cx.new_page();t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto((root/'negative.html').as_uri()+('?qa=xp-dungeon-wave-fixture&negative=1' if qa else '')+suffix,wait_until='domcontentloaded')
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=45000)
  return t
 def enter(t):
  t.locator('#km3114Start').tap();t.locator('#km3106DungeonBtn:visible').tap()
  t.locator('[data-km3124-id="xpdungeon"]:visible').tap()
  return t.locator('#km3132Enter:visible')
 p=page('#onizleme')
 previous=p.evaluate("x=>records(JSON.stringify(x))",seed)['idb']
 p.close()
 p=page()
 b=enter(p)
 p.wait_for_function("!km328Writing&&!km328Pending");previous=p.evaluate("async()=> (await kmQaRead()).world")


 b.tap();p.wait_for_function("kmQaStatus.phase==='committed'&&km388Run?.qaInitial",timeout=15000)
 before=p.evaluate('kmQaRead()')
 b0=json.loads(before['world'])
 assert before['entry']['phase']=='initial' and b0['xp']==17
 call="kind=>kmXpdSettleNegative(kind)"
 resume=lambda q:q.wait_for_function("kmQaStatus.phase==='restored'&&km388Run.wave===1&&km388Run.left===150",timeout=25000)
 if action=='abort':
  p.evaluate("""()=>{const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
   const r=put.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='terminal-negative'){window.negAborted=true;this.transaction.abort();}return r;
  }}""")
  assert not p.evaluate(call,mode)
  assert p.evaluate("window.negAborted&&km388Run.qaTainted") and p.evaluate("kmQaRead()")==before
  p.close();p=page();enter(p).tap();resume(p)
 if action=='race':
  p.evaluate("""kind=>{window.__kmNegBefore=new Promise(r=>window.unblock=r);void kmXpdSettleNegative(kind)}""",mode)
  p.wait_for_function("kmQaStatus.phase==='negative-waiting'")
  assert not p.evaluate(call,mode)
  q=page();enter(q).tap();resume(q)
  mode='timeout' if mode=='lost' else 'lost'
  assert q.evaluate(call,mode),q.evaluate("kmQaStatus")
  actual=q.evaluate("kmQaRead()")
  p.evaluate("window.unblock()")
  p.wait_for_function("kmQaStatus.phase==='negative-refused'")
  assert p.evaluate("kmQaRead()")==actual
  p.close();p=q
 elif action=='close':
  p.evaluate("""kind=>{window.__kmNegAfter=new Promise(()=>{});void kmXpdSettleNegative(kind)}""",mode)
  p.wait_for_function("kmQaStatus.phase==='negative-committed'")
  assert p.locator('#km3132Exit:visible').count()==0
  p.close();p=page()
 else:
  assert p.evaluate(call,mode),p.evaluate("""()=>[kmQaStatus,km388Run.qaFinishObserved,km388Run.qaFrame,km388Run.left,state.player.hp]""")
 actual=p.evaluate("kmQaRead()");row=actual['entry'];w0=json.loads(actual['world'])
 assert row['id']==before['entry']['id'] and row['phase']=='terminal-negative' and row['status']==mode and row['reward']=={'xp':0,'levels':0}
 assert {k for k in b0 if b0[k]!=w0[k]}=={'savedAt','dungeonInterrupted'}
 assert w0['level']==4 and w0['xp']==17 and w0['bossLife']['xp_dungeon']['used']==1
 o=row['observed']
 assert o['alive']==2 and o['wave']==1
 assert (o['hp']==0 and 0<o['left']<150) if mode=='lost' else (o['hp']>0 and o['left']==0 and o['frame']==3750)
 assert not p.evaluate(call,mode)
 assert p.evaluate("""a=>{const x=JSON.parse(JSON.stringify(a.entry));x.reward.xp=1;return !kmXpdNegValid(x,a.world)}""",actual)
 assert p.evaluate("""a=>{const x=JSON.parse(JSON.stringify(a.entry));x.observed.hp= x.status==='lost'?1:0;return !kmXpdNegValid(x,a.world)}""",actual)
 if action!='close':
  assert '+0 XP' in p.locator('#modalBody:visible').inner_text()
  assert p.locator('#km3132Retry:visible').count()==0
  p.screenshot(path=root/f'neg-{w}-{mode}-{action}.jpg',quality=84)
  p.locator('#km3132Exit:visible').tap()
  assert p.evaluate("state.xp") == 17
  p.close();p=page()
 enter(p);p.wait_for_function("document.getElementById('km3132Enter').disabled && document.getElementById('km3132Enter').textContent.includes('+0 XP')")
 assert p.evaluate("!km388Run&&state.level===4&&state.xp===17")
 assert not p.evaluate("kmQaResume()") and p.evaluate("kmQaRead()")==actual and not errors,errors
 out={'width':w,'proposal':proposal,'status':mode,'operation':action,'xp':[17,17],'used':1,'observed':o,'sameReceiptAfterReload':True,'mutatedRewardRejected':True,'mutatedHealthRejected':True,'errors':errors}
 (root/f'neg-{w}-{proposal}-{action}.json').write_text(json.dumps(out,indent=2))
 print(out,flush=True)
