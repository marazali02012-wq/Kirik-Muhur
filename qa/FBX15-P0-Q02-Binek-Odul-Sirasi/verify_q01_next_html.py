"""Verify the untouched synthetic 16-main/12-side save in the new test candidate."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,json,sys
html,source,out=map(Path,sys.argv[1:]);data=json.loads(source.read_text());key=data['key'];saved=data['save']
assert key=='kirikMuhurQuestFlowV324Test' and hashlib.sha256(saved.encode()).hexdigest()==data['saveSha256']
read="""()=>({m:state.missionIndex,lv:state.level,xp:state.xp,coins:state.coins,zone:state.zone,side:state.km3125Side,gate:km3130Gate(),receipts:[...state.questRewards]})"""
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':393,'height':852},is_mobile=True,has_touch=True)
 c.add_init_script("try{ const k="+json.dumps(key)+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(saved)+");}catch(e){}")
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').click();now=p.evaluate(read)
 assert now==data['restoredFreshProfile'] and not errors,(now,errors)
 data['previousHtmlSha256']=data['htmlSha256'];data['htmlSha256']=hashlib.sha256(html.read_bytes()).hexdigest()
 p.reload();p.locator('#km3114Start').click();again=p.evaluate(read)
 assert again==now and not errors,(now,again,errors)
 out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 print(hashlib.sha256(out.read_bytes()).hexdigest(),now['m'],now['lv'],now['xp'],now['coins'],sum(x.startswith('side327-') for x in now['receipts']))
 b.close()
