import json, os, sys, time
from playwright.sync_api import sync_playwright
html='../km/v25.html'; fx=json.load(open('/home/user/Kirik-Muhur/qa/G01-Etkinlik-Takvimi/seed.json')); K=fx['key']
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--no-sandbox'])
    c=br.new_context(viewport={'width':393,'height':852},has_touch=True,is_mobile=True)
    c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}"%(json.dumps(K),json.dumps(fx['save'])))
    t=c.new_page(); t.goto('file://'+os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    t.evaluate("()=>{km3156Suspend();state.level=70;state.missionIndex=Math.max(state.missionIndex,46);for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();save(false,null,true)}")
    t.evaluate("(async()=>await km388Start(KM3132_XPD))()"); t.wait_for_function("km388Run?.status==='active'")
    t.evaluate("()=>{state.enemies[0].hp-=1}"); t.wait_for_function("km388Run.km1104===true")
    r=t.evaluate("""()=>{const ts=[];let n=0;for(let i=0;i<60;i++){const a=performance.now();km1105Write();ts.push(performance.now()-a)}ts.sort((a,b)=>a-b);
      return {bytes:(localStorage.getItem(SAVE_V32)||'').length,p50:ts[30],p95:ts[57],max:ts[59]}}""")
    print(json.dumps(r)); br.close()
