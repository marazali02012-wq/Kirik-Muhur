"""Dungeon and tower UI gate: genuine menus, rights, floors and entry."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
proof={'width':width,'passed':False,'errors':[],'checks':[]}
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 try:
  c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
  t=c.new_page();t.on('pageerror',lambda e:proof['errors'].append(str(e)))
  t.goto(html.resolve().as_uri());t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(300)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'",timeout=30000)
  t.evaluate("""()=>{closeModal();stopMissionMovement();state.autoBattle=false;state.autoPath=false;state.manual156=true;state.paused=true;}""")
  def snap():
   return t.evaluate("""()=>({coins:state.coins,dust:state.materials,life:km3101San(state.bossLife),wallet:km3103Wallet(state),fate:km3158Ledger(state),inv:[...state.inv]})""")
  def metric(selector,label):
   t.wait_for_timeout(300)
   t.screenshot(path=str(out/f'{label}.png'))
   m=t.evaluate("""selector=>{const r=document.querySelector(selector),f=r.querySelector('.kmRefDungeonFoot,.kmRefTowerFoot'),rect=f.getBoundingClientRect();return {overflow:r.scrollWidth>r.clientWidth+2,foot:rect.toJSON(),viewport:innerHeight,buttons:[...f.querySelectorAll('button')].map(e=>e.getBoundingClientRect().height)}}""",selector)
   assert not m['overflow'] and m['foot']['bottom']<=m['viewport']+2 and min(m['buttons'])>=43.5,m
   if selector=='.kmRefDungeon':
    contrast=t.evaluate("""()=>{const lum=c=>{const a=c.match(/[0-9.]+/g).slice(0,3).map(Number).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]};return [...document.querySelectorAll('.kmRefDungeon .km3126tile b,.kmRefDungeon .km3126tile small,.kmRefDungeon .km3126tile em')].map(e=>{const p=e.closest('button'),c=getComputedStyle(p),x=lum(getComputedStyle(e).color),y=lum(c.backgroundColor);return {text:e.textContent,ratio:(Math.max(x,y)+.05)/(Math.min(x,y)+.05),image:c.backgroundImage}})}""")
    assert contrast and all(x['ratio']>=4.5 and x['image']=='none' for x in contrast),contrast
    proof.setdefault('contrast',[]).extend(contrast)
   proof['checks'].append(label)
  t.evaluate("km3106Menu('dungeon')")
  t.locator('.kmRefDungeon').wait_for()
  prior=snap()
  for i in range(3):
   t.locator('[data-km3124-tab]').nth(i).tap()
   assert t.locator('[data-km3124-tab]').nth(i).get_attribute('aria-selected')=='true'
   metric('.kmRefDungeon',f'dungeon-tab-{i}')
  assert snap()==prior
  t.locator('[data-km3124-tab]').nth(1).tap()
  # A locked tower is still available for read-only inspection via the original function.
  t.evaluate("km3106Menu('tower')")
  t.locator('.kmRefTower').wait_for()
  assert t.locator('#km3106Challenge').is_disabled()
  t.wait_for_function("document.querySelector('#kmRefTowerPortrait')?.dataset.towerModel")
  metric('.kmRefTower','tower-locked')
  # QA-only contact sheet. Use the actual ten unique definitions and exactly the live portrait renderer.
  portraits=t.evaluate("""async()=>{const defs=[...new Map(KM3105_TOWER.map(d=>[d.visual,d])).values()];const root=document.createElement('div');root.id='qaTowerSheet';root.style.cssText='position:fixed;z-index:2147483647;inset:0 0 auto;background:#30271e;color:#f5e5c5;padding:4px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px;font:12px sans-serif';document.body.append(root);const results=[];for(const d of defs){const card=document.createElement('div');card.style.cssText='text-align:center;border:1px solid #94794e;padding:2px';const cv=document.createElement('canvas');cv.width=128;cv.height=110;cv.style.cssText='display:block;width:100%;max-height:96px;object-fit:contain;margin:auto';const name=document.createElement('div');name.textContent=d.guardian;card.append(cv,name);root.append(card);const ok=await kmRefTowerPortrait(d,cv);const data=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;let count=0,x0=cv.width,y0=cv.height,x1=-1,y1=-1;for(let y=0;y<cv.height;y++)for(let x=0;x<cv.width;x++)if(data[(y*cv.width+x)*4+3]>32){count++;x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y)}results.push({kind:d.visual,name:d.guardian,ok,model:cv.dataset.towerModel,ratio:Math.max((x1-x0+1)/cv.width,(y1-y0+1)/cv.height),pixels:count});}return results}""")
  assert len(portraits)==10 and all(x['ok'] and x['kind']==x['model'] and x['ratio']>=.75 and x['pixels']>=100 for x in portraits),portraits
  proof['portraits']=portraits
  t.locator('#qaTowerSheet').screenshot(path=str(out/'tower-ten-guardians.png'))
  t.evaluate("()=>document.querySelector('#qaTowerSheet').remove()")
  assert t.locator('#km3159Floors .km3106floor').count()==10
  t.locator('#km3161Jump').select_option('49')
  assert '491' in t.locator('#km3159Title').inner_text()
  assert '500' in t.locator('#km3159Floors').inner_text()
  assert t.locator('#km3106Challenge').is_disabled()
  t.locator('#km3161Jump').select_option('0')
  assert snap()==prior
  t.locator('#km3114HubBack').tap()
  assert t.locator('.kmRefDungeon').count()==1
  assert t.evaluate("""async()=>{state.level=150;state.xp=0;state.missionIndex=46;for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();state.player.hp=state.player.maxHp;return await km390Checkpoint()}""")
  for _ in range(80):
   t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}")
   t.wait_for_timeout(100)
   if t.evaluate("km325RewardOpen"):t.locator('#km325RewardOk').tap();continue
   if not t.evaluate("km325RewardQueue.length"):break
  t.evaluate("()=>{closeModal();stopMissionMovement();state.autoBattle=false;state.autoPath=false;state.paused=true;}")
  t.evaluate("km3106Menu('tower')")
  t.wait_for_function("document.querySelector('#kmRefTowerPortrait')?.dataset.towerModel")
  metric('.kmRefTower','tower-open')
  assert t.locator('#km3106Challenge').is_enabled()
  t.locator('.kmRefTowerRewards summary').tap()
  assert t.locator('#km3159Loot').is_visible()
  t.screenshot(path=str(out/'tower-rewards.png'))
  t.locator('.kmRefTowerRewards summary').tap()
  assert t.locator('#km3159Claim').is_disabled()
  t.locator('#km3161Jump').select_option('49')
  assert t.locator('#km3106Challenge').is_enabled()
  # Browsing later floors does not unlock or change the next battle.
  t.locator('#km3106Challenge').tap()
  t.wait_for_function("km388Run?.status==='active'",timeout=20000)
  assert t.evaluate("km388Run.def.kind==='tower'&&km388Run.def.floor===1")
  proof['checks'].append('actual-floor-1')
  c.close();proof['passed']=not proof['errors'] and len(proof['checks'])==6
 except Exception as e:proof['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));print(json.dumps(proof,ensure_ascii=False),flush=True);b.close()
sys.exit(0 if proof['passed'] else 1)
