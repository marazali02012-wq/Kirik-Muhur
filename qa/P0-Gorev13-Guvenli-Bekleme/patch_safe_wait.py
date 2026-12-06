#!/usr/bin/env python3
"""P0.3 safe growth wait, exact V30a source; no in-place edits."""
import argparse, hashlib, zipfile, pathlib, zlib
BASE_ZIP="eabc32594f27ea62fc496649d474568c8905393546678d0da6b2d9606d682466"
BASE_HTML="7815ef66317328ad2419f8733a9d024656a0596effb5a584c7cda938e36f7b7d"
PATCH_HTML="ad2413deb3f256e3ed374327f8254bf2b7f3fab5249bdc97b1f5bf94320b8b43"
PATCH_CRC="2e56b754"
OLD="function km3130Auto(){\n const g=km3130Gate();\n if(km325RewardOpen||km325RewardQueue.some(r=>r.kind==='mission'))return false;\n if(!g){if(state.km3130Train){km3130Stop();notify('Ana görev açıldı!');}return false;}\n if(state.km3130Train&&g.kind==='growth'&&state.level<g.lv){const d=km3132Ledger(state);if(d.used>=d.budget||km3132Blocked(state)){km3130Stop();notify('Normal av XP hakkı bitti • XP Arena / Zindan veya yan görevleri kullan');return true;}}\n if(!state.km3130Train||g.kind!=='growth'){\n  if(state.km3130Train)km3130Stop();\n  if(state.autoPath||state.autoBattle||moveTarget)stopMissionMovement();\n  return true;\n }\n state.autoPath=false;\n if(state.zone!=='forest'){state.autoBattle=false;const sp=KM326_SPAWNS.forest[0];if(!state.mapRoute)state.mapRoute={zone:'forest',x:sp.x,y:sp.y,id:'km3130Train'};return true;}\n const live=state.enemies.filter(e=>!e.dead&&!KM326_CREATURES[e.type]?.story);\n if(!live.length&&state.navDelay<=0){state.enemies=enemiesFor('forest');state.navDelay=2;state.targetId=null;moveTarget=null;path=[];}\n state.autoBattle=true;\n const p=state.player;if(p.hp/p.maxHp<.65&&p.healCd<=0&&p.mp>=15)heal();\n return true;\n}\n"
NEW="// P0.3: locked growth gate returns through existing portals, never teleports.\nfunction km3130SafeWait(){\n const route=state.mapRoute;\n if(route&&route.id!=='km3130Train')return true;\n if(state.autoPath||state.autoBattle||moveTarget||route||state.targetId)stopMissionMovement();\n if(state.player.hp<=0||state.zone==='village')return true;\n const npc=KM326_NPCS.village.find(n=>n.id==='elder');\n if(npc&&km326NextGate(state.zone,'village'))state.mapRoute={zone:'village',x:npc.x,y:npc.y,id:'km3130SafeWait'};\n return true;\n}\nfunction km3130Auto(){\n const g=km3130Gate();\n if(km325RewardOpen||km325RewardQueue.some(r=>r.kind==='mission'))return false;\n if(!g){if(state.km3130Train){km3130Stop();notify('Ana görev açıldı!');}return false;}\n if(g.kind==='growth'){\n  if(!state.km3130Train)return km3130SafeWait();\n  if(state.level>=g.lv){km3130Stop();notify('Seviye şartı tamam · ekipmanı geliştir');return km3130SafeWait();}\n  const d=km3132Ledger(state);\n  if(d.used>=d.budget||km3132Blocked(state)){km3130Stop();notify('Normal av kullanılamıyor • XP Arena / Zindan veya yan görevleri kullan');return km3130SafeWait();}\n  const p=state.player;\n  if(p.hp>0&&p.hp/p.maxHp<.65&&p.healCd<=0&&p.mp>=15)heal();\n  if(p.hp<=0||p.hp/p.maxHp<.35){km3130Stop();notify('Can düşük · güvenli dönüş');return km3130SafeWait();}\n }else{\n  if(state.km3130Train)km3130Stop();\n  if(state.autoPath||state.autoBattle||moveTarget)stopMissionMovement();\n  return true;\n }\n state.autoPath=false;\n if(state.zone!=='forest'){state.autoBattle=false;const sp=KM326_SPAWNS.forest[0];if(!state.mapRoute)state.mapRoute={zone:'forest',x:sp.x,y:sp.y,id:'km3130Train'};return true;}\n const live=state.enemies.filter(e=>!e.dead&&!KM326_CREATURES[e.type]?.story);\n if(!live.length&&state.navDelay<=0){state.enemies=enemiesFor('forest');state.navDelay=2;state.targetId=null;moveTarget=null;path=[];}\n state.autoBattle=true;\n return true;\n}\n"
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("base_zip",type=pathlib.Path)
    p.add_argument("output_dir",type=pathlib.Path)
    a=p.parse_args()
    if sha(a.base_zip.read_bytes())!=BASE_ZIP: raise SystemExit("wrong base ZIP SHA256")
    with zipfile.ZipFile(a.base_zip) as z:
        if z.namelist()!=["index.html"] or z.testzip() is not None: raise SystemExit("bad base ZIP")
        src=z.read("index.html")
    if sha(src)!=BASE_HTML: raise SystemExit("wrong base HTML SHA256")
    old=OLD.encode(); new=NEW.encode()
    if src.count(old)!=1: raise SystemExit("patch anchor count != 1")
    dst=src.replace(old,new,1)
    if sha(dst)!=PATCH_HTML or f"{zlib.crc32(dst):08x}"!=PATCH_CRC: raise SystemExit("unexpected output")
    a.output_dir.mkdir(parents=True,exist_ok=True)
    html=a.output_dir/"index.html"
    bundle=a.output_dir/"Kirik_Muhur_V30a_P0_3_TEST.zip"
    if html.exists() or bundle.exists(): raise SystemExit("refusing overwrite")
    html.write_bytes(dst)
    with zipfile.ZipFile(bundle,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z: z.writestr("index.html",dst)
    with zipfile.ZipFile(bundle) as z:
        if z.testzip() is not None or sha(z.read("index.html"))!=PATCH_HTML: raise SystemExit("output verification failed")
    print("HTML",len(dst),sha(dst),PATCH_CRC)
    print("ZIP",bundle.stat().st_size,sha(bundle.read_bytes()))
if __name__=="__main__": main()
