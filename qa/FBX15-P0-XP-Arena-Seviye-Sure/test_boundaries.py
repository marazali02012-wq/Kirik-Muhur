"""Controlled level 4 Guardian only. Timeout is 90 engine seconds, not a forged verdict."""
from pathlib import Path
import json,os,sys
from seed_init import init
from playwright.sync_api import sync_playwright
W=int(sys.argv[1]);case=sys.argv[2];is_level=case.startswith('level');abort=case.endswith('abort');hold=case.endswith('hold')
ROOT=Path('/tmp/km-boundaries')
src=ROOT/'index.html'
base=json.loads(Path('seed.json').read_text())['save'];seed=json.loads(base) if isinstance(base,str) else base
seed.update(level=4,xp=379 if is_level else 17)
err=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':W,'height':800 if W==360 else 852},has_touch=True,is_mobile=True)
 c.add_init_script(init)
 def page(suffix=''):
  p=c.new_page();p.on('pageerror',lambda e:err.append(str(e)))
  p.goto(src.as_uri()+'?qa=xp-initial'+suffix,wait_until='domcontentloaded')
  p.wait_for_function('typeof km328Booted!=="undefined"&&km328Booted',timeout=45000)
  return p
 def open_card(p):
  p.locator('#km3114Start').tap();p.locator('#km3124ArenaBtn').tap()
  p.locator('[data-km3124-tab="1"]:visible').tap();p.locator('[data-km3124-id="xparena"]:visible').tap()
 def enter(p,resume=False):
  open_card(p)
  if resume:p.wait_for_function("document.getElementById('km3132Enter')?.textContent.includes('Aynı sahneyi')")
  p.locator('#km3132Enter:visible').tap()
  p.wait_for_function("km388Run?.qaInitial&&state.paused")
 p=page('#onizleme');p.evaluate('x=>records(JSON.stringify(x))',seed);p.close()
 p=page();enter(p)
 for i in range(4):assert p.evaluate('kmQaCheckpointProgress(8)')
 prior=p.evaluate('kmQaRead()')
 assert prior['entry']['frame']==32 and prior['entry']['scene']['enemies'][0]['hp']==237
 if not is_level:
  assert p.evaluate("""()=>new Promise((ok,no)=>{
   const t=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'}),s=t.objectStore(KM328_STORE),q=s.get(KM_QA_SLOT);
   q.onsuccess=()=>{
    const r=q.result;
    // Keep all fighters alive via stage-specific cooldowns. Do not set clock,
    // terminal status/intent, experience, HP, or completion; run every tick.
    for(const k of ['cd','skillCd','skill2Cd','skill3Cd','healCd'])r.scene.player[k]=150;
    r.scene.enemies[0].cd=150;
    r.motion.normal=null;
    if(!kmQaValidProgress(r,r.world)){t.abort();return;}s.put(r,KM_QA_SLOT);
   };
   t.oncomplete=()=>ok(true);t.onabort=()=>no(t.error);
  })""")
  p.close();p=page();enter(p,True);prior=p.evaluate('kmQaRead()')
  assert p.evaluate('km388Run.left')==prior['entry']['clock'] and prior['entry']['clock']>88
 prev=json.loads(prior['world'])
 p.evaluate("""x=>localStorage.setItem(SAVE_V32,x)""",prior['world'])
 if abort:
  p.evaluate("""()=>{const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
   const q=put.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='terminal'){window.qaAborted=true;this.transaction.abort()}return q;}}""")
  assert p.evaluate('kmQaTerminal(true)') is False and p.evaluate('window.qaAborted===true')
  assert p.evaluate('kmQaRead()')==prior
  p.close();p=page();enter(p,True);assert p.evaluate('kmQaRead()')==prior
  result={'case':case,'width':W,'nativeAbort':True,'priorBytesEqual':True,'priorXp':prev['xp'],'restoredFrame':p.evaluate('km388Run.qaFrame')}
 else:
  if hold:
   p.evaluate("()=>{window.__kmQaTerminalHold=new Promise(()=>{});void kmQaTerminal(true)}")
   p.wait_for_function("kmQaStatus.phase==='terminal-committed'",timeout=25000)
  else:
   seen=p.evaluate("""async()=>{const ok=await kmQaTerminal(true);return {ok,phase:kmQaStatus.phase,intent:km388Run.qaIntent}}""")
   assert seen['ok'],seen
   assert p.locator('#modalBody h1').inner_text()==('ZAFER' if is_level else 'SÜRE DOLDU'),seen
   assert p.locator('#km3132Retry').count()==0
   p.screenshot(path=ROOT/f'{W}-{case}.jpg',quality=81)
  saved=p.evaluate('kmQaRead()');r=saved['entry'];world=json.loads(saved['world'])
  assert r['phase']=='terminal' and r['id']==prior['entry']['id']
  assert r['status']==('won' if is_level else 'timeout') and world['dungeonInterrupted'] is False
  assert world['bossLife']['xp_arena']['used']==1 and world['bossLife']['xp_arena']['lastAt']==prev['bossLife']['xp_arena']['lastAt']
  assert (world['level'],world['xp'],world['hp'],world['mp'])==((5,170,256,92) if is_level else (4,17,prev['hp'],prev['mp'])),world
  if is_level:
   assert r['reward']=={'xp':171,'levels':1} and (r['observed']['eHp'],r['observed']['status'])==(0,'won')
   invalid=p.evaluate("""r=>['hp','mp'].every(k=>{const f={...r},q=JSON.parse(f.world);q[k]++;f.world=JSON.stringify(q);return !kmQaValidTerminal(f,f.world)})""",r)
   assert invalid
  else:
   assert r['reward']=={'xp':0,'levels':0}
   assert r['observed']['clock']==0 and r['observed']['frame'] in (2250,2251,2252) and r['observed']['eHp']>0 and r['observed']['pHp']>0,r
   assert not p.evaluate("""r=>{r.observed.frame=34;return kmQaValidTerminal(r,r.world)}""",r)
  assert p.evaluate('localStorage.getItem(SAVE_V32)')==prior['world']
  if not hold:
   p.locator('#km3132Exit:visible').tap()
   wh=p.evaluate('({level:state.level,xp:state.xp,hp:state.player.hp,mp:state.player.mp,maxHp:state.player.maxHp,maxMp:state.player.maxMp})')
   assert (wh['level'],wh['xp'],round(wh['hp']),round(wh['mp']))==(world['level'],world['xp'],world['hp'],world['mp']),wh
  p.close();p=page();open_card(p)
  p.wait_for_function("document.getElementById('km3132Enter')?.textContent.includes('sonuçlandı')")
  assert p.locator('#km3132Enter:visible').is_disabled()
  assert p.evaluate('kmQaResume()') is False and p.evaluate('kmQaTerminal(true)') is False
  assert p.evaluate('kmQaRead()')==saved
  if is_level:assert p.evaluate('({lv:state.level,xp:state.xp,hp:state.player.hp,mp:state.player.mp})')=={'lv':5,'xp':170,'hp':256,'mp':92}
  result={'case':case,'width':W,'outcome':r['status'],'terminal':r['observed'],'reward':r['reward'],'before':[prev[k] for k in ('level','xp','hp','mp')],'after':[world[k] for k in ('level','xp','hp','mp')],'sameAdmission':True,'staleLocalMirrorIgnored':True,'durableTerminalByteEqual':True,'duplicateDenied':True,'nativeCloseBeforeUi':hold}
 assert not err,err
 (ROOT/f'{W}-{case}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result);b.close()
