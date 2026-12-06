from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.environ['KM_SEED_DIR'])
from seed_init import init
root=Path('.').resolve();width=int(sys.argv[1]);case=sys.argv[2]
seed=json.loads((Path(os.environ['KM_SEED_DIR'])/'seed.json').read_text())['save']
seed=json.loads(seed) if isinstance(seed,str) else seed
seed.update(level=4,xp=17,classId='guardian',gender='m')
errors=[]; suffix='?qa=xp-dungeon-wave-fixture&clock=natural'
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
 c=p.locator('#kmXpdClockControl');c.tap()
 def resume(p):
  p.close();p=page();b=enter(p)
  p.wait_for_function("document.querySelector('#km3132Enter')?.textContent.includes('Aynı sahneyi')")
  b.tap();p.wait_for_function("['restored','clock-replay-refused'].includes(kmQaStatus.phase)")
  assert p.evaluate('kmQaStatus.phase')=='restored',p.evaluate('kmQaStatus')
  return p
 def resume(p):
  p.close();p=page();b=enter(p)
  p.wait_for_function("document.querySelector('#km3132Enter')?.textContent.includes('Aynı sahneyi')")
  b.tap();p.wait_for_function("['restored','clock-replay-refused'].includes(kmQaStatus.phase)")
  assert p.evaluate('kmQaStatus.phase')=='restored',p.evaluate('kmQaStatus')
  return p
 def open_terminal(p):
  p.close();p=page();b=enter(p)
  p.wait_for_function("document.querySelector('#km3132Enter')?.textContent.includes('Zafer kaydedildi')")
  assert b.is_disabled() and not p.locator('#km3132Retry:visible').count()
  return p
 p.wait_for_function("km388Run?.qaFrame>=372||kmQaStatus.phase==='clock-refused'",timeout=56000)
 assert p.evaluate('kmQaStatus.phase')!='clock-refused',p.evaluate('kmQaStatus')
 p.evaluate("""globalThis.__kmXpdClockAfter={then:ok=>{
  if((km388Run.wave===3&&km388Run.qaFrame>388&&kmNormalCast))return; ok();
 }}""")
 p.wait_for_function("kmQaStatus.phase==='clock-committed'&&kmQaStatus.wave===3&&km388Run.qaFrame>388&&!!kmNormalCast&&kmXpdClockBusy",timeout=24000)
 mid=p.evaluate('kmQaRead()');z=mid['entry']['stamp'];assert z['wave']==3 and z['pending'] and z['player']['hp']>20 and mid['world']==x0['world']
 p.screenshot(path=f'wave3-mid-{width}.jpg',quality=84)
 p=resume(p);assert p.evaluate('kmXpdClockStamp()')==z and p.evaluate('kmQaRead()')==mid
 assert p.evaluate('kmNormalCast.owner===state.player&&kmNormalCast.wave===state.enemies&&state.enemies.includes(kmNormalCast.e)')
 p.screenshot(path=f'wave3-restored-{width}.jpg',quality=84)
 if case=='abort':
  p.evaluate("""()=>{const native=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
    if(k===KM_QA_SLOT&&v.phase==='terminal'){this.transaction.abort();return;}
    return native.call(this,v,k);
  }}""")
 else:
  p.evaluate("globalThis.__kmXpdClockAfter={then:ok=>{if(kmQaStatus.phase!=='clock-win-committed')ok();}}")
 p.locator('#kmXpdClockControl').tap()
 p.wait_for_function("['clock-win-committed','clock-refused'].includes(kmQaStatus.phase)",timeout=54000)
 if case=='abort':
  assert p.evaluate('kmQaStatus.phase')=='clock-refused'
  last=p.evaluate('kmQaRead()');lb=last['entry']
  assert lb['phase']=='clock-active' and lb['stamp']['wave']==3 and lb['frame']>z['frame']
  assert last['world']==x0['world'] and json.loads(last['world'])['xp']==17
  assert p.evaluate("km388Run.qaFinishObserved==='won'&&km388Run.qaFrame")==lb['frame']+1
  p=resume(p);assert p.evaluate('kmXpdClockStamp()')==lb['stamp'] and p.evaluate('kmQaRead()')==last
  p.locator('#kmXpdClockControl').tap()
  p.wait_for_function("kmQaStatus.phase==='clock-win-committed'&&!kmXpdClockBusy",timeout=22000)
  p.screenshot(path=f'win-panel-{width}.jpg',quality=84)
 else:
  assert p.evaluate('kmQaStatus.phase')=='clock-win-committed',p.evaluate('kmQaStatus')
  assert p.evaluate("kmXpdClockBusy&&km388Run.status==='active'&&km388Run.qaFinishObserved==='won'")
 end=p.evaluate('kmQaRead()');receipt=end['entry']
 assert receipt['phase']=='terminal' and receipt['route']=='natural-clock' and receipt['status']=='won'
 assert receipt['observed']['step']==receipt['fromFrame']+1 and receipt['observed']['alive']==0 and receipt['observed']['foes']==4
 assert receipt['used']==1 and receipt['id']==x0['entry']['id'] and receipt['priorWorld']==x0['world']
 w=json.loads(end['world']);prior=json.loads(x0['world'])
 diff=sorted(k for k in w if w[k]!=prior.get(k))
 assert diff==['bossLife','dungeonInterrupted','savedAt','xp'],diff
 assert w['xp']==321 and w['level']==4 and w['bossLife']['xp_dungeon']['used']==1 and w['dungeonInterrupted'] is False
 p=open_terminal(p);assert p.evaluate('kmQaRead()')==end and p.evaluate('state.xp')==321 and p.evaluate('kmQaResume()') is False
 assert not errors
 p.screenshot(path=f'win-reopened-{width}.jpg',quality=84)
 p=open_terminal(p);assert p.evaluate('kmQaRead()')==end and p.evaluate('state.xp')==321 and not errors
 out=dict(width=width,case=case,midFrame=z['frame'],midPending=z['pending'],used=w['bossLife']['xp_dungeon']['used'],
  before=prior['xp'],after=w['xp'],award=receipt['reward']['xp'],fromFrame=receipt['fromFrame'],observed=receipt['observed'],twoReopens=True,diff=diff,errors=errors)
 (root/f'TERMINAL-{width}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out)

