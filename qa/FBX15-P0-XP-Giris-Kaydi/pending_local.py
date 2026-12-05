"""XP admission checkpoint fault isolation in an offline Chromium profile."""
import hashlib,json,os,sys
from playwright.sync_api import sync_playwright
from prior import root,uri,record,init,compact,verify
if os.getenv('TEST_HUD')=='1':
 target=root/'hud.html'
 assert hashlib.sha256(target.read_bytes()).hexdigest()=='dcf0472851420bf92b629711ae6a26efc9207a9f9c47016240d04436dd7a9dee'
 uri=target.as_uri()
width,kind,case=int(sys.argv[1]),sys.argv[2],'pending-local'
out=root/os.getenv('EVIDENCE_DIR','admission-results')/f'{width}-{kind}-{case}';out.mkdir(parents=True,exist_ok=True)
read="""()=>({m:state.missionIndex,phase:state.questPhase,zone:state.zone,gold:state.coins,
 lv:state.level,xp:state.xp,side:state.km3125Side,moss:state.sq.moss??null,manual:km3156Manual(),
 auto:state.autoPath,fight:state.autoBattle,xy:[Math.round(state.player.x),Math.round(state.player.y)],
 hp:Math.round(state.player.hp),receipts:[...state.questRewards],label:$('trackBtn').textContent,
 action:$('trackBtn').dataset.questAction??null,
 arena:km3102Access(KM3132_XPA).remaining,dungeon:km3102Access(KM3132_XPD).remaining})"""
r={'width':width,'kind':kind,'case':case,'errors':[]}
keys=('m','phase','zone','gold','lv','xp','side','moss','manual','auto','fight','xy','hp','receipts')
def same(a,b,tags):
 changed={k:[a[k],b[k]] for k in tags if a[k]!=b[k]}
 assert not changed,changed
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':800 if width==360 else 852},has_touch=True,is_mobile=True,offline=True)
 c.add_init_script(init)
 c.add_init_script("""(()=>{
  const k='kirikMuhurQuestFlowV324Test',s=Storage.prototype,i=IDBObjectStore.prototype,L=s.setItem,I=i.put;
  window.admissionFault='';window.blocks=[];
  s.setItem=function(k1,v){if(k1===k&&['local','dual','pending'].includes(admissionFault)){
    blocks.push({storage:'local',v});throw new DOMException('QA local fault','QuotaExceededError');
  }return L.call(this,k1,v);};
  i.put=function(v,k1){const r=I.call(this,v,k1);
    if(k1===k&&['idb','dual','pending','pending-local'].includes(admissionFault)){
      blocks.push({storage:'idb',v});this.transaction.abort();
    }return r;
  };
 })()""")
 def page(u=uri):
  p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto(u,wait_until='domcontentloaded')
  p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=23000)
  return p
 def waitdisk(p):
  p.wait_for_function("async()=>{const d=await records();return d.local&&d.local===d.idb}")
 def tap(p,s):p.locator(s).first.tap()
 try:
  p=page(uri+'#onizleme')
  # A made-up guardian seed, not a user record; test-only level grants PvE access.
  o=json.loads(record);o['level']=4;o['xp']=17;p.evaluate("x=>records(x)",json.dumps(o,ensure_ascii=False,separators=(',',':')))
  p.close();p=page();tap(p,'#km3114Start')
  r['start']=p.evaluate(read)
  assert r['start']['m']==16 and r['start']['gold']==4509 and r['start']['lv']==4 and r['start']['xp']==17,r['start']
  tap(p,'#trackBtn');tap(p,'#km324Quest:visible');tap(p,'button[data-qtab="1"]:visible')
  tap(p,'button[data-sq-route="moss"]:visible')
  p.wait_for_function("()=>state.sq.moss?.n===1 && $('trackBtn').dataset.questAction==='pause'",timeout=50000)
  tap(p,'#trackBtn');p.wait_for_function("()=>km3156Manual()&&$('trackBtn').dataset.questAction==='resume'")
  r['paused']=p.evaluate(read)
  assert r['paused']['moss']=={'st':'active','n':1} and r['paused']['side']=='moss' and not r['paused']['auto'] and not r['paused']['fight']


  def open_detail(p):
   if kind=='xparena':
    tap(p,'#km3124ArenaBtn');tap(p,'[data-km3124-tab="1"]:visible')
   else:tap(p,'#km3106DungeonBtn')
   tap(p,f'[data-km3124-id="{kind}"]:visible')
  field='arena' if kind=='xparena' else 'dungeon';other='dungeon' if field=='arena' else 'arena'
  waitdisk(p);r['before']=compact(p.evaluate('records()'))
  open_detail(p)
  p.evaluate('''mode=>{
   window.admissionFault=mode; window.blocks=[];
   if(mode==='pending-local'){
      const fn=kmWriteSnapshot;
      kmWriteSnapshot=async function(raw){
       const result=await fn(raw);
       window.checkpointAnswer=result;
       return new Promise(()=>{});
      };
   }
  }''',case)
  tap(p,'#km3132Enter:visible')
  if case=='pending-local':
   p.wait_for_function("()=>window.checkpointAnswer===false&&km390Entering&&!km388Run")
   r['held']=p.evaluate("()=>({locked:$('app').inert,entering:km390Entering,active:!!km388Run,failed:checkpointAnswer})")
   assert r['held']=={'locked':True,'entering':True,'active':False,'failed':False}
   p.screenshot(path=out/'pending.jpg',quality=68)
  elif case=='dual':
   p.wait_for_function("()=>!km390Entering&&!km388Run&&$('toast').textContent.includes('giriş iptal')")
   r['afterReject']=p.evaluate(read);same(r['paused'],r['afterReject'],keys+(field,other))
   assert p.locator('#km3132Enter:visible').count()==1
   p.screenshot(path=out/'reject.jpg',quality=68)
  else:
   p.wait_for_function("(k)=>km388Run?.def.kind===k&&state.autoBattle",arg=kind)
  r['blocked']=p.evaluate("()=>blocks.map(x=>x.storage)")
  assert ('local' in r['blocked'])==(case in ['local','dual','pending']) and ('idb' in r['blocked'])==(case in ['idb','dual','pending','pending-local']),r['blocked']
  disk=p.evaluate('records()');r['during']=compact(disk)
  if case in ['dual','pending']:
   assert all(r['during'][k]['sha256']==r['before'][k]['sha256'] for k in ['local','idb']),r
  else:
   surviving='idb' if case=='local' else 'local'; rejected='local' if case=='local' else 'idb'
   assert json.loads(disk[surviving])['dungeonInterrupted'] and not json.loads(disk[rejected]).get('dungeonInterrupted')
  p.close();assert p.is_closed();p=page();tap(p,'#km3114Start');waitdisk(p)
  r['reopen']=p.evaluate(read);same(r['paused'],r['reopen'],keys+(other,))
  assert r['reopen'][field]==r['paused'][field]-1,r
  r['red']=True
  r['reason']='World was locked before any visible battle, but the local-only reservation persisted and used exactly one right.'
  assert r['reopen']['action']=='resume'
  if case in ['dual','pending']:
   open_detail(p);tap(p,'#km3132Enter:visible')
   p.wait_for_function("(k)=>km388Run?.def.kind===k&&state.autoBattle",arg=kind);waitdisk(p)
   r['retry']=p.evaluate('''g=>({current:km3102Access(g==='xparena'?KM3132_XPA:KM3132_XPD,km388Run.snapshot).remaining,
       other:km3102Access(g==='xparena'?KM3132_XPD:KM3132_XPA,km388Run.snapshot).remaining,active:km388Run.status})''',kind)
   assert r['retry']=={'current':r['paused'][field]-1,'other':r['paused'][other],'active':'active'},r['retry']
   p.screenshot(path=out/'retry.jpg',quality=68)
  assert not r['errors'],r['errors']
  r['passed']=True
 finally:
  (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  b.close()
