"""Create compact public QA proof from synthetic Chromium runs; never store browser profiles."""
from pathlib import Path
import json,hashlib,sys
root=Path(sys.argv[1]); proof=root/'q02-interruption-proof'
cases=['q02-cut-main','q02-cut-between-exact','q02-cut-level','q02-cut-mount','q02-hard-commit','q02-hard-main','q02-hard-level','q02-hard-mount']
want=['coins','lv','xp','material','n','mount','pet','gearSeq','inventory','receipt']
def canonical(x):return hashlib.sha256(json.dumps({k:x[k] for k in want},sort_keys=True,separators=(',',':')).encode()).hexdigest()
runs=[]
for n in cases:
 x=json.loads((root/n/'kanit.json').read_text());first=x['atCut'];boots=x['coldBoots'];assert len(boots)==2 and x['duplicateAttemptsRejected']==2 and not x['pageErrors']
 assert first['coins']==2894 and first['lv']==10 and first['xp']==117 and first['n']==8 and first['mount']
 assert first['gearSeq']==x['before']['gearSeq']+1 and first['receipt'].count('mission-7')==first['receipt'].count('lv335-10')==1
 if x['point']=='between':assert not first['reward'] and not first['reveal'] and 'lv335-10' in first['queue']
 assert all(canonical(y)==canonical(first) and not y['reward'] and not y['reveal'] and not y['queue'] for y in boots)
 runs.append({'case':n,'closeMethod':x['close'],'observedAtBoundary':{k:first[k] for k in ['reward','reveal','queue','shown']},
   'stateSHAAtCut':canonical(first),'stateSHAOnEachBoot':[canonical(y) for y in boots],
   'gold':[x['before']['coins'],first['coins'],*[y['coins'] for y in boots]],'level':first['lv'],'xp':first['xp'],'nextStoryIndex':first['n'],
   'mountOpen':first['mount'],'gearAdded':first['gearSeq']-x['before']['gearSeq'],
   'missionReceiptCount':first['receipt'].count('mission-7'),'levelReceiptCount':first['receipt'].count('lv335-10'),
   'queuedPanelAppearedAfterRestart':False,'duplicateAttemptsRejected':2,'pageErrors':x['pageErrors']})
out={'browser':'Chromium 147 / Playwright CDP, 393x852 mobile emulation','fixture':'isolated local QA hero, no player data',
'htmlSha256':'4c6e5bd0cbd73dd78e41dd2fc0e98fd674047d88cf7e295c49709710fcaf8084','cases':runs,
'verifiedBrowserRestarts':16,'duplicateAttemptsRejected':16,'androidPhysical':False}
(proof/'kanit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
