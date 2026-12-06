import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, out = sys.argv[1], sys.argv[2], sys.argv[3]
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args=['--no-sandbox'])
    c = br.new_context(viewport={'width': 393, 'height': 852}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); errs=[]; t.on('pageerror', lambda e: errs.append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=90000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'"); t.wait_for_timeout(800)
    t.evaluate("()=>{km3156Suspend&&km3156Suspend();state.level=160;state.missionIndex=Math.max(state.missionIndex,46);for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);state.petOpen=true;state.mountOpen=true;baseStats()}")
    res = []
    def snap(label):
        return t.evaluate("l=>{const b=$('modalBody'),n=b.querySelector('.km3123notice');return {label:l,placeholder:n?(n.querySelector('b')||{}).textContent:null,text:(b.innerText||'').replace(/\\s+/g,' ').slice(0,170)}}", label)
    for key, ti in [('gear',1),('gear',2),('growth',0),('growth',1),('growth',2),('growth',3),('growth',4),('hero',1),('hero',2)]:
        t.evaluate("([k,i])=>{closeModal();km3124Category(k,i)}", [key, ti]); t.wait_for_timeout(200)
        # some custom renderers ignore the index: click the tab button
        t.evaluate("i=>{const b=document.querySelector('[data-km3128tab=\"'+i+'\"],[data-km3124-tab=\"'+i+'\"]');if(b)b.click()}", ti); t.wait_for_timeout(200)
        plans = t.evaluate("[...document.querySelectorAll('#modalBody [data-km3128plan],#modalBody [data-km3124-id]')].map(b=>b.dataset.km3128plan||b.dataset.km3124Id)")
        res.append(snap(f'{key}:{ti}:screen'))
        for pid in plans:
            t.evaluate("([k,i])=>{closeModal();km3124Category(k,i);const b=document.querySelector('[data-km3128tab=\"'+i+'\"],[data-km3124-tab=\"'+i+'\"]');if(b)b.click()}", [key, ti]); t.wait_for_timeout(150)
            t.evaluate("id=>{const b=document.querySelector('#modalBody [data-km3128plan=\"'+id+'\"],#modalBody [data-km3124-id=\"'+id+'\"]');if(b)b.click()}", pid); t.wait_for_timeout(250)
            res.append(snap(f'{key}:{ti}:{pid}'))
    for key, ti in [('event',1),('event',2),('event',3)]:
        t.evaluate("k=>{closeModal();km3124Category(k,0)}", key); t.wait_for_timeout(150)
        t.evaluate("i=>{const b=document.querySelector('[data-km3131tab=\"'+i+'\"],[data-km3139tab=\"'+i+'\"]');if(b)b.click()}", ti); t.wait_for_timeout(250)
        res.append(snap(f'{key}:{ti}:tab'))
    for bid in ['km3143Rank','km3143Costume','km3143Wing']:
        t.evaluate("()=>{closeModal();km3124Category('hero',0)}"); t.wait_for_timeout(150)
        t.evaluate("id=>{const b=$(id);if(b)b.click()}", bid); t.wait_for_timeout(250); res.append(snap('hero:'+bid))
    json.dump({'items': res, 'errors': errs}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    br.close()
for r in res: print(f"{r['label']:28s} PH={str(r['placeholder']):14s} | {r['text'][:150]}")
print('errors', errs[:3])
