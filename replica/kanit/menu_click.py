"""Recon probe (kontrollü durum, oynanış testi değildir): her menü kartına tıklanır; açılan ekranın başlığı ve
'GELİŞTİRİLECEK / SUNUCU GEREKLİ' yer tutucu uyarısı olup olmadığı kaydedilir."""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, out = sys.argv[1], sys.argv[2], sys.argv[3]
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args=['--no-sandbox'])
    c = br.new_context(viewport={'width': 393, 'height': 852}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); errs = []; t.on('pageerror', lambda e: errs.append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=90000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'"); t.wait_for_timeout(800)
    t.evaluate("()=>{km3156Suspend&&km3156Suspend();state.level=160;state.xp=0;state.missionIndex=Math.max(state.missionIndex,46);for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);state.petOpen=true;state.mountOpen=true;baseStats();state.player.hp=state.player.maxHp}")
    groups = t.evaluate("Object.fromEntries(Object.entries(KM3124_GROUPS).map(([k,g])=>[k,g.tabs.map(([t,ids])=>[t,ids])]))")
    res = []
    for key, tabs in groups.items():
        for ti, (tname, ids) in enumerate(tabs):
            for cid in ids:
                t.evaluate("([k,i])=>{closeModal();km3124Category(k,i)}", [key, ti]); t.wait_for_timeout(150)
                info = t.evaluate("""id=>{const b=document.querySelector('[data-km3124-id="'+id+'"]');if(!b)return {card:false};const st=(b.querySelector('em')||{}).textContent||'';const dis=b.disabled;b.click();
                  const body=$('modalBody'),n=body.querySelector('.km3123notice'),h=body.querySelector('h1');
                  return {card:true,cardStatus:st,disabled:dis,placeholder:n?(n.querySelector('b')||{}).textContent:null,title:h?h.textContent.trim():null,text:(body.innerText||'').replace(/\\s+/g,' ').slice(0,160),run:!!km388Run}}""", cid)
                if info.get('run'): t.evaluate("km388Exit&&km388Exit(true)")
                info.update({'group': key, 'tab': tname, 'id': cid}); res.append(info)
    json.dump({'items': res, 'errors': errs}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    br.close()
print(len(res), 'items; errors', len(errs))
