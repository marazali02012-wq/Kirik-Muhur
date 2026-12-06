"""Chromium touch QA: real automatic return to Nera; reject one write only during delivery."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,json,sys
H,S,O=map(Path,sys.argv[1:4]); w=int(sys.argv[4]); mode=sys.argv[5]; assert mode in ('keep','reload'); O.mkdir(parents=True,exist_ok=True)
seed=json.loads(S.read_text())
assert hashlib.sha256(H.read_bytes()).hexdigest()==('36da3e8bff08d877dbe65d6ee380d459ee9a5f9de7ba02152494752b432888d7' if mode=='base' else 'd89206e5308c989eee13d293ba1d2c07769f470b2bf341994f79c13e3d3d058a')
assert hashlib.sha256(S.read_bytes()).hexdigest()=='d8de7b5679b011f09651147869be50a350fb6de836ff4f3197342a10cc274c16'
capture="""()=>{const n=KM326_NPCS.forest.find(x=>x.id===KM327_SIDE.find(q=>q.id==='pack').npc);return {
  zone:state.zone,x:state.player.x,y:state.player.y,side:state.km3125Side,n:state.sq.pack?.n,st:state.sq.pack?.st,gold:state.coins,xp:state.xp,level:state.level,
  receipt:state.questRewards.filter(r=>r==='side327-pack').length,opened:km325RewardOpen,queued:km325RewardQueue.map(x=>x.id),
  target:km3140Target(),manual:km3156Manual(),battle:state.autoBattle,moving:!!moveTarget,
  distance:dist(state.player,n),toast:$('toast').textContent, log:[...$('battleLogBody').children].map(el=>el.textContent), button:$('trackBtn').textContent,desc:$('questDesc').textContent}}"""
with sync_playwright() as g:
 b=g.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=b.new_context(offline=True, viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True)
 c.add_init_script("try{let k="+json.dumps(seed['key'])+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(seed['save'])+");}catch(e){}")
 p=c.new_page(); errors=[]; p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(H.resolve().as_uri());p.locator('#km3114Start').tap()
 p.evaluate("""()=>{state.km3130Train=false;state.manual156=true;state.autoPath=false;state.autoBattle=false;state.pet=false;state.skillAuto=[];
  state.km3125Side='pack';state.sq.pack={st:'active',n:3};state.questRewards=state.questRewards.filter(x=>x!=='side327-pack');
  enterZone('forest',490,766);state.player.x=490;state.player.y=766;state.player.hp=state.player.maxHp;
  state.enemies=[];state.mapRoute=null;moveTarget=null;path=[];state.targetId=null;syncUI();
  if(!save(false,null,true))throw Error('fixture not stored');}""")
 p.evaluate("""(body)=>{const snap=eval(body),turn=km327TurnIn;window._qaReturns=[];window._qaFailures=0; window._qaMessages=[];window._qaRelease=false;
   const msg=km202Effects.notify;km202Effects.notify=function(text,...args){if(String(text).includes('kaydedilemedi'))window._qaMessages.push({text,at:performance.now()});return msg.call(this,text,...args);};
   km327TurnIn=function(q,...args){
     if(q?.id!=='pack')return turn.call(this,q,...args);
     const before=snap(),disk=localStorage.getItem(SAVE_V32),orig=Storage.prototype.setItem;
     let rejected=0,ok;const once=!window._qaRelease;
     if(once)Storage.prototype.setItem=function(k,...rest){if(this===localStorage&&k===SAVE_V32&&rejected===0){rejected++;window._qaFailures++;throw new DOMException('QA quota','QuotaExceededError');}return orig.call(this,k,...rest);};
     try{ok=turn.call(this,q,...args);}finally{Storage.prototype.setItem=orig;}
     if(rejected||ok)window._qaReturns.push({rejected,ok,before,after:snap(),diskSame:disk===localStorage.getItem(SAVE_V32),at:performance.now()});
     return ok;
   };}""",capture)
 get=lambda:p.evaluate(capture)
 ev={'width':w,'initial':get()}
 assert ev['initial']['distance']>100 and ev['initial']['n']==3 and ev['initial']['receipt']==0,ev
 p.screenshot(path=O/'01-before.jpg',quality=84)
 p.locator('#trackBtn').tap()
 p.wait_for_function('()=>window._qaFailures===1',timeout=20000)
 ev['denied']=p.evaluate('window._qaReturns[0]')
 f=ev['denied']
 assert f['rejected']==1 and f['ok'] is False and f['diskSame'] and f['after']['receipt']==0 and f['after']['n']==3,ev
 p.locator('#trackBtn').tap()
 ev['paused']=get();awaiting=ev['paused']
 assert awaiting['manual'] and awaiting['n']==3 and awaiting['side']=='pack' and awaiting['receipt']==0 and not awaiting['battle'] and not awaiting['moving'],ev
 p.evaluate('window._qaRelease=true')
 p.wait_for_timeout(2250)
 ev['pausedRestored']=get()
 p.screenshot(path=O/'02-after-rejection.jpg',quality=88)
 def paused(a,b):
  return a['manual'] and not a['battle'] and not a['moving'] and all(a[k]==b[k] for k in ['gold','xp','receipt','n','st','side','x','y','target'])
 assert paused(ev['pausedRestored'],awaiting) and p.evaluate("window._qaReturns.length===1"),ev
 if mode=='reload':
  p.close();p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto(H.resolve().as_uri());p.locator('#km3114Start').tap()
  reopened=get();p.wait_for_timeout(1800);ev['reopened']=get()
  assert reopened['manual'] and paused(ev['reopened'],reopened) and all(ev['reopened'][k]==awaiting[k] for k in ['gold','xp','receipt','n','st','side','target']),ev
  p.screenshot(path=O/'02b-reopened.jpg',quality=88)
 p.locator('#trackBtn').tap()
 p.wait_for_function("()=>state.sq.pack.st==='done'&&km325RewardOpen&&window.__km325LastReward?.id==='side327-pack'",timeout=12000)
 ev['paid']=get()
 assert ev['paid']['receipt']==1 and ev['paid']['gold']==ev['initial']['gold']+110 and ev['paid']['xp']==ev['initial']['xp']+140,ev
 p.screenshot(path=O/'03-paid.jpg',quality=88)
 p.locator('#km325RewardOk').tap();p.reload();p.locator('#km3114Start').tap();ev['finalReload']=get()
 assert all(ev['finalReload'][k]==ev['paid'][k] for k in ['gold','xp','level','receipt','n','st']),ev
 for _ in range(2):assert not p.evaluate("km327TurnIn(KM327_SIDE.find(q=>q.id==='pack'))")
 assert not errors,errors
 ev.update(mode=mode,duplicateRejections=2,pageErrors=errors)
 (O/'kanit.json').write_text(json.dumps(ev,ensure_ascii=False,indent=2)+'\n')
 print(w,mode,f['before']['distance'],ev['pausedRestored']['receipt'],ev['paid']['gold'])
 b.close()
