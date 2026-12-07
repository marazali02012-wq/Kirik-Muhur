"""Real browser boss lobby: read-only selection, actual admission rules, legacy navigation."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
proof={'width':width,'passed':False,'errors':[],'checks':[]}
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 try:
  for tab in ['1','2','3']:
   c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
   t=c.new_page();t.on('pageerror',lambda e:proof['errors'].append(str(e)))
   t.goto(html.resolve().as_uri());t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
   t.locator('#km3114Start').tap()
   for _ in range(4):
    t.wait_for_timeout(300)
    if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
   t.wait_for_function("state.mode==='game'",timeout=30000)
   t.evaluate("""()=>{closeModal();stopMissionMovement();state.autoBattle=false;state.autoPath=false;state.manual156=true;state.paused=true;}""")
   assert t.evaluate("""async()=>{state.level=150;state.xp=0;state.coins=5000;state.missionIndex=46;for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();state.player.hp=state.player.maxHp;return await km390Checkpoint()}""")
   for _ in range(80):
    t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}")
    t.wait_for_timeout(100)
    if t.evaluate("km325RewardOpen"):t.locator('#km325RewardOk').tap();continue
    if not t.evaluate("km325RewardQueue.length"):break
   t.evaluate("()=>{closeModal();stopMissionMovement();state.autoBattle=false;state.autoPath=false;state.paused=true;}")
   t.wait_for_function("!km328Writing",timeout=15000)
   t.evaluate("km3124Category('boss')")
   t.locator('.kmRefBoss').wait_for()
   t.locator('[data-km27tab="'+tab+'"]').tap()
   def snap():
    return t.evaluate("""()=>({coins:state.coins,materials:state.materials,life:km3101San(state.bossLife),wallet:km3103Wallet(state),sessions:km27San(state.bz27),inv:[...state.inv],gear:JSON.stringify(state.gear)})""")
   def metric(label):
    t.wait_for_timeout(400)
    m=t.evaluate("""()=>{const r=document.querySelector('.kmRefBoss').getBoundingClientRect(),b=document.querySelector('#modalBody').getBoundingClientRect();return {root:r.toJSON(),body:b.toJSON(),inner:innerHeight,width:innerWidth,buttons:[...document.querySelectorAll('.kmRefBossFoot button,.km3106head button')].map(x=>({id:x.id,text:x.textContent,region:x.hasAttribute('data-kmref-region'),...x.getBoundingClientRect().toJSON()})),overflow:document.querySelector('.kmRefBoss').scrollWidth>document.querySelector('.kmRefBoss').clientWidth+2}}""")
    assert not m['overflow'],m
    assert all(x['height']>=43.5 and x['bottom']<=min(m['inner'],m['body']['bottom'])+2 and (x['region'] or x['right']<=m['width']+2) for x in m['buttons']),m
    contrasts=t.evaluate("""()=>{const lum=c=>{const a=c.match(/[0-9.]+/g).slice(0,3).map(Number).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]};return [...document.querySelectorAll('.kmRefBossHero span,.kmRefBossHero small,.kmRefBossLoot small,.kmRefBossItem small')].map(e=>{const p=e.closest('.kmRefBossHero,.kmRefBossLoot,.kmRefBossItem');const a=lum(getComputedStyle(e).color),b=lum(getComputedStyle(p).backgroundColor);return {text:e.textContent,ratio:(Math.max(a,b)+.05)/(Math.min(a,b)+.05)}})}""")
    assert all(x['ratio']>=4.5 for x in contrasts),contrasts
    if tab!='3':
     assert t.locator('.kmRefBossRegions').evaluate("e=>e.scrollWidth>=e.clientWidth")
    row_contrast=min((x['ratio'] for x in contrasts),default=99)
    t.screenshot(path=str(out/f'{tab}-{label}.png'));proof['checks'].append({'tab':tab,'label':label,'metrics':m,'minimumContrast':row_contrast})
   prior=snap();metric('initial')
   if tab!='3':
    t.locator('[data-kmref-region="7"]').tap()
    assert t.locator('[data-km27reg]').is_disabled() and t.locator('.kmRefBossHero').inner_text().find('henüz boss')>=0
    metric('empty-region')
    t.locator('[data-kmref-region="2"]').tap()
    assert t.locator('[data-kmref-pick]').count()==5
   picks=t.locator('[data-kmref-pick]')
   assert picks.count()>=3
   # Real drop table is read, no random generation or wallet mutation by selection.
   t.evaluate("()=>{window.__oldBossLoot=km27Loot;km27Loot=()=>{throw Error('random loot on preview')}}")
   picks.nth(1).tap();metric('selected')
   assert snap()==prior,(snap(),prior)
   t.evaluate("()=>{km27Loot=window.__oldBossLoot;return true}")
   if tab=='3':
    assert t.locator('[data-km27go]').is_enabled()
    t.locator('[data-km27go]').tap();t.wait_for_function("km388Run?.status==='active'",timeout=20000)
    assert t.evaluate("km388Run.def.bz==='3'")
    assert t.evaluate("km3103Wallet(km388Run.snapshot).tickets")==prior['wallet']['tickets']-2
   else:
    t.locator('[data-km27reg]').tap()
    t.wait_for_function("tab=>!!km27Ses(tab)",arg=tab)
    entered=snap();assert entered['sessions']['b'+tab]['reg']==2
    if tab=='1':assert entered['coins']==prior['coins']-t.evaluate("km27Fee(2)")
    else:assert entered['coins']==prior['coins'] and entered['sessions']['b2d']['used']==prior['sessions']['b2d']['used']+1
    assert t.locator('[data-kmref-region="1"]').is_disabled()
    metric('admitted')
    assert t.locator('[data-km27go]').is_enabled()
    t.locator('[data-km27go]').tap();t.wait_for_function("km388Run?.status==='active'",timeout=20000)
    assert t.evaluate("tab=>km388Run.def.bz===tab",tab)
   proof['checks'].append({'tab':tab,'battle':True})
   c.close()
  c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
  t=c.new_page();t.goto(html.resolve().as_uri());t.wait_for_function("km328Booted");t.locator('#km3114Start').tap()
  for _ in range(4):
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
   t.wait_for_timeout(250)
  t.evaluate("km3124Category('boss')")
  t.locator('#kmRefBossOther').tap();assert t.locator('[data-km3126-boss]').count()==3
  t.locator('[data-km3124-tab]').first.tap();assert t.locator('.kmRefBoss').count()==1
  t.locator('#km3106Close').tap();assert t.locator('#modal').evaluate("e=>e.classList.contains('hidden')")
  c.close()
  proof['passed']=not proof['errors'] and sum(x.get('battle',False) for x in proof['checks'])==3
 except Exception as e:proof['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));print(json.dumps(proof,ensure_ascii=False),flush=True);b.close()
sys.exit(0 if proof['passed'] else 1)
