from pathlib import Path
import hashlib,json
rx=[]
for p in sorted(Path('admission-results').glob('*/result.json')):
 r=json.loads(p.read_text())
 keys=('width','kind','case','passed','red','reason','held','blocked','retry')
 row={k:r[k] for k in keys if k in r}
 row['before']=[r.get('paused',{}).get(k) for k in ('arena','dungeon')]
 row['after']=[r.get('reopen',{}).get(k) for k in ('arena','dungeon')]
 row['progressBefore']={k:r.get('paused',{}).get(k) for k in ('m','zone','gold','lv','xp','moss','manual','xy','hp')}
 row['progressAfter']={k:r.get('reopen',{}).get(k) for k in ('m','zone','gold','lv','xp','moss','manual','xy','hp')}
 if 'during' in r:
  row['diskBefore']={k:r['before'][k]['sha256'] for k in ('local','idb')}
  row['diskDuring']={k:r['during'][k]['sha256'] for k in ('local','idb')}
 rx.append(row)
assert len(rx)==20 and all(r.get('passed') for r in rx)
assert sum(bool(r.get('red'))for r in rx)==4
print(json.dumps({'cases':rx},ensure_ascii=False,indent=2)+'\n')
