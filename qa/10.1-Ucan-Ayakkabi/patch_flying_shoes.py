"""Hash-gated 10.1 patch: Uçan Ayakkabı (flying shoes) teleport to the open main-quest target (V10 -> V11).

Proposed values (user: "Devam", "Listeye devam"):
  * source: the real daily login reward (Etkinlik > Ödüller > Günlük giriş) also gives 1 pair; stack cap 99;
  * use: a button under the quest tracker, only while the main quest route is active (travel/hunt/return);
    teleports next to the current target (NPC, waypoint or hunt area), also across zones, only if the zone is
    unlocked; one pair consumed automatically;
  * refused (nothing consumed): dungeon/tower/arena run, entering, paused/menu/reward window, dead, special
    skill animation, intro/gated route, no target, locked zone, already within 150 px, no shoes;
  * strict save; if it fails the pair and the position/zone are rolled back;
  * walking with the free auto-route stays exactly as before.
usage: python3 patch_flying_shoes.py <V10 index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path
BASE = 'a7bdaafd405f24274bb0ef0976131e11c717b903eff9417e6f41eac1d1bb925d'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
JS = r"""<script id="km1010FlyScript">
// 10.1: Uçan Ayakkabı. Optional shortcut to the open main-quest target; the free walking route is unchanged.
const KM1010=Object.freeze({cap:99,near:150});
function km1010San(v){return Number.isSafeInteger(v)?Math.max(0,Math.min(KM1010.cap,v)):0;}
function km1010Count(w=state){return km1010San(w?.fly1010);}
function km1010Why(){
 if(state.mode!=='game'||!state.classId)return 'Oyunda değil';
 if(km388Run||km390Entering)return 'Zindan, kule ve arenada kullanılamaz';
 if(km395Suspended()||state.paused||km325RewardOpen)return 'Önce açık pencereyi kapat';
 if(!(state.player.hp>0))return 'Önce diril';
 if(kmSpecialBusy())return 'Beceri bitince kullan';
 if(km3117Pending()||km3130Gate())return 'Açık ana görev rotası yok';
 if(!['travel','hunt','return'].includes(state.questPhase))return 'Önce göreve başla';
 const t=questTarget();if(!t||!kmHasOwn(names,t.zone))return 'Hedef bulunamadı';
 if(!km326Unlocked(t.zone))return names[t.zone]+' kilitli';
 if(state.zone===t.zone&&Math.hypot(state.player.x-t.x,state.player.y-t.y)<KM1010.near)return 'Zaten hedefin yanındasın';
 if(km1010Count()<1)return 'Uçan Ayakkabı yok · Günlük giriş ödülünden alınır';
 return '';
}
function km1010Spot(z,t){for(const r of [70,100,140,190])for(let a=0;a<16;a++){const g=Math.PI/2+a*Math.PI/8,x=Math.round(t.x+Math.cos(g)*r),y=Math.round(t.y+Math.sin(g)*r);if(!blocked(z,x,y))return {x,y};}return null;}
function km1010Place(z,x,y){if(z!==state.zone){enterZone(z,x,y);return;}const p=state.player;p.x=x;p.y=y;moveTarget=null;path=[];state.navDelay=0;const cz=getCameraZoom();state.camera.x=clamp(x-CW/cz*.5,0,W-CW/cz);state.camera.y=clamp(y-CH/cz*.5,0,H-CH/cz);}
function km1010Fly(){
 const why=km1010Why();if(why){notify('Uçan Ayakkabı: '+why);km1010Sync();return false;}
 const t=questTarget(),spot=km1010Spot(t.zone,t);if(!spot){notify('Uçan Ayakkabı: iniş yeri bulunamadı');return false;}
 const before={zone:state.zone,x:state.player.x,y:state.player.y,n:km1010Count(),auto:state.autoPath};
 state.fly1010=before.n-1;km1010Place(t.zone,spot.x,spot.y);state.autoPath=true;state.navDelay=0;
 if(!save(false,null,true)){state.fly1010=before.n;km1010Place(before.zone,before.x,before.y);state.autoPath=before.auto;notify('Kayıt yazılamadı; ışınlanma geri alındı.');km1010Sync();syncUI();return false;}
 notify('Uçan Ayakkabı: '+names[t.zone]+' hedefine ışınlandın · kalan '+km1010Count());km1010Sync();syncUI();return true;
}
function km1010Sync(){const b=document.getElementById('km1010Fly');if(!b)return;const show=state.mode==='game'&&!!state.classId&&!km388Run&&['travel','hunt','return'].includes(state.questPhase);b.hidden=!show;if(!show)return;const why=km1010Why(),n=km1010Count(),txt='UÇAN AYAKKABI ×'+n;if(b.dataset.txt!==txt){b.dataset.txt=txt;b.querySelector('span').textContent=txt;}b.setAttribute('aria-disabled',String(!!why));b.title=why||'Hedefe ışınlan · 1 adet harcanır';}
document.getElementById('km1010Fly').onclick=e=>{e.stopPropagation();km1010Fly();};
{const base=syncUI;syncUI=function(){const v=base.apply(this,arguments);try{km1010Sync()}catch(e){}return v};const shut=closeModal;closeModal=function(){const v=shut.apply(this,arguments);try{km1010Sync()}catch(e){}return v};}
setInterval(()=>{try{km1010Sync()}catch(e){}},700);
</script><style id="km1010FlyCSS">/* follows the quest panel's own button skin (#questPanel button is !important); gold accent only when usable */#app #questPanel #km1010Fly{display:flex!important;align-items:center;justify-content:center;gap:5px;color:#f6d995!important;border-color:#e0bf6e!important;background:linear-gradient(90deg,rgba(132,94,32,.62),rgba(16,48,48,.3))!important;letter-spacing:.3px}#app #questPanel #km1010Fly[hidden]{display:none!important}#km1010Fly i{font-style:normal;font-size:13px;line-height:1}#app #questPanel #km1010Fly[aria-disabled=true]{color:#cfc6b2!important;border-color:#c8ad6c55!important;background:rgba(16,48,48,.27)!important}</style>
</body>"""
pairs = [
('<button id="trackBtn">▶ GÖREVE BAŞLA</button>',
 '<button id="trackBtn">▶ GÖREVE BAŞLA</button><button id="km1010Fly" type="button" hidden aria-label="Uçan Ayakkabı ile görev hedefine ışınlan"><i aria-hidden="true">⇪</i><span>UÇAN AYAKKABI ×0</span></button>'),
('</body>', JS),
# save / restore / new game
("off121:km121Keep(src),", "off121:km121Keep(src),fly1010:km1010San(src.fly1010),"),
("state.off121=km121San(old.off121);", "state.off121=km121San(old.off121);state.fly1010=km1010San(old.fly1010);"),
("state.off121=km121San(null);", "state.off121=km121San(null);state.fly1010=0;"),
# real source: daily login reward, same strict save and rollback as gold/dust
("{id:'login',name:'Günlük giriş',type:'day',gold:30,dust:3}", "{id:'login',name:'Günlük giriş',type:'day',gold:30,dust:3,fly:1}"),
("if(!km213WalletApply(state,plan))return false;state.event131=d;",
 "if(!km213WalletApply(state,plan))return false;state.event131=d;const fly0=km1010Count();if(r.fly)state.fly1010=Math.min(KM1010.cap,fly0+r.fly);"),
("if(!ok){state.event131=prev;state.coins=coins;state.materials=dust;",
 "if(!ok){state.event131=prev;state.coins=coins;state.materials=dust;state.fly1010=fly0;"),
("km331Gain([['◆','Altın',r.gold],['❖','Ruh tozu',r.dust]]);",
 "km331Gain([['◆','Altın',r.gold],['❖','Ruh tozu',r.dust],['⇪','Uçan Ayakkabı',r.fly?state.fly1010-fly0:0]]);if(r.fly&&typeof km1010Sync==='function')km1010Sync();"),
("<small>◆ ${r.gold} altın · ❖ ${r.dust} ruh tozu</small>",
 "<small>◆ ${r.gold} altın · ❖ ${r.dust} ruh tozu${r.fly?' · ⇪ '+r.fly+' Uçan Ayakkabı':''}</small>"),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor count', s.count(old), old[:80]); s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1, ('reverse', new[:80]); r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8')); print(hashlib.sha256(s.encode('utf-8')).hexdigest())
