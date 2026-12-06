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
errors=[]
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
  t.goto((root/'negative.html').as_uri()+('?qa=xp-dungeon-wave-fixture' if qa else '')+suffix,wait_until='domcontentloaded')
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
 assert p.evaluate("kmXpdCommitBoundary()") is True
 print("boundary committed",flush=True)
 before=p.evaluate("kmQaRead()")
 assert p.evaluate("kmXpdCommitBoundary(true)") is True
 mid=p.evaluate("kmQaRead()")
 assert mid['world']==before['world'] and mid['entry']['frame']==163
 assert p.evaluate("kmXpdCommitBoundary(false,true)") is True
 before=p.evaluate("kmQaRead()")
 assert before['entry']['frame']>163 and json.loads(before['world'])['xp']==17
 b0=json.loads(before['world'])
 if mode=="done":p.screenshot(path=root/f"wave-before-{w}.jpg",quality=84)
 if mode=='abort':
  p.evaluate("""()=>{const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
    const res=put.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='terminal'){window.__abort=true;this.transaction.abort();}return res;
  }}""")
  assert not p.evaluate("kmXpdSettle()")
  assert p.evaluate("window.__abort&&km388Run.qaTainted") and p.evaluate("kmQaRead()")==before
  p.close();p=page();enter(p).tap()
  p.wait_for_function("kmQaStatus.phase==='restored'&&km388Run.qaFrame>163")
 if mode=='race':
  p.evaluate("""()=>{window.__kmXpdTerminalBefore=new Promise(r=>window.__unblock=r);void kmXpdSettle()}""")
  p.wait_for_function("kmQaStatus.phase==='terminal-waiting'")
  assert not p.evaluate("kmXpdSettle()")
  q=page();enter(q).tap()
  q.wait_for_function("kmQaStatus.phase==='restored'&&km388Run.qaFrame>163")
  assert q.evaluate("kmXpdSettle()"),q.evaluate("kmQaStatus")
  wq=q.evaluate("kmQaRead()")
  p.evaluate("window.__unblock()");p.wait_for_function("kmQaStatus.phase==='terminal-refused'")
  assert p.evaluate("kmQaRead()")==wq
  p.close();p=q
 elif mode=='close':
  p.evaluate("""()=>{window.__kmXpdTerminalAfter=new Promise(()=>{});void kmXpdSettle()}""")
  p.wait_for_function("kmQaStatus.phase==='terminal-committed'")
  assert p.locator('#km3132Exit:visible').count()==0
  p.close();p=page()
 else:
  assert p.evaluate("kmXpdSettle()"),p.evaluate("""()=>({status:kmQaStatus,r:[km388Run.qaFinishObserved,km388Run.qaFrame,km388Run.left],calc:(async()=>{})})""")
 now=p.evaluate("kmQaRead()");row=now['entry'];w0=json.loads(now['world'])
 assert row['id']==before['entry']['id'] and row['phase']=='terminal' and row['observed']['step']>before['entry']['frame'] and abs(row['observed']['clock']-(150-.04*row['observed']['step']))<1e-6 and row['reward']=={'xp':304,'levels':0}
 assert w0['level']==4 and w0['xp']==321 and w0['dungeonInterrupted'] is False and w0['bossLife']['xp_dungeon']['used']==1
 assert w0['bossLife']['xp_dungeon']['wins']==b0['bossLife']['xp_dungeon']['wins']+1
 assert w0['hp']==b0['hp'] and w0['mp']==b0['mp']
 assert {k for k in b0 if b0[k]!=w0[k]}=={'savedAt','xp','dungeonInterrupted','bossLife'}
 assert not p.evaluate("kmXpdSettle()")
 assert p.evaluate("""r=>{const x=JSON.parse(JSON.stringify(r.entry));x.reward.xp=305;return !kmXpdValidTerminal(x,r.world)}""",now)
 if mode!='close':
  assert '+304 XP' in p.locator('#modalBody:visible').inner_text()
  assert p.locator('#km3132Retry:visible').count()==0
  p.screenshot(path=root/f'result-{w}-{mode}.jpg',quality=84)
  p.locator('#km3132Exit:visible').tap()
  assert p.evaluate("state.xp") == 321
  p.close();p=page()
 button=enter(p)
 button.wait_for(state='visible');p.wait_for_function("document.getElementById('km3132Enter').disabled && document.getElementById('km3132Enter').textContent.includes('+304 XP')")
 assert p.evaluate("!km388Run&&state.level===4&&state.xp===321")
 assert not p.evaluate("kmQaResume()") and p.evaluate("kmQaRead()")==now
 assert not errors,errors
 out={'width':w,'mode':mode,'level':w0['level'],'beforeXP':b0['xp'],'afterXP':w0['xp'],'dailyUsed':1,'fromFrame':row['fromFrame'],'observed':row['observed'],'sameReceiptAfterReload':True,'changedOnly':['savedAt','xp','dungeonInterrupted','bossLife'],'errors':errors}
 (root/f'result-{w}-{mode}.json').write_text(json.dumps(out,indent=2))
 print(out,flush=True)
