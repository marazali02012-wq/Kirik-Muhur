from pathlib import Path
import json,os,sys,time
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.environ['KM_SEED_DIR'])
from seed_init import init
root=Path('.').resolve();width=int(sys.argv[1]);case=sys.argv[2]
seed=json.loads((Path(os.environ['KM_SEED_DIR'])/'seed.json').read_text())['save']
seed=json.loads(seed) if isinstance(seed,str) else seed
seed.update(level=4,xp=17,classId='guardian',gender='m')
errors=[]; suffix='?qa=xp-dungeon-wave-fixture&clock=natural&outcome=timeout'
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 cx=br.new_context(offline=True,viewport={'width':width,'height':800 if width==360 else 852},has_touch=True,is_mobile=True)
 cx.add_init_script(init)
 cx.add_init_script("const g=Crypto.prototype.getRandomValues;Crypto.prototype.getRandomValues=function(a){return a instanceof Uint32Array&&a.length===1?(a[0]=18383141,a):g.call(this,a)};")
 def page(query=suffix):
  t=cx.new_page();t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto((root/'clock.html').as_uri()+query,wait_until='domcontentloaded')
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=45000)
  return t
 def enter(t):
  for sel in ['#km3114Start','#km3106DungeonBtn:visible','[data-km3124-id="xpdungeon"]:visible']:
   t.locator(sel).tap()
  return t.locator('#km3132Enter:visible')
 p=page('#onizleme');p.evaluate("x=>records(JSON.stringify(x))",seed);p.close()
 p=page();b=enter(p);p.wait_for_function("!km328Writing&&!km328Pending");b.tap()
 p.wait_for_function("kmQaStatus.phase==='committed'&&km388Run?.qaInitial")
 x0=p.evaluate('kmQaRead()')
 assert x0['entry']['scene']['xp']==17 and x0['entry']['used']==1 and x0['entry']['clock']==150
 assert p.evaluate("!kmXpdClockOn&&km388Run.wave===1&&state.enemies.length===2")
 p.screenshot(path=f'first-{width}-{case}.jpg',quality=83)
 c=p.locator('#kmXpdClockControl')
 def resume(p):
  p.close();p=page();b=enter(p)
  p.wait_for_function("document.querySelector('#km3132Enter')?.textContent.includes('Aynı sahneyi')")
  b.tap();p.wait_for_function("['restored','clock-replay-refused'].includes(kmQaStatus.phase)")
  assert p.evaluate('kmQaStatus.phase')=='restored',p.evaluate('kmQaStatus')
  return p
 def open_terminal(p):
  p.close();p=page();b=enter(p)
  p.wait_for_function("document.querySelector('#km3132Enter')?.textContent.includes('Süre doldu')")
  assert b.is_disabled() and not p.locator('#km3132Retry:visible').count()
  return p

 assert x0['entry']['fixture']=='natural-timeout' and x0['entry']['scene']['player']['hp']==x0['entry']['scene']['player']['maxHp']
 assert x0['entry']['scene']['player']['healCd']==1000000 and p.evaluate("KM_QA_SLOT.endsWith('.clock.timeout')")
 assert json.loads(x0['world'])['hp']==180 and json.loads(x0['world'])['xp']==17
 p.evaluate("globalThis.__kmXpdClockAfter={then:ok=>{if(km388Run.qaFrame!==5)ok();}}")
 c.tap()
 t0=time.monotonic()
 p.wait_for_function("kmQaStatus.phase==='clock-committed'&&km388Run.qaFrame===5&&kmXpdClockBusy",timeout=16000)
 mid=p.evaluate('kmQaRead()');z=mid['entry']['stamp'];assert z['wave']==1 and z['player']['hp']==z['player']['maxHp'] and mid['world']==x0['world']
 p.screenshot(path=f'timeout-before-{width}.jpg',quality=84)
 p=resume(p);assert p.evaluate('kmXpdClockStamp()')==z and p.evaluate('kmQaRead()')==mid
 print(width,'frame 5 replayed; native timer running',flush=True)
 p.screenshot(path=f'timeout-restored-{width}.jpg',quality=84)
 if case=='abort':
  p.evaluate("""()=>{const native=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
    if(k===KM_QA_SLOT&&v.route==='natural-timeout-clock'){window.__terminalPutAborted=true;this.transaction.abort();return;}
    return native.call(this,v,k);
  }}""")
 else:
  p.evaluate("globalThis.__kmXpdClockAfter={then:ok=>{if(kmQaStatus.phase!=='clock-timeout-committed')ok();}}")
 p.evaluate("""globalThis.__probeNearEnd=false;const now=()=>{if((km388Run?.qaFrame||0)>=3749){window.__probeNearEnd=true;return;}requestAnimationFrame(now)};requestAnimationFrame(now)""")
 p.locator('#kmXpdClockControl').tap()
 p.wait_for_function("['clock-timeout-committed','clock-refused'].includes(kmQaStatus.phase)",timeout=425000)
 if case=='abort':
  assert p.evaluate('kmQaStatus.phase')=='clock-refused' and p.evaluate('__terminalPutAborted')
  last=p.evaluate('kmQaRead()');lb=last['entry']
  assert lb['phase']=='clock-active' and lb['stamp']['wave']==1 and lb['frame']==3749 and lb['stamp']['player']['hp']>0
  assert last['world']==x0['world'] and json.loads(last['world'])['xp']==17
  assert p.evaluate("km388Run.qaFinishObserved==='timeout'&&km388Run.qaFrame")==lb['frame']+1
  p=resume(p);assert p.evaluate('kmXpdClockStamp()')==lb['stamp'] and p.evaluate('kmQaRead()')==last
  p.locator('#kmXpdClockControl').tap()
  p.wait_for_function("kmQaStatus.phase==='clock-timeout-committed'&&!kmXpdClockBusy",timeout=12000)
  assert p.locator('#modalBody h1').text_content()=='SÜRE DOLDU' and '+0 XP' in p.locator('#modalBody').inner_text()
  assert not p.locator('#km3132Retry:visible').count()
  p.screenshot(path=f'timeout-panel-{width}.jpg',quality=84)
 else:
  assert p.evaluate('kmQaStatus.phase')=='clock-timeout-committed',p.evaluate('kmQaStatus')
  assert p.evaluate("kmXpdClockBusy&&km388Run.status==='active'&&km388Run.qaFinishObserved==='timeout'&&state.player.hp===state.player.maxHp")
 end=p.evaluate('kmQaRead()');receipt=end['entry']
 assert receipt['phase']=='terminal-negative' and receipt['route']=='natural-timeout-clock' and receipt['status']=='timeout'
 o=receipt['observed'];assert o['frame']==receipt['fromFrame']+1 and o['frame']==3750 and o['hp']==x0['entry']['scene']['player']['maxHp'] and o['alive']==2 and o['wave']==1 and o['left']==0
 assert receipt['used']==1 and receipt['id']==x0['entry']['id'] and receipt['priorWorld']==x0['world']
 assert receipt['reward']=={'xp':0,'levels':0}
 w=json.loads(end['world']);prior=json.loads(x0['world'])
 diff=sorted(k for k in w if w[k]!=prior.get(k))
 assert diff==['dungeonInterrupted','savedAt'],diff
 assert w['xp']==17 and w['level']==4 and w['hp']==prior['hp'] and w['mp']==prior['mp'] and w['bossLife']['xp_dungeon']['used']==1 and w['dungeonInterrupted'] is False
 for i in range(2):
  p=open_terminal(p);assert p.evaluate('kmQaRead()')==end and p.evaluate('state.xp')==17 and p.evaluate('kmQaResume()') is False
  assert not errors
 p.screenshot(path=f'timeout-reopened-{width}.jpg',quality=84)
 denied=p.evaluate('''r=>[
  kmXpdNegValid({...r,reward:{xp:1,levels:0}},r.world),
  kmXpdNegValid({...r,fromFrame:r.fromFrame-1},r.world),
  kmXpdNegValid({...r,status:'lost'},r.world),
  kmXpdNegValid({...r,observed:{...r.observed,left:.04}},r.world)
 ]''',receipt)
 assert denied==[False,False,False,False],denied
 p.close();p=page('?qa=xp-dungeon-wave-fixture&clock=natural&outcome=timeout&negative=1')
 assert p.evaluate('!KM_XPD_CLOCK_TIMEOUT&&!KM_QA_SLOT.endsWith(".timeout")')
 assert p.evaluate('kmQaRead()')['entry'] is None
 assert p.evaluate('(r)=>kmXpdNegValid(r,r.world)',receipt) is False
 assert p.evaluate("state.xp===17&&state.bossLife?.xp_dungeon?.used===1") and not errors
 out=dict(width=width,case=case,midFrame=z['frame'],used=w['bossLife']['xp_dungeon']['used'],
   before=prior['xp'],after=w['xp'],worldHP=[prior['hp'],w['hp']],award=receipt['reward']['xp'],
   fromFrame=receipt['fromFrame'],observed=o,wall_seconds=round(time.monotonic()-t0,2),twoReopens=True,crossFixtureRejected=True,mutationsRejected=len(denied),diff=diff,errors=errors)
 (root/f'TIMEOUT-{width}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out)
