from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.environ['KM_SEED_DIR']);from seed_init import init
url=Path(sys.argv[1]).resolve().as_uri()
x=json.loads((Path(os.environ['KM_SEED_DIR'])/'seed.json').read_text())['save'];x=json.loads(x) if isinstance(x,str) else x;x.update(level=4,xp=17)
all=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 for mode in ['qa-wrong-arena','stock-dungeon']:
  c=b.new_context(offline=True,viewport={'width':393,'height':852},has_touch=True,is_mobile=True);c.add_init_script(init)
  p=c.new_page();p.goto(url+'#onizleme',wait_until='domcontentloaded');p.evaluate('x=>records(JSON.stringify(x))',x);p.close()
  p=c.new_page();err=[];p.on('pageerror',lambda e:err.append(str(e)))
  p.goto(url+('?qa=xp-dungeon-initial' if mode=='qa-wrong-arena' else ''),wait_until='domcontentloaded')
  p.wait_for_function('typeof km328Booted!=="undefined"&&km328Booted',timeout=60000);p.locator('#km3114Start').tap()
  p.wait_for_function('!km328Writing&&!km328Pending')
  if mode=='qa-wrong-arena':
   before=p.evaluate('kmQaRead()')
   assert p.evaluate('km388Start(KM3132_XPA)') is False
   assert p.evaluate('kmQaRead()')==before and p.evaluate('km388Run') is None
   all.append(dict(mode=mode,world_byte_exact=True,qa_slot=before['entry'],error=err))
  else:
   p.locator('#km3106DungeonBtn:visible').tap();p.locator('[data-km3124-id="xpdungeon"]:visible').tap();p.locator('#km3132Enter:visible').tap()
   p.wait_for_function("km388Run?.def?.id==='xp_dungeon'&&state.autoBattle&&km388Run.left<149.5",timeout=40000)
   assert p.evaluate("!KM_QA_BRIDGE && !km388Run.qaInitial && state.enemies.length===2 && (await kmQaRead()).entry===null".replace("!KM_QA_BRIDGE","async()=>!KM_QA_BRIDGE"))
   all.append(dict(mode=mode,qa_slot=None,run=p.evaluate("()=>({wave:km388Run.wave,left:km388Run.left,id:km388Run.def.id,used:km388Run.snapshot.bossLife.xp_dungeon.used})"),error=err))
  assert not err
  c.close()
 b.close()
print(json.dumps(all,ensure_ascii=False,indent=2))
