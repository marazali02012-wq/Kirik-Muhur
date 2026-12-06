"""Controlled NPC hand-in: main payout, deer reveal and level award cannot overlap."""
import json,time,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
html,profile,out=map(Path,sys.argv[1:4]); mode=sys.argv[4]; assert mode in ('observe','require','require-basic','reject','reject-require');out.mkdir(parents=True,exist_ok=True); basic=mode=='require-basic'; width=int(sys.argv[5]) if len(sys.argv)>5 else 393; expected={'main','mount'}|({'level'} if not basic else set())
def write(f,x):(out/f).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
R="""()=>({gold:state.coins,level:state.level,xp:state.xp,phase:state.questPhase,m:state.missionIndex,mount:state.mountOpen,
 receipt:[...state.questRewards],shown:[...km325RewardShown],queue:km325RewardQueue.map(x=>x.id),
 reveal:$('km335Reveal')?.dataset.title??null,tutorial:!!$('km337Tut'),reward:km325RewardOpen?window.__km325LastReward?.id:null})"""
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(profile.resolve(),executable_path='/tmp/chromium',args=['--no-sandbox'],viewport={'width':width,'height':852 if width==393 else 800},has_touch=True,is_mobile=True,offline=True)
 p=c.pages[0];errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 try:
  p.goto(html.resolve().as_uri());p.locator('#km3114Start').click()
  p.evaluate("""basic=>{state.missionIndex=7;state.quest=7;state.level=basic?7:9;state.xp=basic?100:830;state.coins=2500;state.mountOpen=false;state.mount=false;state.tutMount=false;
      state.questRewards=state.questRewards.filter(id=>/^mission-[0-6]$/.test(id)||['side324-regions','side324-shadows','lv335-5'].includes(id));
      const n=KM326_NPCS.village.find(n=>n.id==='groom');enterZone('village',n.x,n.y);
      state.player.x=n.x;state.player.y=n.y;state.km3125Side=null;state.km3130Train=false;state.autoPath=false;state.autoBattle=false;state.manual156=true;
      state.questPhase='return';state.missionKills=1;baseStats();if(!save(false,null,true))throw Error('fixture write');
  }""",basic)
  before=p.evaluate(R)
  assert before['m']==7 and not before['mount'] and not before['queue'],before
  if mode.startswith('reject'):
   r=p.evaluate("""()=>{const prev=localStorage.getItem(SAVE_V32),orig=Storage.prototype.setItem;let attempts=0;
    Storage.prototype.setItem=function(k,...rest){if(this===localStorage&&k===SAVE_V32){attempts++;throw new DOMException('QA controlled quota','QuotaExceededError');}return orig.call(this,k,...rest);};
    let ok;try{ok=deliverMissionAtNPC()}finally{Storage.prototype.setItem=orig;}
    return {ok,attempts,saveUnchanged:prev===localStorage.getItem(SAVE_V32)};
   }""")
   p.wait_for_timeout(850);after=p.evaluate(R);write('kanit.json',{'before':before,'rejected':r,'after':after,'errors':errors})
   p.screenshot(path=out/'rejected.jpg',quality=85)
   assert r=={'ok':False,'attempts':1,'saveUnchanged':True},r
   assert all(after[k]==before[k] for k in ('gold','level','xp','m','mount','receipt','queue','reward','reveal')) and not errors,(after,before)
   if mode=='reject-require':assert not after['tutorial'],after
   print(json.dumps({'rejected':r,'tutorialOnRejectedMount':after['tutorial']},ensure_ascii=False))
   sys.exit(0)
  assert p.evaluate('deliverMissionAtNPC()')
  start=time.monotonic();obs=[];captured=set();mainAt=None
  while time.monotonic()-start<23:
   x=p.evaluate(R);elapsed=round(time.monotonic()-start,3)
   if not obs or obs[-1]['state']!=x:obs.append({'seconds':elapsed,'state':x})
   if x['reveal'] and 'mount' not in captured:
    p.wait_for_timeout(450);p.screenshot(path=out/'mount.jpg',quality=85);captured.add('mount')
    if mode.startswith('require') and x['reward'] is None and 'main' in captured:p.locator('#km335RevealOk').click()
   if x['reward']=='mission-7' and 'main' not in captured:
    mainAt=elapsed;p.screenshot(path=out/'main.jpg',quality=85);captured.add('main')
    p.locator('#km325RewardOk').click()
   if x['reward']=='lv335-10' and 'level' not in captured:
    p.screenshot(path=out/'level.jpg',quality=85);captured.add('level')
    if 'mount' in captured:break
    p.locator('#km325RewardOk').click()
   if captured==expected:break
   p.wait_for_timeout(95)
  x=p.evaluate(R);write('kanit.json',{'before':before,'timeline':obs,'mainDelaySeconds':mainAt,'captured':sorted(captured),'end':x,'errors':errors})
  assert x['m']==8 and x['mount'] and x['gold']==(2594 if basic else 2894) and x['level']==(7 if basic else 10) and x['receipt'].count('mission-7')==1 and x['receipt'].count('lv335-10')==(0 if basic else 1),x
  assert captured==expected and not errors,(captured,errors)
  first=next(item for item in obs if item['state']['reward'] or item['state']['reveal'])
  print(json.dumps({'first':first,'mainDelaySeconds':mainAt,'captured':sorted(captured)},ensure_ascii=False))
  if mode.startswith('require'):
   assert mainAt is not None and mainAt<1.5 and first['state']['reward']=='mission-7' and not first['state']['reveal'],first
   order=list(dict.fromkeys((z['state']['reward'] or z['state']['reveal']) for z in obs if z['state']['reward'] or z['state']['reveal']))
   assert order==(['mission-7','Ay Işığı Geyiği'] if basic else ['mission-7','lv335-10','Ay Işığı Geyiği']),order
   assert not any(z['state']['reward'] and z['state']['reveal'] for z in obs),obs
   assert not any(z['state']['tutorial'] and ('mission-7' not in z['state']['shown'] or z['state']['reveal']) for z in obs),obs
  p.reload();p.locator('#km3114Start').click();after=p.evaluate(R)
  assert all(after[k]==x[k] for k in ('gold','level','m','mount','receipt')),(after,x)
  write('reload.json',after)
 finally:
  write('page-errors.json',errors);c.close()
