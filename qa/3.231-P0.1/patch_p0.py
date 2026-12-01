from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]); b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()=='9ac4e4e9a5cc62b11fdd0c92b4f2b863b65a289eac2ce294320bbbb3f65d5fbc';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:140],s.count(a));s=s.replace(a,b)
old="$('trackBtn').onclick=()=>{if(km388Run)return km388Panel();if(km3136Held())return;if(km3156Manual()&&state.km3125Side)return km327Route(state.km3125Side);if(state.km3130Train){km3130Stop();syncUI();return;}if(state.km3125Side){state.km3125Side=null;stopMissionMovement();save();if(km3139StoryDone()&&state.questPhase==='ready'){syncUI();return;}}if(km3130Gate()?.kind==='growth')return openModal('progress');return questAction();};"
new="""// P0: explicit HUD pause; reuse the persisted manual156 interlock (all auto ticks already honor it).
function kmP0QuestRunning(){return !km388Run&&!km3156Manual()&&!state.km3130Train&&(state.introRouting||state.autoPath||state.autoBattle||!!state.km3125Side||km3117Pending());}
$('trackBtn').onclick=()=>{if(km388Run)return km388Panel();if(state.mode!=='game'||state.paused||km3136Held())return;if(kmP0QuestRunning()){km3156Suspend();return;}if(km3156Manual()&&state.km3125Side)return km327Route(state.km3125Side);if(state.km3130Train){km3130Stop();syncUI();return;}if(state.km3125Side){state.km3125Side=null;stopMissionMovement();save();if(km3139StoryDone()&&state.questPhase==='ready'){syncUI();return;}}if(km3130Gate()?.kind==='growth')return openModal('progress');return questAction();};"""
rep(old,new)
rep("$('trackBtn').textContent=km3130Gate()?.kind==='growth'?'GELİŞİM ŞARTLARI ›':'▶ GÖREVE DEVAM';}head.textContent=label;", "$('trackBtn').textContent=km3130Gate()?.kind==='growth'?'GELİŞİM ŞARTLARI ›':'▶ DEVAM ET';}const p0=$('trackBtn');if(kmP0QuestRunning()){p0.textContent='Ⅱ DURDUR';p0.dataset.questAction='pause';p0.setAttribute('aria-label','Otomatik görevi durdur');}else if(km3156Manual()&&!km3130Gate()){p0.dataset.questAction='resume';p0.setAttribute('aria-label','Göreve devam et');}else{delete p0.dataset.questAction;p0.removeAttribute('aria-label');}head.textContent=label;")
# Do not masquerade as 3.243. Identify the recovery baseline and isolated fix.
rep('Kırık Mühür 3.231 — Görsel Çanta TEST','Kırık Mühür 3.231-P0.1 — Görev Kontrolü TEST')
rep(' · 3.231 TEST</p>',' · 3.231-P0.1 TEST</p>')
p.write_bytes(s.encode())
