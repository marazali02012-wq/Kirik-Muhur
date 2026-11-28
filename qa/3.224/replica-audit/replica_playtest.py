from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
root=Path(sys.argv[1]).resolve()
s=(root/'index.html').read_text().replace("const KM220_PREVIEW=location.hash==='#onizleme';","const KM220_PREVIEW=true;")
out=Path(sys.argv[2] if len(sys.argv)>2 else 'replica-playtest-evidence');out.mkdir(parents=True,exist_ok=True);results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':320,'height':568},device_scale_factor=1,is_mobile=True,has_touch=True)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate("Object.defineProperty(window,'indexedDB',{get(){throw new Error('storage blocked')}});Object.defineProperty(window,'localStorage',{get(){throw new Error('storage blocked')}});")
 page.set_content(s,wait_until='domcontentloaded',timeout=30000)
 page.locator('#km3114Start').click(timeout=5000)
 for i in range(3):page.locator('#km329Next').click(timeout=10000)
 assert page.locator('#app').get_attribute('data-km-screen')=='world'
 page.screenshot(path=out/'world-320.png')
 page.evaluate("""()=>{state.paused=false;state.level=10;state.questRewards=state.questRewards.filter(id=>!id.startsWith('lv335-'));km335CheckLevelRewards();window.__r=km325RewardQueue.find(r=>r.id==='lv335-10');if(!window.__r||!window.__r.items.length)throw Error('Missing gear reward');window.__before=JSON.stringify([state.coins,state.materials,state.gearSeq,state.questRewards]);km335CheckLevelRewards();}""")
 assert page.evaluate('JSON.stringify([state.coins,state.materials,state.gearSeq,state.questRewards])===window.__before')
 for kind in ['level','quest']:
  for w,h in [(320,568),(360,800),(393,852),(412,915)]:
   page.set_viewport_size({'width':w,'height':h})
   page.evaluate("""kind=>{if(km325RewardOpen){km325RewardOpen=false;closeModal();}const r={...window.__r,id:kind==='level'?'lv335-10':'test-quest-'+innerWidth};if(kind==='quest')Object.assign(r,{kind:'mission',npc:'Orman Gözcüsü',title:'Ormanın İzleri',xp:95,levelBefore:9,levelAfter:10,sprite:'elder',line:'Görevi tamamladın. Yolun açık olsun.',unlock:'Sisli Vadi'});km325ShowReward(r);clearTimeout(km325RewardTimer);}""",kind)
   page.wait_for_timeout(100)
   d=page.evaluate("""()=>{let p=document.querySelector('#modalBody'),r=p.getBoundingClientRect(),br=document.querySelector('#km325RewardOk').getBoundingClientRect();return {overflow:p.scrollWidth>p.clientWidth+2,buttonVisible:br.top>=0&&br.bottom<=innerHeight+1&&br.bottom<=r.bottom+1,buttonBottom:Math.round(br.bottom),panelHeight:p.clientHeight,scrollHeight:p.scrollHeight}}""")
   page.screenshot(path=out/f'{kind}-{w}.png')
   page.locator('#km325RewardOk').click(timeout=4000)
   d['returnsToWorld']=page.evaluate("document.querySelector('#modal').classList.contains('hidden')&&!state.paused&&!km325RewardOpen")
   d.update(kind=kind,width=w,height=h);results.append(d);print(d,flush=True)
 (out/'results.json').write_text(json.dumps({'cases':results,'pageErrors':errors},indent=2))
 b.close()
 assert not errors and len(results)==8 and all(not r['overflow'] and r['buttonVisible'] and r['returnsToWorld'] for r in results)
