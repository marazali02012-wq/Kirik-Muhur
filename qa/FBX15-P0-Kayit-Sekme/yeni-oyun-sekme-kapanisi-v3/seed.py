import sys,os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 ctx=b.new_context(offline=True,viewport={'width':360,'height':800},has_touch=True,is_mobile=True)
 t=ctx.new_page()
 t.goto((Path.cwd()/'index.html').as_uri()+'#onizleme')
 t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted")
 record=t.evaluate("""()=>{applyClass('guardian');state.missionIndex=16;state.quest=16;state.coins=4509;state.questPhase='ready';state.questRewards=Array.from({length:16},(_,i)=>'mission-'+i);const s=save();const r=JSON.parse(s);if(!km203ValidCandidate(r))throw Error(JSON.stringify(km203AuditSave(r)));return s}""")
 Path('seed.json').write_text(json.dumps({'save':record},ensure_ascii=False)+'\n')
 b.close()
