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
 if case=='pause':
  p.wait_for_function("(km388Run?.qaFrame||0)>=32&&!kmXpdClockBusy",timeout=15000)
  c.tap()
  p.wait_for_function("!kmXpdClockBusy&&!kmXpdClockOn")
  p.wait_for_timeout(150)
  paused=p.evaluate('kmQaRead()')
  assert paused['entry']['frame']>=32 and paused['entry']['wave']==1
  p.wait_for_timeout(420)
  assert p.evaluate('kmQaRead()')==paused
  p.screenshot(path=f'pause-{width}.jpg',quality=84)
  p.close();p=page();b=enter(p)
  p.wait_for_function("document.querySelector('#km3132Enter')?.textContent.includes('Aynı sahneyi')")
  b.tap();p.wait_for_function("['restored','clock-replay-refused'].includes(kmQaStatus.phase)")
  print('restored?',p.evaluate('kmQaStatus'),flush=True)
  assert p.evaluate('kmQaStatus.phase')=='restored'
  assert p.evaluate('kmXpdClockStamp()')==paused['entry']['stamp']
  assert p.evaluate('kmQaRead()')==paused and p.evaluate('!kmXpdClockOn')
  p.locator('#kmXpdClockControl').tap()
 elif case=='boundary-close':
  p.wait_for_function("(km388Run?.qaFrame||0)>=118&&!kmXpdClockBusy")
  p.evaluate("globalThis.__kmXpdClockAfter={then:ok=>{if(kmQaStatus.wave!==2)ok();}}")
 elif case=='refuse':
  p.wait_for_function("(km388Run?.qaFrame||0)>=22&&!kmXpdClockBusy")
  p.evaluate("""()=>{const native=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
    if(k===KM_QA_SLOT&&v.phase==='clock-active'){this.transaction.abort();return;}return native.call(this,v,k);
  }}""")
  p.wait_for_function("kmQaStatus.phase==='clock-refused'&&!kmXpdClockBusy")
  stable=p.evaluate('kmQaRead()')
  assert p.evaluate('km388Run.qaFrame')==stable['entry']['frame']+1 and p.evaluate('km388Run.qaTainted')
  p.close();p=page();b=enter(p);p.wait_for_function("document.querySelector('#km3132Enter')?.textContent.includes('Aynı sahneyi')")
  b.tap();p.wait_for_function("['restored','clock-replay-refused'].includes(kmQaStatus.phase)")
  assert p.evaluate('kmXpdClockStamp()')==stable['entry']['stamp'] and p.evaluate('kmQaRead()')==stable
  out=dict(width=width,case=case,recovered=stable['entry']['frame'],xp=17,used=1,errors=errors);assert not errors
  (root/f'result-{width}-{case}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
  print(json.dumps(out));sys.exit()
 p.wait_for_function("kmQaStatus.wave===2&&kmQaStatus.phase==='clock-committed'",timeout=27000)
 end=p.evaluate('kmQaRead()')
 assert end['world']==x0['world']==end['entry']['world'] and end['entry']['id']==x0['entry']['id']
 z=end['entry']['stamp']
 print({k:z[k] for k in ("wave","frame","clock","seed")},[e["hp"] for e in z["foes"]],flush=True);assert (z['wave'],z['frame'],z['seed'],len(z['foes']),[e['hp'] for e in z['foes']])==(2,150,3320102150,3,[145]*3)
 assert abs(z['clock']-(150-.04*z['frame']))<1e-7
 p.close();p=page();b=enter(p);p.wait_for_function("document.querySelector('#km3132Enter')?.textContent.includes('Aynı sahneyi')")
 b.tap();p.wait_for_function("['restored','clock-replay-refused'].includes(kmQaStatus.phase)")
 assert p.evaluate('kmQaStatus.phase')=='restored',p.evaluate('kmQaStatus')
 assert p.evaluate('kmXpdClockStamp()')==z and p.evaluate('kmQaRead()')==end and not errors
 assert p.locator('#kmXpdClockControl').is_disabled()
 p.screenshot(path=f'end-{width}-{case}.jpg',quality=84)
 out=dict(width=width,case=case,pauseFrame=paused['entry']['frame'] if case=='pause' else None,
  last={k:z[k] for k in ['frame','seed','clock','wave']},hp=z['player']['hp'],mp=z['player']['mp'],
  enemyHP=[e['hp'] for e in z['foes']],xp=17,used=1,error=errors)
 (root/f'result-{width}-{case}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
 print(json.dumps(out,ensure_ascii=False))
