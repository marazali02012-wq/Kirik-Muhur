from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
base=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(base.parent));from seed_init import init
s=json.loads((base.parent/'seed.json').read_text())['save'];s=json.loads(s) if isinstance(s,str) else s;s.update(level=4,xp=17,missionIndex=max(3,s.get('missionIndex',0)))
observe="""()=>({mode:state.mode,lv:state.level,xp:state.xp,hp:state.player.hp,mp:state.player.mp,run:km388Run&&{status:km388Run.status,wave:km388Run.wave,left:km388Run.left,def:km388Run.def.id,seed:km388Run.seed??null,enemies:state.enemies.map(e=>[e.id,e.hp,e.dead]),reward:km388Run.reward??null},ledger:(km388Run?.snapshot||state).bossLife?.xp_dungeon??null})"""
def menu(p):
 p.locator('#km3106DungeonBtn:visible').tap()
 p.locator('[data-km3124-id="xpdungeon"]:visible').tap()
 return p.locator('#km3132Enter:visible')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 cases=[]
 for w,h in [(360,800),(393,852)]:
  c=b.new_context(offline=True,viewport={'width':w,'height':h},has_touch=True,is_mobile=True);c.add_init_script(init)
  p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(base.as_uri()+'#onizleme',wait_until='domcontentloaded');p.evaluate('x=>records(JSON.stringify(x))',s);p.close()
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(base.as_uri(),wait_until='domcontentloaded');p.wait_for_function('typeof km328Booted!=="undefined"&&km328Booted',timeout=60000)
  p.locator('#km3114Start').tap();input_=menu(p);assert input_.is_enabled();input_.tap()
  p.wait_for_function("km388Run?.status==='active'&&km388Run?.def?.id==='xp_dungeon'&&km388Run.left<149.15",timeout=40000)
  mid=p.evaluate(observe);p.screenshot(path=str(out/f'{w}-active.jpg'),type='jpeg',quality=85)
  p.close();p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(base.as_uri(),wait_until='domcontentloaded');p.wait_for_function('typeof km328Booted!=="undefined"&&km328Booted',timeout=60000)
  p.locator('#km3114Start').tap();after=p.evaluate(observe);assert mid['run']['wave']==1 and len(mid['run']['enemies'])==2
  assert not errors,(w,errors)
  cases.append(dict(width=w,active=mid,reopened=after,errors=errors));(out/'results.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2));print(cases[-1],flush=True)
  c.close()
 b.close()
