"""XP admission checkpoint fault isolation in an offline Chromium profile."""
import hashlib,json,os,sys
from playwright.sync_api import sync_playwright
from prior import root,uri,record,init,compact,verify
if os.getenv('TEST_HUD')=='1':
 target=root/'hud.html'
 assert hashlib.sha256(target.read_bytes()).hexdigest()=='dcf0472851420bf92b629711ae6a26efc9207a9f9c47016240d04436dd7a9dee'
 uri=target.as_uri()
width,kind,case=int(sys.argv[1]),sys.argv[2],os.environ.get('STAGE_MODE','before-commit')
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
    if(k1===k&&['idb','dual','pending'].includes(admissionFault)){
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
  p.evaluate("""()=>{
    const checkpoint=kmWriteSnapshot;
    let count=0;
    kmWriteSnapshot=async function(raw){
      if(++count===2){
        if(window.stageMode==='after-commit'){
          const ok=await checkpoint.call(this,raw);window.secondHeld=ok;
          await new Promise(()=>{});return false;
        }
        if(window.stageMode==='dual'){window.admissionFault='dual';window.secondHeld=true;return checkpoint.call(this,raw);}
        await new Promise((resolve,reject)=>{
        const q=indexedDB.open('kirikMuhurKayit',1);q.onerror=()=>reject(q.error);
        q.onsuccess=()=>{
          const tx=q.result.transaction('kayit','readwrite'),store=tx.objectStore('kayit');
          window.nativeHold=tx;let first=true;
          function pump(){const r=store.get('qa-read-only-hold-key');r.onsuccess=()=>{
            if(first){first=false;window.secondHeld=true;resolve(true);}pump();
          };}pump();
        };
      });}
      return checkpoint.call(this,raw);
    }
  }""")
  p.evaluate('v=>window.stageMode=v',case)
  tap(p,'#km3132Enter:visible')
  if case=='dual':
   p.wait_for_function("()=>window.secondHeld&&!km390Entering&&!km388Run")
   r['dual']=p.evaluate("()=>({p:kmXPEntryPending(),fault:admissionFault,count:blocks.length,action:$('trackBtn').dataset.questAction})")
   assert r['dual']['p'] and r['dual']['count']>=2,r
   p.evaluate("()=>admissionFault=''")
  else:
   pending_visible="""()=>window.secondHeld&&km390Entering&&km388Run?.status==='preparing'&&$('app').inert
      &&$('modal').classList.contains('hidden')&&Boolean(JSON.parse(localStorage.getItem('kirikMuhurQuestFlowV324Test'))?.xpEntryPending155)"""
   p.wait_for_function(pending_visible)
   v="""()=>({s:km388Run.status,left:km388Run.left,c:km388Run.clockAt,dt:km388Run.def.time,b:state.autoBattle,
      paused:state.paused,hp:state.player.hp,enemies:state.enemies.map(e=>[e.hp,e.id,e.x,e.y]),zone:state.zone,key:$('battleToggle').textContent,
      label:$('trackBtn').textContent,desc:$('questDesc').textContent})"""
   r['held']=p.evaluate(v)
   p.wait_for_timeout(200)
   assert p.evaluate(v)==r['held']
   assert r['held']['s']=='preparing' and r['held']['c'] is None and r['held']['left']==r['held']['dt'] and not r['held']['b'] and r['held']['paused']
   p.screenshot(path=out/'scene.jpg',quality=78)
  p.close();assert p.is_closed();p=page();tap(p,'#km3114Start');waitdisk(p)
  r['reopen']=p.evaluate(read);same(r['paused'],r['reopen'],keys+(other,))
  assert r['reopen'][field]==r['paused'][field]-1,r
  assert r['reopen']['action']=='resume'
  m=p.evaluate('()=>kmXPEntryPending()')
  if case=='after-commit':
    assert m is None,r
    r['red']=True
    r['reason']='Native IDB promotion committed after the real locked scene is painted but before live combat starts. The right still cannot be resumed on tab closure.'
  else:
    assert m and m['id']==('xp_arena' if kind=='xparena' else 'xp_dungeon'),(m,r)
    open_detail(p)
    assert p.locator('#km3132Enter').text_content()=='BEKLEYEN GİRİŞE DEVAM ET'
    tap(p,'#km3132Enter:visible')
    p.wait_for_function("(k)=>km388Run?.def.kind===k&&km388Run.status==='active'&&state.autoBattle",arg=kind)
    waitdisk(p)
    r['resumed']=p.evaluate("""(k)=>({right:km3102Access(k==='xparena'?KM3132_XPA:KM3132_XPD,km388Run.snapshot).remaining,pending:kmXPEntryPending(km388Run.snapshot),xp:km388Run.snapshot.xp})""",kind)
    assert r['resumed']=={'right':r['reopen'][field],'pending':None,'xp':17}
    p.screenshot(path=out/'active.jpg',quality=75)
  assert not r['errors'],r['errors']
  r['passed']=True
 finally:
  (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  b.close()
