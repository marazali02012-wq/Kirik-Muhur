"""Create the synthetic (non-player) 16-mission / 4509-gold / one 'mission-4' receipt profile
through the real character-creation UI and the game's own save() serializer."""
import os,json,hashlib,sys
from playwright.sync_api import sync_playwright
html=sys.argv[1];out=sys.argv[2]
uri='file://'+os.path.abspath(html)
K='kirikMuhurQuestFlowV324Test'
with sync_playwright() as p:
    br=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
    ctx=br.new_context(viewport={'width':393,'height':852},has_touch=True,is_mobile=True)
    t=ctx.new_page();errs=[];t.on('pageerror',lambda e:errs.append(str(e)))
    t.goto(uri);t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
    t.locator('#km3114Start').tap()
    t.locator('button:visible',has_text='SONRAKİ ADIM').tap()
    t.locator('button:visible',has_text='SONRAKİ ADIM').tap()
    t.locator('input:visible').first.fill('Sentetik')
    t.locator('button:visible',has_text='MACERAYA BAŞLA').tap()
    t.wait_for_function("state.mode==='game'")
    r=t.evaluate("""()=>{state.missionIndex=16;state.coins=4509;state.questRewards=Array.from({length:16},(_,i)=>'mission-'+i);
      save();const raw=localStorage.getItem('%s');const v=JSON.parse(raw);
      return {raw,valid:km203ValidCandidate(v),audit:km203AuditSave(v),mi:v.missionIndex,gold:v.coins,rc:v.questRewards.filter(x=>x==='mission-4').length}}"""%K)
    print({k:v for k,v in r.items() if k!='raw'}, errs)
    assert r['valid'] and r['mi']==16 and r['gold']==4509 and r['rc']==1
    data=json.dumps({'key':K,'save':r['raw'],'note':'Sentetik QA profili; oyuncu kaydi degil.'},ensure_ascii=False)
    open(out,'w',encoding='utf-8').write(data)
    print(hashlib.sha256(data.encode()).hexdigest())
