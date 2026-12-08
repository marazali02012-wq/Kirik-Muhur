import json
from collections import Counter
from pathlib import Path
from PIL import Image,ImageDraw
summary=[]
for w in (320,412):
 d=json.loads(Path(f'local{w}/result.json').read_text())
 assert not d['errors'] and d['native_confirmed']
 assert d['paid']['m']==d['start']['m']>=8
 assert d['paid']['zone']=='arena' and d['paid']['sq']=={'st':'done','n':2}
 assert any(x['sq']=={'st':'active','n':0} for x in d['trace'])
 for n,(x,y) in enumerate(((300,450),(1150,420)),1):
  t=next(t for t in d['trace'] if t['sq']=={'st':'active','n':n} and t['zone']=='arena')
  assert (t['x']-x)**2+(t['y']-y)**2<=65**2
 assert all(not x['lampReceipt'] and x['lampSq'] is None for x in d['trace'])
 assert all(x['sq']==d['paid']['sq'] and x['gold']==d['paid']['gold'] and x['xp']==d['paid']['xp'] and x['mat']==d['paid']['mat'] for x in d['reopen'])
 p=d['paid']
 g=next(t for t in reversed(d['trace']) if t['sq']=={'st':'active','n':2})
 assert (p['gold']-g['gold'],p['totalXp']-g['totalXp'],p['mat']-g['mat'])==(120,220,3)
 assert len(d['reopen'])==2 and p['receipt']==1 and p['lampStatus']=='available'
 assert all(x['receipt']==1 and x['lampReceipt']==0 for x in d['reopen'])
 summary.append({'width':w,'source':d['source'],'requiredMainQuestReceipts':8,'storyIndexAtSideStart':d['start']['m'],'letterPoints':[[t['x'],t['y']] for n in (1,2) for t in [next(x for x in d['trace'] if x['sq']=={'st':'active','n':n})]],'earned':{'gold':120,'totalXp':220,'soulDust':3},'balance':{k:p[k] for k in ('gold','totalXp','mat')},'sideReceipt':1,'reloads':2,'otherQuest':{'id':'pages','status':p['lampStatus'],'receipt':p['lampReceipt']},'clientErrors':0})
Path('SONUC.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
canvas=Image.new('RGB',(762,493),'#141820');dr=ImageDraw.Draw(canvas)
for x,w in ((0,320),(350,412)):
 im=Image.open(f'local{w}/reward.jpg').convert('RGB');im.thumbnail((w,460));canvas.paste(im,(x+(w-im.width)//2,30));dr.text((x+7,10),f'{w} px / Chromium',fill='white')
canvas.save('ODEL.webp',quality=73)
print(summary)
