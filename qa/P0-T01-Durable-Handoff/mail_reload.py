"""Real game mail claim and immediate reload; fixture only creates 12 uniquely identified items.
No storage hooks, no waiting for post-claim mirror, no mocked rewards. One test per width and variant.
Old variant observational; new variant must pass all rounds. Not process-kill or physical Android."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);variant=sys.argv[4];out.mkdir(parents=True,exist_ok=True)
rows=[];errors=[]
with sync_playwright() as w:
 b=w.chromium.launch(args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':max(640,round(width*2.15))},has_touch=True,is_mobile=True)
 page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 def boot():
  page.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  page.locator('#km3114Start').tap()
  for _ in range(4):
   if page.locator('#km329Next').is_visible():page.locator('#km329Next').tap()
   else:break
  page.wait_for_function("state.mode==='game'",timeout=30000)
  page.evaluate("()=>{closeModal();stopMissionMovement();state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=true;}")
 try:
  page.goto(html.resolve().as_uri());boot()
  ids=page.evaluate("""()=>{const ids=[];if(km200Cap()-km332Count()<12)throw Error('fixture bag space');for(let i=0;i<12;i++){const id=km332Make('gloves',1,1);km200Mail().push(id);ids.push(id)}if(!save(false,null,true))throw Error('fixture save');return ids}""")
  page.wait_for_function("!km328Writing&&km3180Idb",timeout=15000)
  for n,id in enumerate(ids):
   pre=page.evaluate("""id=>{const ok=km200Claim(id);return {ok,inv:state.inv.filter(x=>x===id).length,mail:km200Mail().filter(x=>x===id).length}}""",id)
   page.reload(wait_until='domcontentloaded');boot()
   post=page.evaluate("""id=>({inv:state.inv.filter(x=>x===id).length,mail:km200Mail().filter(x=>x===id).length,duplicate:state.inv.includes(id)?km200Claim(id):null,gear:!!state.gear[id]})""",id)
   passed=pre=={'ok':True,'inv':1,'mail':0} and post=={'inv':1,'mail':0,'duplicate':False,'gear':True}
   rows.append({'n':n,'id':id,'pre':pre,'post':post,'passed':passed})
   print(json.dumps(rows[-1]),flush=True)
   if not passed:page.screenshot(path=str(out/f'failure-{n}.png'))
  final=page.evaluate("""ids=>ids.map(id=>({id,inv:state.inv.filter(x=>x===id).length,mail:km200Mail().filter(x=>x===id).length}))""",ids)
  page.screenshot(path=str(out/'last.png'))
 except Exception as e:
  errors.append(str(e));final=[]
 finally:
  c.close();b.close()
result={'width':width,'variant':variant,'rows':rows,'errors':errors,'final':final,'passed':len(rows)==12 and all(x['passed'] for x in rows) and not errors and len(final)==12 and all(x['inv']==1 and x['mail']==0 for x in final)}
(out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result),flush=True)
sys.exit(0 if (result['passed'] or (variant=='before' and len(rows)==12 and not errors)) else 1)
