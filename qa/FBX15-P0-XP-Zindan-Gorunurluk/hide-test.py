from pathlib import Path
import json,os,sys,time
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.environ['KM_SEED_DIR'])
from seed_init import init
root=Path('.').resolve();width=int(sys.argv[1]);case=sys.argv[2]; assert case in ('native','synthetic')
seed=json.loads((Path(os.environ['KM_SEED_DIR'])/'seed.json').read_text())['save']
seed=json.loads(seed) if isinstance(seed,str) else seed
seed.update(level=4,xp=17,classId='guardian',gender='m')
errors=[]; suffix='?qa=xp-dungeon-wave-fixture&clock=natural&outcome=timeout'
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'],headless=os.getenv('KM_HEADED')!='1',ignore_default_args=['--disable-backgrounding-occluded-windows','--disable-background-timer-throttling','--disable-renderer-backgrounding'])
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
 p=page();p.bring_to_front();b=enter(p);p.wait_for_function("!km328Writing&&!km328Pending");b.tap()
 p.wait_for_function("kmQaStatus.phase==='committed'&&km388Run?.qaInitial")
 assert p.evaluate("document.visibilityState==='visible'&&!document.hidden&&!kmXpdClockOn")
 p.evaluate("""()=>{
  window.vis=[];
  document.addEventListener('visibilitychange',e=>vis.push([document.visibilityState,document.hidden,
    e.isTrusted,km388Run?.qaFrame||0,kmXpdClockEpoch]));
  window.holdAt=5;
  globalThis.__kmXpdClockAfter={then:ok=>{if(km388Run.qaFrame===holdAt)window.releaseClock=ok;else ok();}};
 }""")
 button=p.locator('#kmXpdClockControl')
 button.tap()
 p.wait_for_function("kmQaStatus.phase==='clock-committed'&&km388Run.qaFrame===5&&kmXpdClockOn&&typeof releaseClock==='function'",timeout=20000)
 obs="async()=>({data:await kmQaRead(),stamp:kmXpdClockStamp()})"
 before=p.evaluate(obs)
 assert before['data']['entry']['stamp']==before['stamp'] and before['data']['entry']['used']==1
 prior=json.loads(before['data']['world'])
 assert [prior['level'],prior['xp'],prior['hp'],prior['bossLife']['xp_dungeon']['used']]==[4,17,180,1]
 epoch=p.evaluate('kmXpdClockEpoch')
 if case=='synthetic':
  # A notification with the real getter unchanged must not stop the game.
  p.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
  assert p.evaluate("document.visibilityState==='visible'&&kmXpdClockOn&&vis.at(-1)[2]===false")
  assert p.evaluate("kmXpdClockEpoch")==epoch
  p.evaluate("vis.length=0")
 p.screenshot(path=f'BEFORE-{width}-{case}.png')
 q=cx.new_page()
 q.goto("data:text/html,<title>Visibility control tab</title><p>Local QA reference tab only.</p>")
 q.bring_to_front()
 if case=='synthetic':
  assert p.evaluate("document.visibilityState==='visible'&&vis.length===0"),"Use native mode if real tab switching works"
  p.evaluate("""()=>{window.qaVisibility='hidden';for(const k of ['visibilityState','hidden'])
   Object.defineProperty(document,k,{configurable:true,get:()=>k==='visibilityState'?qaVisibility:qaVisibility==='hidden'});
   document.dispatchEvent(new Event('visibilitychange'));}""")
 observed=p.evaluate("({visibility:document.visibilityState,hidden:document.hidden,events:vis,clockOn:kmXpdClockOn,frame:km388Run.qaFrame})")
 if case=='native' and observed['visibility']!='hidden':
  print("NATIVE NOT OBSERVED AT TAB ACTIVATION:",observed,flush=True)
 p.wait_for_function("document.visibilityState==='hidden'&&document.hidden&&!kmXpdClockOn",polling=50,timeout=3500)
 assert p.evaluate("vis.at(-1)[2]")== (case=='native') and p.evaluate('kmXpdClockEpoch')>epoch
 hold=time.monotonic();p.evaluate("releaseClock()");q.wait_for_timeout(3000)
 assert p.evaluate("!kmXpdClockBusy&&!kmXpdClockOn&&km388Run.qaFrame===5")
 hidden=p.evaluate(obs);seconds=time.monotonic()-hold
 assert hidden==before
 p.bring_to_front()
 if case=='synthetic':
  p.evaluate("""()=>{delete document.visibilityState;delete document.hidden;document.dispatchEvent(new Event('visibilitychange'));}""")
 p.wait_for_function("document.visibilityState==='visible'&&!document.hidden",polling=50,timeout=5000)
 p.wait_for_timeout(400)
 assert p.evaluate(obs)==before and p.evaluate('!kmXpdClockOn')
 event=p.evaluate('vis')
 assert [e[:4] for e in event]==[['hidden',True,case=='native',5],['visible',False,case=='native',5]],event
 p.screenshot(path=f'RETURN-{width}-{case}.png')
 p.evaluate("holdAt=6;delete window.releaseClock");button.tap()
 p.wait_for_function("kmQaStatus.phase==='clock-committed'&&km388Run.qaFrame===6&&typeof releaseClock==='function'",timeout=12000)
 resumed=p.evaluate(obs)
 assert resumed['data']['entry']['stamp']==resumed['stamp']
 assert resumed['data']['world']==before['data']['world'] and resumed['data']['entry']['used']==1
 assert abs(resumed['stamp']['clock']-before['stamp']['clock']+.04)<1e-9
 p.screenshot(path=f'STEP-{width}-{case}.png')
 p.close();p=page();p.bring_to_front()
 b=enter(p);p.wait_for_function("document.querySelector('#km3132Enter')?.textContent.includes('Aynı sahneyi')")
 b.tap();p.wait_for_function("kmQaStatus.phase==='restored'")
 assert p.evaluate(obs)==resumed
 assert not errors,errors
 out=dict(width=width,case=case,browser=br.version,trustedNative=case=='native',visibility=event,
  observed_hidden_seconds=round(seconds,3),frame=[5,5,5,6,6],
  left=[before['stamp']['clock'],hidden['stamp']['clock'],before['stamp']['clock'],resumed['stamp']['clock']],
  rng=[before['stamp']['seed'],hidden['stamp']['seed'],resumed['stamp']['seed']],used=1,worldXP=17,worldHP=180,
  sameDurableAndRuntime=True,closeReplayed=True,exactNextFrame=True,unchangedGetterEventDidNotPause=case=='synthetic',errors=errors)
 (root/f'RESULT-{width}-{case}.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
