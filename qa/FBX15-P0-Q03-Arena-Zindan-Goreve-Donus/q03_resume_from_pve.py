"""Offline controlled setup, then normal UI: track a side quest through two real PvE sessions."""
import json,sys,time,os
from pathlib import Path
from playwright.sync_api import sync_playwright
html,prof,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
def write(n,x):(out/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
R="""()=>({m:state.missionIndex,phase:state.questPhase,zone:state.zone,gold:state.coins,
 lv:state.level,xp:state.xp,side:state.km3125Side,moss:state.sq.moss??null,manual:km3156Manual(),
 auto:state.autoPath,fight:state.autoBattle,xy:[Math.round(state.player.x),Math.round(state.player.y)],
 receipts:[...state.questRewards],label:$('trackBtn').textContent,hint:$('questDesc').textContent,
 action:$('trackBtn').dataset.questAction??null,map:state.mapRoute?{zone:state.mapRoute.zone,x:state.mapRoute.x,y:state.mapRoute.y}:null,
 target:moveTarget?{x:Math.round(moveTarget.x),y:Math.round(moveTarget.y)}:null,
 arena:km3102Access(KM3132_XPA).remaining,dungeon:km3102Access(KM3132_XPD).remaining})"""
PRESERVE=('m','phase','zone','gold','side','moss','manual','auto','fight','receipts','xy')
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(prof.resolve(),executable_path='/tmp/chromium',args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 p=c.pages[0];errors=[];p.on('pageerror',lambda e:errors.append(str(e)));evidence={}
 try:
  p.goto(html.resolve().as_uri());p.locator('#km3114Start').click()
  p.evaluate("""()=>{delete state.bossLife.xp_arena;delete state.bossLife.xp_dungeon;delete state.sq.moss;
    state.questRewards=state.questRewards.filter(x=>x!=='side327-moss');state.km3125Side=null;
    if(!save(false,null,true))throw Error('Cannot persist isolated case setup');
  }""")
  before=p.evaluate(R);assert before['m']==16 and before['moss'] is None and before['arena']>0 and before['dungeon']>0,before
  p.locator('#trackBtn').click();p.locator('#km324Quest:visible').click();p.locator('button[data-qtab="1"]:visible').click()
  p.locator('button[data-sq-route="moss"]:visible').click()
  p.wait_for_function("()=>state.sq.moss?.n===1 && $('trackBtn').dataset.questAction==='pause'",timeout=40000)
  p.locator('#trackBtn').click();p.wait_for_function("()=>km3156Manual() && $('trackBtn').dataset.questAction==='resume'")
  paused=p.evaluate(R);assert paused['moss']=={'st':'active','n':1} and paused['side']=='moss' and not paused['auto'] and not paused['fight'],paused
  p.screenshot(path=out/'paused.jpg',quality=85);evidence.update(before=before,paused=paused,battles=[])
  for typ,button in [('xparena','#km3124ArenaBtn'),('xpdungeon','#km3106DungeonBtn')]:
   pre=p.evaluate(R)
   p.locator(button).click()
   if typ=='xparena':p.locator('[data-km3124-tab="1"]:visible').click()
   p.locator(f'[data-km3124-id="{typ}"]:visible').first.click()
   p.locator('#km3132Enter:visible').click(timeout=5000)
   p.wait_for_function("(kind)=>km388Run?.def.kind===kind && state.autoBattle",arg=typ,timeout=15000)
   entered=p.evaluate("()=>({kind:km388Run.def.kind,status:km388Run.status,waves:km388Run.def.waves})")
   p.locator('#km3132Exit:visible').wait_for(timeout=145000)
   finished=p.evaluate("()=>({status:km388Run.status,wave:km388Run.wave,reward:km388Run.reward?.xp??0,expected:km3132Prize(km388Run.def,km388Run.startLevel),hp:state.player.hp,snapshotXP:km388Run.snapshot.xp,snapshotLv:km388Run.snapshot.level})")
   evidence.setdefault('combatOutcomes',[]).append({'typ':typ,'entered':entered,'finished':finished});write('partial.json',evidence)
   # V29 changes wave count and per-kill XP. The original victory-balance assertion
   # remains the default. Outcome mode is a separate quest-resume test, not a victory pass.
   if os.getenv('KM_OUTCOME_MODE')=='1':
    assert finished['status'] in ('won','lost','timeout'),finished
    if finished['status']!='won':assert finished['reward']==0,finished
    else:assert finished['reward']>=0,finished
   else:assert finished['status']=='won' and finished['reward']==finished['expected'] and entered['waves']==(1 if typ=='xparena' else 3),finished
   p.screenshot(path=out/(typ+'-result.jpg'),quality=82)
   p.locator('#km3132Exit:visible').click();p.locator('#km3122Close:visible').first.click()
   post=p.evaluate(R);evidence['battles'].append({'before':pre,'entered':entered,'finished':finished,'after':post});write('partial.json',evidence)
   assert all(pre[k]==post[k] for k in PRESERVE),(typ,pre,post)
   assert post['action']=='resume' and 'DEVAM ET' in post['label'] and post['side']=='moss',post
   field='arena' if typ=='xparena' else 'dungeon';other='dungeon' if field=='arena' else 'arena'
   assert post[field]==pre[field]-1 and post[other]==pre[other],(pre,post)
   if os.getenv('KM_OUTCOME_MODE')=='1':
    assert (post['lv'],post['xp'])==(finished['snapshotLv'],finished['snapshotXP']),(finished,post)
    if finished['status']!='won':assert (post['lv'],post['xp'])==(pre['lv'],pre['xp']),(pre,post)
    elif finished['reward']>0:assert (post['lv'],post['xp'])>(pre['lv'],pre['xp']),(pre,post)
   else:assert (post['lv'],post['xp'])>(pre['lv'],pre['xp']),(pre,post)
   p.screenshot(path=out/(typ+'-returned.jpg'),quality=84)
  after_both=p.evaluate(R)
  second=p.evaluate("()=>KM327_SIDE.find(q=>q.id==='moss').points[1]")
  p.locator('#trackBtn').click()
  p.wait_for_function("()=>!km3156Manual() && $('trackBtn').dataset.questAction==='pause'",timeout=5000)
  watch=[];t=time.monotonic()
  while time.monotonic()-t<35:
   s=p.evaluate(R)
   if not watch or watch[-1]!=s:watch.append(s)
   if p.evaluate("()=>km325RewardOpen&&window.__km325LastReward?.id==='side327-moss'"):break
   p.wait_for_timeout(160)
  evidence.update(resumed=watch[:4],advance=[s for i,s in enumerate(watch) if i==0 or watch[i-1]['moss']!=s['moss']],secondTarget=second,end=s)
  write('partial.json',evidence)
  assert s['moss']=={'st':'done','n':3} and s['receipts'].count('side327-moss')==1 and s['gold']==after_both['gold']+70 and s['m']==16,s
  assert any(z['moss'] and z['moss']['n']==2 for z in watch) and p.evaluate("()=>window.__km325LastReward?.id==='side327-moss'"),watch
  p.screenshot(path=out/'side-finished.jpg',quality=84)
  p.reload();p.locator('#km3114Start').click();rest=p.evaluate(R)
  assert rest['moss']==s['moss'] and rest['gold']==s['gold'] and rest['receipts']==s['receipts'] and not errors,(rest,errors)
  evidence.update(reopened=rest,pageErrors=errors);write('kanit.json',evidence)
  print({'trackAtBothExits':after_both['moss'],'orderedSecondTarget':second,'gold':rest['gold'],'lv':rest['lv'],'receipt':rest['receipts'].count('side327-moss')})
 finally:write('page-errors.json',errors);c.close()
