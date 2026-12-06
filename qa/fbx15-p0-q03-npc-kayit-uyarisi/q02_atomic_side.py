"""Offline controlled fixture, NOT natural progression. Exercise the real NPC and save handlers."""
import json,time,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
html,profile,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
S="""()=>({lv:state.level,xp:state.xp,gold:state.coins,mat:state.materials,hero:state.classId,
  gearSeq:state.gearSeq,inventory:[...state.inv],depot:[...state.depot],mail:km200Mail().map(x=>x.id),
  sq:{...state.sq.lamp},receipts:[...state.questRewards],open:km325RewardOpen,queued:km325RewardQueue.map(x=>x.id),
  shown:[...km325RewardShown],active:km325RewardOpen?window.__km325LastReward?.id:null})"""
def put(path,x):path.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(profile.resolve(),executable_path='/tmp/chromium',args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 fixture=json.loads((html.parent/'seed.json').read_text())
 c.add_init_script("try{let k="+json.dumps(fixture['key'])+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(fixture['save'])+");}catch(e){}")
 p=c.pages[0];errors=[];p.on('pageerror',lambda e:errors.append(str(e))); evidence={}
 try:
  p.goto(html.resolve().as_uri());p.locator('#km3114Start').click()
  p.evaluate("""()=>{const n=KM326_NPCS.village.find(x=>x.id==='elder');enterZone('village',n.x,n.y);
     state.player.x=n.x;state.player.y=n.y;state.level=9;state.xp=850;state.coins=2500;
     state.km3125Side=null;state.km3130Train=false;state.autoPath=false;state.autoBattle=false;state.manual156=true;
     state.questRewards=state.questRewards.filter(x=>!['side327-lamp','lv335-10'].includes(x));state.sq.lamp={st:'active',n:2};
     baseStats();if(!save(false,null,true))throw Error('cannot write isolated fixture');}""")
  before=p.evaluate(S);assert before['lv']==9 and before['sq']=={'st':'active','n':2} and not before['queued'] and not before['open'],before
  r=p.evaluate("""()=>{const q=KM327_SIDE.find(q=>q.id==='lamp'),prev=localStorage.getItem(SAVE_V32),orig=Storage.prototype.setItem;let attempts=0;
    Storage.prototype.setItem=function(k,...rest){if(this===localStorage&&k===SAVE_V32){attempts++;throw new DOMException('QA controlled quota', 'QuotaExceededError');}return orig.call(this,k,...rest);};
    let ok;try{ok=km327TurnIn(q);}finally{Storage.prototype.setItem=orig;}
    return {ok,attempts,saveUnchanged:prev===localStorage.getItem(SAVE_V32)};
  }""")
  failed=p.evaluate(S);evidence.update(before=before,rejected=r,afterRejected=failed);put(out/'partial.json',evidence)
  assert r=={'ok':False,'attempts':1,'saveUnchanged':True} and failed==before,(r,failed,before)
  p.screenshot(path=out/'storage-rejected.jpg',quality=87)
  p.wait_for_timeout(1650)
  assert p.evaluate("km327TurnIn(KM327_SIDE.find(q=>q.id==='lamp'))") is True
  p.wait_for_function("()=>km325RewardOpen && window.__km325LastReward?.id==='side327-lamp'",timeout=12000)
  side=p.evaluate(S);evidence['sidePopup']=side;put(out/'partial.json',evidence)
  assert side['gold']==2850 and side['lv']==10 and side['xp']==55 and side['sq']=={'st':'done','n':2},side
  assert side['queued'].count('lv335-10')==1 and side['shown'].count('side327-lamp')==1,side
  assert side['receipts'].count('lv335-10')==1 and side['receipts'].count('side327-lamp')==1 and side['gearSeq']==before['gearSeq']+1,side
  p.screenshot(path=out/'side-first.jpg',quality=87)
  p.locator('#km325RewardOk').click();p.wait_for_function("()=>km325RewardOpen && window.__km325LastReward?.id==='lv335-10'",timeout=12000)
  level=p.evaluate(S);evidence['levelPopup']=level;put(out/'partial.json',evidence)
  assert level['gold']==side['gold'] and level['receipts']==side['receipts'] and level['shown'].count('lv335-10')==1,level
  p.screenshot(path=out/'level-second.jpg',quality=87)
  p.reload();p.locator('#km3114Start').click()
  loaded=p.evaluate(S);evidence['reload']=loaded
  assert all(loaded[k]==side[k] for k in ('lv','xp','gold','mat','sq','receipts','gearSeq','inventory','mail')),(loaded,side)
  for _ in range(2):assert not p.evaluate("km327TurnIn(KM327_SIDE.find(q=>q.id==='lamp'))")
  assert not errors,errors
  evidence.update(blockedDuplicate=2,pageErrors=errors);put(out/'kanit.json',evidence)
  print(json.dumps({'gold':[before['gold'],failed['gold'],side['gold'],loaded['gold']],'level':[before['lv'],failed['lv'],side['lv']],'order':[side['active'],level['active']],'rejected':r},ensure_ascii=False))
 finally:
  put(out/'page-errors.json',errors);c.close()

