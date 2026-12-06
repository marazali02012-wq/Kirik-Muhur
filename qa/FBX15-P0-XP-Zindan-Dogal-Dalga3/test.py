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
 p.wait_for_function("km388Run?.wave===2&&km388Run.qaFrame===150")
 one=p.evaluate('kmQaRead()')
 assert one['entry']['wave']==2 and one['entry']['stamp']['seed']==3320102150
 p.evaluate("""globalThis.__kmXpdClockAfter={then:ok=>{
  if((km388Run.wave===2&&kmNormalCast)||km388Run.wave===3)return;
  ok();
 }}""")
 p.wait_for_function("kmQaStatus.phase==='clock-committed'&&kmQaStatus.wave===2&&!!kmNormalCast&&kmXpdClockBusy",timeout=28000)
 middle=p.evaluate('kmQaRead()');m=middle['entry']['stamp']
 assert m['pending'][0] is not None and m['player']['attackAnim']>0 and m['frame']>150
 assert middle['entry']['used']==1 and middle['world']==x0['world']
 p.screenshot(path=f'pending-{width}.jpg',quality=84)
 p=resume(p)
 assert p.evaluate('kmXpdClockStamp()')==m and p.evaluate('kmQaRead()')==middle
 assert p.evaluate('kmNormalCast.owner===state.player&&kmNormalCast.wave===state.enemies&&state.enemies.includes(kmNormalCast.e)')
 p.screenshot(path=f'restored-pending-{width}.jpg',quality=84)
 # Track the next actual hit on the same target; do not call combat functions directly.
 target=m['pending'][0]
 before=next(e['hp'] for e in m['foes'] if e['id']==target)
 p.locator('#kmXpdClockControl').tap()
 p.wait_for_function("([id,hp])=>state.enemies.some(e=>e.id===id&&e.hp<hp)",arg=[target,before])
 landed=p.evaluate("id=>({hp:state.enemies.find(e=>e.id===id)?.hp,frame:km388Run.qaFrame})",target)
 assert landed['hp']<before and landed['frame']>m['frame']
 p.evaluate("globalThis.__kmXpdClockAfter={then:ok=>{if(kmQaStatus.wave!==3)ok();}}")
 p.wait_for_function("kmQaStatus.wave===3&&kmQaStatus.phase==='clock-committed'&&kmXpdClockBusy",timeout=30000)
 end=p.evaluate('kmQaRead()'); z=end['entry']['stamp']
 assert z['wave']==3 and z['frame']>landed['frame'] and 0<z['clock']<143
 assert z['player']['hp']>20 and end['world']==x0['world'] and end['entry']['used']==1
 assert end['entry']['id']==x0['entry']['id'] and len(z['foes'])>0
 assert abs(z['clock']-(150-.04*z['frame']))<1e-7
 p=resume(p)
 assert p.evaluate('kmXpdClockStamp()')==z and p.evaluate('kmQaRead()')==end and not errors
 assert p.locator('#kmXpdClockControl').is_disabled()
 hud=p.locator('#trackBtn').inner_text()
 t=max(0,__import__('math').ceil(z['clock']-1e-9));assert hud.endswith(f'{t//60}:{t%60:02}'),hud
 p.screenshot(path=f'wave3-{width}.jpg',quality=84)
 out=dict(width=width,closeFrame=m['frame'],closeClock=m['clock'],closeSeed=m['seed'],pending=m['pending'],attackAnim=m['player']['attackAnim'],
  targetBefore=before,targetAfter=landed,final={k:z[k] for k in ['wave','frame','clock','seed']},foes=[e['hp'] for e in z['foes']],
  hp=z['player']['hp'],mp=z['player']['mp'],xp=17,used=1,hud=hud,errors=errors)
 (root/f'WAVE3-{width}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(out,ensure_ascii=False))
