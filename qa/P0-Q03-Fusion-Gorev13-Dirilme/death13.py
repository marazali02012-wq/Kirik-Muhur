"""Controlled mission index 13: test real hostile damage and respawn UI on Fusion candidate."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

src, width, out = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True,exist_ok=True)
READ = """()=>({m:state.missionIndex,level:state.level,phase:state.questPhase,zone:state.zone,
 mode:state.mode,hp:state.player.hp,coins:state.coins,rc:[...state.questRewards],
 modal:!$('modal').classList.contains('hidden'),button:!!$('respawn')&&!$('modal').classList.contains('hidden'),
 gate:km3130Gate()?.kind??null})"""
r={"width":width,"errors":[],"passed":False}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ["CHROME"],args=["--no-sandbox"])
 c=b.new_context(offline=True,viewport={"width":width,"height":{360:800,412:915}[width]},has_touch=True,is_mobile=True)
 t=c.new_page(); t.on("pageerror",lambda e:r["errors"].append(str(e)))
 def boot():
  t.goto(src.resolve().as_uri()); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  t.locator("#km3114Start").tap()
  t.wait_for_function("state.mode==='game'||state.mode==='dead'||!!$('km329Next')",timeout=30000)
  for _ in range(4):
   if t.locator("#km329Next").is_visible(): t.locator("#km329Next").tap()
   t.wait_for_timeout(250)
 try:
  boot();t.wait_for_function("state.mode==='game'")
  r["fixture"]=t.evaluate("""()=>{closeModal();stopMissionMovement();
    state.missionIndex=13;state.missionKills=0;state.questPhase='ready';state.level=9;state.xp=0;
    state.questRewards=[...Array.from({length:13},(_,i)=>'mission-'+i),'lv335-5'];
    state.coins=2540;state.km3125Side=null;state.km3130Train=false;state.manual156=false;
    state.paused=false;state.introRouting=false;
    enterZone('ashpass',330,700);stopMissionMovement();
    const e=state.enemies.find(x=>!x.dead);if(!e)throw new Error('Ashpass enemy missing');
    state.player.hp=1;state.player.x=e.x+Math.min(8,Math.max(1,e.range/4));state.player.y=e.y;
    e.alert=4;return {enemy:e.name||e.id||e.type,attack:e.attack,range:e.range};}""")
  t.wait_for_function("state.mode==='dead'&&!$('modal').classList.contains('hidden')&&!!$('respawn')",timeout=20000)
  r["dead"]=t.evaluate(READ)
  t.screenshot(path=out/"01-dead.jpg",quality=80)
  t.keyboard.press("Escape"); t.touchscreen.tap(5,5)
  r["blocked"]=t.evaluate(READ); assert r["blocked"]["mode"]=="dead" and r["blocked"]["button"],r
  t.locator("#respawn").tap();t.wait_for_function("state.mode==='game'&&state.zone==='village'&&state.player.hp>0&&$('modal').classList.contains('hidden')")
  r["alive"]=t.evaluate(READ);t.screenshot(path=out/"02-respawn.jpg",quality=80)
  t.wait_for_timeout(1800);t.goto("about:blank");boot()
  t.wait_for_function("state.mode==='game'&&state.player.hp>0")
  r["reload"]=t.evaluate(READ);t.screenshot(path=out/"03-reopen.jpg",quality=80)
  expected=[f"mission-{i}" for i in range(13)]+["lv335-5"]
  for n in ("dead","alive","reload"):
   x=r[n];assert x["level"]==9 and x["m"]==13 and x["coins"]==2540 and x["rc"]==expected,x
  assert r["reload"]["zone"]=="village" and not r["reload"]["button"] and not r["errors"],r
  r["passed"]=True
 except Exception as e:
  r["failure"]=repr(e)
  try:
   r["failure_state"]=t.evaluate(READ); t.screenshot(path=out/"failure.jpg",quality=80)
  except Exception: pass
 finally:
  b.close()
(out/"result.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(r,ensure_ascii=False),flush=True)
sys.exit(not r["passed"])
