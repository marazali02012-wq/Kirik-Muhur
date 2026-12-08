"""Three same-origin pages contend while the first has a durable write pending.
The close variant closes one page, not the native browser process.
"""
import asyncio,functools,json,os,sys,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.async_api import async_playwright
src,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True);width=int(sys.argv[3]);mode=sys.argv[4]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(src.resolve().parent)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/{src.name}'
d=dict(width=width,mode=mode,errors=[],passed=False)
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
  c=await b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
  a,x,y=[await c.new_page() for _ in range(3)]
  for t in (a,x,y):t.on('pageerror',lambda e:d['errors'].append(str(e)))
  async def start(t):
   await t.locator('#km3114Start').tap()
   for _ in range(4):
    await t.wait_for_timeout(260)
    if await t.locator('#km329Next').is_visible():await t.locator('#km329Next').tap()
   await t.wait_for_function("state.mode==='game'&&!km328Writing")
  take="()=>({owner:kmCanWriteSave(),blocked:km325SaveBlocked,mode:state.mode})"
  async def snapshot(t):
   return await t.evaluate("""async()=>{const n=await km328ReadIdb(),l=localStorage.getItem(SAVE_V32);const k=x=>[x.coins,x.materials,!!x.look134.costumes.traveler];return {native:n.raw?k(JSON.parse(n.raw)):null,local:l?k(JSON.parse(l)):null,memory:k(state)};}""")
  try:
   await a.goto(url,wait_until='domcontentloaded');await a.wait_for_function('km328Booted');await start(a)
   await a.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:4,coins:2000,materials:100,missionIndex:3,questRewards:['mission-0','mission-1','mission-2'],look134:km3134San(null)});if(!await km390Checkpoint())throw Error('seed');km3134UI('costume');}""")
   await a.evaluate("""abort=>{const db=km328Db,tr=db.transaction,p=IDBObjectStore.prototype,put=p.put;let active;
    if(abort)p.put=function(...args){const r=put.apply(this,args);if(this.transaction===active)this.transaction.abort();return r;};
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'&&!active){
      active=tx;const event=abort?'abort':'complete',key='on'+event;let cb;
      Object.defineProperty(tx,key,{configurable:true,set(f){cb=f},get(){return cb}});
      tx.addEventListener(event,()=>{window.releaseLook=()=>cb?.();},{once:true});}return tx;};
    document.querySelector('[data-lookact=unlock]').click();db.transaction=tr;p.put=put;}""",mode=='abort')
   await a.wait_for_function('!!window.releaseLook&&km390Entering')
   await asyncio.gather(x.goto(url,wait_until='domcontentloaded'),y.goto(url,wait_until='domcontentloaded'))
   await asyncio.gather(*(t.wait_for_function("typeof kmCanWriteSave==='function'") for t in (x,y)))
   d['gate']=[await t.evaluate(take) for t in (a,x,y)];assert [x['owner'] for x in d['gate']]==[True,False,False],d['gate']
   d['pending']=await snapshot(a);assert d['pending']['local']==d['pending']['memory']==[2000,100,False]
   if mode=='close':await a.close()
   else:await a.evaluate('window.releaseLook()')
   await asyncio.gather(*(t.wait_for_function('km328Booted',timeout=20000) for t in (x,y)))
   candidates=[(t,await t.evaluate(take)) for t in (x,y)]
   d['after']=[item for _,item in candidates];assert sum(v['owner'] for _,v in candidates)==1,d['after']
   win=next(t for t,v in candidates if v['owner']);loser=next(t for t,v in candidates if not v['owner'])
   assert await loser.evaluate('km325SaveBlocked')
   await start(win)
   expected=[2000,100,False] if mode=='abort' else [1900,92,True]
   d['winner']=await snapshot(win);assert all(v==expected for v in d['winner'].values()),d['winner']
   assert await loser.evaluate("async()=>await km3134Change('costume','unlock','traveler')") is False
   if mode!='close':
    assert await a.evaluate("async()=>await km3134Change('costume','unlock','traveler')") is False
   assert await snapshot(win)==d['winner'];assert not d['errors'];d['passed']=True
  except Exception as e:d['exception']=str(e)
  finally:
   (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));await c.close();await b.close()
asyncio.run(main());srv.shutdown();sys.exit(not d['passed'])
